"""The rules a buyer would be upset to see broken, one test each."""
from datetime import date, timedelta

import pytest

from gtm_agents import (actions, adapters, anomalies, audiences, creative_lint, data, fatigue, identity, launch_qa,
                        pacing, scoring, search_terms, tagging)

TODAY = date(2026, 12, 15)
POLICY = data.config("policy")


def event(**kw):
    return {"event_id": "e", "ts": "2026-12-14T10:00:00", "visitor_id": "v", "email": "", "event": "pricing_view",
            "ip": "203.0.113.1", "utm_source": "", "utm_medium": "", **kw}


def budget(before, after, kind="budget_increase"):
    return actions.Proposal("budget-pacer", kind, "google", "1", "c", before, after, "why")


# --- Identity
@pytest.fixture
def accounts():
    return [{"domain": "a.example", "alias_domains": "a-group.example"}, {"domain": "b.example", "alias_domains": ""}]


def lookup(provider, domain, confidence=.9, ip_type="business"):
    return {"ip": "203.0.113.1", "provider": provider, "domain": domain, "confidence": confidence, "ip_type": ip_type}


@pytest.mark.parametrize("lookups, method, domain", [
    ([lookup("x", "a.example"), lookup("y", "a-group.example", .6)], "provider_agree", "a.example"),
    ([lookup("x", "a.example"), lookup("y", "b.example")], "unresolved", ""),
    ([lookup("x", "a.example", .85)], "single_provider", "a.example"),
    ([lookup("x", "a.example", .5)], "unresolved", ""),
    ([lookup("x", "bigisp.example", .99, "isp")], "unresolved", ""),
])
def test_company_match_waterfall(accounts, lookups, method, domain):
    [r] = identity.resolve([event()], lookups, accounts, data.config("identity"))
    assert (r["method"], r["domain"]) == (method, domain)


def test_identifying_later_stitches_earlier_visits_but_free_email_does_not(accounts):
    cfg = data.config("identity")
    early, late = event(ts="2026-12-01T09:00:00"), event(email="Pat@A.example")
    assert [r["domain"] for r in identity.resolve([early, late], [], accounts, cfg)] == ["a.example"] * 2
    [r] = identity.resolve([event(email="pat@gmail.com")], [], accounts, cfg)
    assert r["method"] == "unresolved"


# --- Scoring
def test_refreshing_a_page_all_day_counts_once():
    cfg = data.config("scoring")
    one = {**event(), "domain": "a.example", "person": "p"}
    assert scoring.engagement([one] * 30, cfg, TODAY) == scoring.engagement([one], cfg, TODAY)


def test_buying_group_beats_one_keen_person_and_signals_fade():
    cfg = data.config("scoring")
    e = {**event(), "domain": "a.example", "person": "p"}
    solo = scoring.engagement([e, {**e, "event": "docs_view"}], cfg, TODAY)["a.example"]["score"]
    group = scoring.engagement([e, {**e, "event": "docs_view", "person": "q"}], cfg, TODAY)["a.example"]["score"]
    later = scoring.engagement([e], cfg, TODAY + timedelta(days=30))["a.example"]["score"]
    assert group > solo
    assert later < scoring.engagement([e], cfg, TODAY)["a.example"]["score"]


def test_mqa_has_hysteresis():
    cfg = data.config("scoring")
    row = {"fit": 100, "engagement": 40, "people": 1, "total": 58}
    account = {"domain": "a.example", "crm_status": "prospect", "prev_stage": "mqa"}
    assert scoring.stage(row, account, set(), cfg) == "mqa"
    assert scoring.stage(row, {**account, "prev_stage": "engaged"}, set(), cfg) == "engaged"


# --- Tags and audiences
def test_exclusive_namespaces_hold_one_value():
    for tags in tagging.index(tagging.run()).values():
        names = [t.split(":")[0] for t in tags]
        assert all(names.count(n) <= 1 for n in ("tier", "seg", "stage", "play"))


def test_customers_and_competitors_never_reach_an_audience():
    index = tagging.index(tagging.run())
    held_out = {d for d, t in index.items() if any(x.startswith("sup:") for x in t)}
    assert held_out
    assert not any(held_out & set(p["add_accounts"] + p["in_grace"]) for p in audiences.run())


