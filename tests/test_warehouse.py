"""Run the real ClickHouse SQL (through chdb, ClickHouse in-process) and compare it with the Python version."""
import re
import json

import pytest

from gtm_agents import data, identity, report, scoring

chdb_session = pytest.importorskip("chdb.session", reason="pip install chdb to test the SQL")


@pytest.fixture(scope="module")
def db():
    session = chdb_session.Session()
    session.query("CREATE DATABASE IF NOT EXISTS t")
    session.query("USE t")
    for name in ("01_schema", "02_identity", "03_scoring"):
        for statement in statements(name):
            session.query(statement)
    for table in ("accounts", "events", "ip_lookups", "intent", "opportunities"):
        path = data.ROOT / "data" / "sample" / f"{table}.csv"
        columns = path.read_text().splitlines()[0]
        session.query(f"INSERT INTO {table} ({columns}) SELECT {columns} FROM file('{path}', CSVWithNames)")
    for event, s in data.config("scoring")["signals"].items():
        session.query(f"INSERT INTO signal_weights VALUES ('{event}', {s['weight']}, {s['half_life_days']})")
    return session


def statements(name):
    sql = re.sub(r"--.*", "", (data.ROOT / "warehouse" / f"{name}.sql").read_text())
    return [s for s in sql.split(";") if s.strip()]


def rows(db, sql):
    return [json.loads(line) for line in str(db.query(sql, "JSONEachRow")).splitlines()]


def test_identity_matches_python(db):
    got = {r["event_id"]: (r["domain"], r["method"], r["person"]) for r in rows(db, "SELECT * FROM resolved_events")}
    assert got == {r["event_id"]: (r["domain"], r["method"], r["person"]) for r in identity.run()}


def test_scores_and_stages_match_python(db):
    got = {r["domain"]: r for r in rows(db, f"SELECT * FROM account_scores(as_of = '{data.as_of()}')")}
    expected = scoring.run()
    assert len(got) == len(expected)
    for want in expected:
        have = got[want["domain"]]
        assert have["stage"] == want["stage"], want["domain"]
        assert int(have["people"]) == want["people"]
        for sql_name, name in (("fit_score", "fit"), ("engagement_score", "engagement"), ("intent_score", "intent"), ("total", "total")):
            assert have[sql_name] == pytest.approx(want[name], abs=0.11), (want["domain"], name)


def test_question_queries_run_and_pipeline_matches(db):
    *_, pipeline = [rows(db, s) for s in statements("04_questions")]
    assert {r["platform"]: r["sourced"] for r in pipeline} == {r["platform"]: r["sourced"] for r in report.run() if r["sourced"]}
