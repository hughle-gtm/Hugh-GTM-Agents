-- Account scores. Same maths as gtm_agents/scoring.py and config/scoring.toml.
-- tests/test_warehouse.py runs both on the sample data and fails if they drift apart.
-- {as_of:Date} is a query parameter: SELECT * FROM account_scores(as_of = today())

CREATE OR REPLACE VIEW account_scores AS
WITH
    daily AS (      -- one person doing one thing counts once a day
        SELECT DISTINCT domain, person, event, toDate(ts) AS d
        FROM resolved_events
        WHERE domain != '' AND dateDiff('day', toDate(ts), {as_of:Date}) BETWEEN 0 AND 90
    ),
    engagement AS (
        SELECT
            domain,
            uniqExact(person) AS people,
            sum(w.weight * pow(0.5, dateDiff('day', d, {as_of:Date}) / w.half_life_days))
                * (1 + 0.15 * least(uniqExact(person) - 1, 4)) AS raw,
            100 * (1 - exp(-raw / 60)) AS score
        FROM daily INNER JOIN signal_weights AS w ON w.event = daily.event
        GROUP BY domain
    ),
    topics AS (
        SELECT domain, max(score * pow(0.5, dateDiff('day', week, {as_of:Date}) / 14)) AS score
        FROM intent
        WHERE topic IN ('incident-response', 'on-call-management', 'observability') AND week <= {as_of:Date}
        GROUP BY domain
    ),
    fit AS (
        SELECT
            domain, name, prev_stage, crm_status,
            if(industry IN ('agency', 'education'), 0,
                  35 * (industry IN ('fintech', 'saas', 'healthcare', 'ecommerce'))
                + 25 * (employees BETWEEN 200 AND 10000)
                + 25 * hasAny(splitByChar('|', tech), ['kubernetes', 'datadog', 'pagerduty'])
                + 15 * (region IN ('US', 'CA', 'UK'))) AS fit
        FROM accounts
    )
SELECT
    f.domain AS domain, f.name AS name, f.fit AS fit_score,
    round(e.score, 1) AS engagement_score, round(t.score, 1) AS intent_score, e.people AS people,
    round(if(f.fit = 0, 0, 0.35 * f.fit + 0.45 * e.score + 0.20 * t.score), 1) AS total,
    multiIf(
        f.crm_status = 'customer', 'customer',
        f.domain IN (SELECT domain FROM opportunities WHERE status = 'open'), 'opportunity',
        f.fit = 0, 'disqualified',
        (total >= 65 AND engagement_score >= 50 AND people >= 2)
            OR (f.prev_stage = 'mqa' AND total >= 55), 'mqa',
        engagement_score >= 30, 'engaged',
        engagement_score >= 5, 'aware',
        'unaware') AS stage
FROM fit AS f
LEFT JOIN engagement AS e ON e.domain = f.domain
LEFT JOIN topics     AS t ON t.domain = f.domain;