def test_consent_rules():
    accounts_ = [{"domain": "a.example", "est_reach": "10"}]
    contacts = [{"email": f"{c}@a.example", "domain": "a.example", "ads_consent": c} for c in ("yes", "no", "withdrawn")]
    cfg = data.config("audiences")
    spec = {"id": "x", "name": "x", "platform": "google", "key": "email", "all": ["go"], "min_reach": 1}
    new = audiences.plan(spec, cfg, {"a.example": {"go"}}, accounts_, contacts, [], TODAY)
    assert new["members"]["add"] == [audiences.hash_email("yes@a.example")]
    held = [{"audience_id": "x", "domain": "a.example", "last_qualified": str(TODAY)}]
    assert audiences.plan(spec, cfg, {"a.example": {"go"}}, accounts_, contacts, held, TODAY)["withdrawn"] == [
        audiences.hash_email("withdrawn@a.example")]


def test_email_is_normalised_before_hashing():
    assert audiences.hash_email("  Pat@A.Example ") == audiences.hash_email("pat@a.example")


# --- Pacing
def paced(spend, conversions, daily=100, monthly=6200, changed="2026-11-01"):
    campaign = {"campaign_id": "1", "name": "c", "platform": "google", "monthly_budget": monthly, "daily_budget": daily,
                "target_cpa": 100, "last_budget_change": changed}
    perf = [{"campaign_id": "1", "date": str(TODAY - timedelta(days=d)), "spend": spend, "conversions": conversions}
            for d in range(1, 31)]
    return pacing.assess(campaign, perf, data.config("pacing"), TODAY)


def test_pacing_verdicts():
    assert paced(100, 2)["status"] == "increase"
    assert paced(100, 2)["proposed_daily"] == 120            # capped at 20% however far behind it is
    assert paced(100, 0)["status"] == "hold"                 # behind plan, but not worth scaling
    assert paced(50, 2)["status"] == "constrained"           # budget isn't what's limiting it
    assert paced(100, 2, monthly=2000)["status"] == "decrease"
    assert paced(100, 2, monthly=3100)["status"] == "on_pace"
    assert paced(100, 2, changed="2026-12-13")["status"] == "cooldown"


# --- Anomalies and creative
def test_tracking_break_needs_enough_expected_conversions():
    def run(clicks):
        perf = [{"campaign_id": "1", "date": str(TODAY - timedelta(days=d)), "spend": 100, "clicks": clicks,
                 "impressions": clicks * 20, "conversions": 0 if d <= 4 else clicks * .05} for d in range(1, 30)]
        return [a["kind"] for a in anomalies.assess({"campaign_id": "1", "name": "c", "platform": "google"}, perf,
                                                    data.config("anomalies"), TODAY)]
    assert run(40) == ["tracking_break"]
    assert run(4) == []


def test_small_ctr_dip_is_not_fatigue():
    creative = {"creative_id": "1", "campaign_id": "1", "platform": "linkedin", "headline": "h", "angle": "a",
                "launched": str(TODAY - timedelta(days=30)), "frequency_7d": 2}

    def run(late_clicks):
        perf = [{"creative_id": "1", "date": str(TODAY - timedelta(days=d)), "impressions": 2000,
                 "clicks": 16 if d > 15 else late_clicks} for d in range(1, 31)]
        return fatigue.assess(creative, perf, data.config("creative")["fatigue"], TODAY)["status"]
    assert run(14) == "healthy"
    assert run(7) == "refresh"


def test_copy_lint_catches_each_planted_mistake():
    assert {r["id"]: r["status"] for r in creative_lint.run()} == {
        "v1": "pass", "v2": "pass", "v3": "fail", "v4": "pass", "v5": "fail", "v6": "fail", "v7": "fail"}


def test_launch_qa_statuses():
    assert [r["status"] for r in launch_qa.run()] == ["ready", "blocked", "review"]


# --- Search terms
def test_negatives_never_touch_protected_or_converting_searches():
    by_term = {r["term"]: r["action"] for r in search_terms.run()}
    assert by_term["on call software for hospitals"] == "review"
    assert by_term["freelance incident consultant"] == "keep"
    assert by_term["incident management course"] == "review"


# --- Policy, approval and rendering
def test_policy_gates():
    assert actions.apply_policy(budget(100, 115), POLICY).status == "needs_approval"
    assert actions.apply_policy(budget(100, 200), POLICY).status == "blocked"
    assert actions.apply_policy(budget(450, 520), POLICY).status == "blocked"
    assert actions.apply_policy(budget(100, 100, "invented_action"), POLICY).status == "blocked"


def test_nothing_money_related_is_automatic():
    for kind in ("budget_increase", "budget_decrease", "pause_campaign", "launch_campaign", "add_keyword"):
        assert POLICY["actions"][kind]["autonomy"] == "approve"


