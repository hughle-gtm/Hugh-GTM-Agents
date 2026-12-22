-- Questions worth asking once the tables above exist.

-- Which accounts became sales-ready since the last run?
SELECT s.domain, s.total, s.people
FROM account_scores(as_of = today()) AS s
INNER JOIN accounts AS a ON a.domain = s.domain
WHERE s.stage = 'mqa' AND a.prev_stage != 'mqa'
ORDER BY s.total DESC;

-- How much traffic can we tie to a company, and by which method? Watch this weekly: a drop means a provider
-- or the identify() call broke, and every score below it is wrong.
SELECT toStartOfWeek(ts) AS week, method, count() AS events, round(100 * events / sum(events) OVER (PARTITION BY week), 1) AS pct
FROM resolved_events
GROUP BY week, method
ORDER BY week, method;

-- Sourced pipeline by platform: each opportunity goes to its last paid visit in the 90 days before it opened.
SELECT last_paid AS platform, count() AS opportunities, sum(amount) AS sourced
FROM
(
    SELECT o.opp_id, any(o.amount) AS amount, argMax(r.utm_source, r.ts) AS last_paid
    FROM opportunities AS o
    INNER JOIN resolved_events AS r ON r.domain = o.domain
    WHERE o.qualified = 'yes' AND r.utm_medium IN ('cpc', 'paid_social', 'programmatic')
      AND toDate(r.ts) < o.created AND toDate(r.ts) >= o.created - 90
    GROUP BY o.opp_id
)
GROUP BY last_paid
ORDER BY sourced DESC;