def test_approval_flow(tmp_path):
    queue = actions.Queue(tmp_path / "q.json")
    p = queue.submit(budget(100, 115), POLICY)
    assert queue.ready(POLICY) == []
    with pytest.raises(ValueError):
        queue.decide(p.id, True, " ")
    queue.decide(p.id, False, "Sam")
    assert queue.submit(budget(100, 115), POLICY).status == "rejected"      # asking again doesn't undo a no
    other = queue.submit(budget(100, 90, "budget_decrease"), POLICY)
    queue.decide(other.id, True, "Sam")
    queue.save()
    assert [x.id for x in actions.Queue(tmp_path / "q.json").ready(POLICY)] == [other.id]
    other.created = (actions.now() - timedelta(hours=72)).isoformat()
    assert queue.ready(POLICY) == [] and other.status == "expired"


def test_kill_switch_stops_everything(tmp_path, monkeypatch):
    queue = actions.Queue(tmp_path / "q.json")
    queue.submit(actions.Proposal("a", "add_negative", "google", "1", "t", None, {}, "why"), POLICY)
    assert len(queue.ready(POLICY)) == 1
    (tmp_path / "KILL_SWITCH").touch()
    monkeypatch.setattr(data, "ROOT", tmp_path)
    assert queue.ready(POLICY) == []


def test_money_units_differ_by_platform():
    def body(platform):
        return adapters.render(actions.Proposal("a", "budget_increase", platform, "1", "c", 40, 50.0, "why"))[0]["body"]
    assert body("google")["operations"][0]["update"]["amountMicros"] == "50000000"
    assert body("google")["validateOnly"] is True
    assert body("meta")["daily_budget"] == 5000
    assert body("linkedin")["patch"]["$set"]["dailyBudget"]["amount"] == "50.00"


# --- Found by test-running the agents
def draft(**changes):
    return {**data.load_json("launch_drafts")[0], **changes}


def qa_details(c):
    return " ".join(i["detail"] for i in launch_qa.check(c, data.config("launch_qa")) if i["severity"] == "blocker")


@pytest.mark.parametrize("changes, expected", [
    ({"name": "ABM_li_t1_fintech_engaged_roi-guide_202701"}, "program 'ABM'"),
    ({"name": "abm_li_t1_engaged_fintech_roi-guide_202701"}, "segment 'engaged'"),
    ({"name": "abm_li_t1_fintech_engaged_roi-guide_202601"}, "in the past"),
    ({"name": "abm_li_t1_fintech_engaged_roi-guide_202713"}, "isn't a month"),
    ({"conversion_goal": "page_view"}, "page_view"),
    ({"locations": [""]}, "no locations"),
    ({"daily_budget": "150"}, "daily_budget"),
    ({"platform": "google_ads"}, "unknown platform"),
    ({"ads": []}, "no ads"),
])
def test_launch_qa_blocks(changes, expected):
    assert expected in qa_details(draft(**changes))


def test_launch_qa_catches_repeated_utms_and_ids_and_survives_missing_reach():
    c = draft()
    c["ads"][0]["url"] += "&utm_campaign=old"
    c["ads"][1]["id"] = c["ads"][0]["id"]
    assert "appears twice" in qa_details(c) and "share an id" in qa_details(c)
    del c["audience_reach"]
    assert launch_qa.check(c, data.config("launch_qa"))


def test_empty_file_does_not_fall_back_to_the_sample():
    assert launch_qa.run([]) == [] and creative_lint.run([]) == []


def test_missing_import_is_an_alert_not_silence():
    perf = [{"campaign_id": "1", "date": str(TODAY - timedelta(days=d)), "spend": 100, "clicks": 9, "impressions": 900,
             "conversions": 1} for d in range(2, 30)]
    found = anomalies.assess({"campaign_id": "1", "name": "c", "platform": "google"}, perf, data.config("anomalies"), TODAY)
    assert [a["kind"] for a in found] == ["no_data"]


def test_alerted_campaigns_are_frozen():
    status = {r["campaign_id"]: r["status"] for r in pacing.run()}
    assert status["1001"] == status["5001"] == "frozen"


def test_a_no_covers_the_campaign_for_the_week(tmp_path):
    queue = actions.Queue(tmp_path / "q.json")
    p = queue.submit(budget(100, 115), POLICY)
    queue.decide(p.id, False, "Sam")
    assert queue.submit(budget(100, 112), POLICY).status == "rejected"
