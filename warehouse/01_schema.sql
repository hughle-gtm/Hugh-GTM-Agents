-- ClickHouse schema for account-based scoring.
-- PostHog has no batch export straight to ClickHouse at the time of writing (Dec 2026). The route that works:
--   PostHog batch export -> S3 (Parquet) -> ClickHouse S3Queue or a scheduled INSERT ... SELECT FROM s3(...)
-- Don't page through PostHog's /query API for this. Its docs say it is not a supported export mechanism.

CREATE TABLE IF NOT EXISTS events
(
    event_id    String,
    ts          DateTime,
    visitor_id  String,                      -- PostHog distinct_id
    email       String,                      -- '' until the visitor identifies themselves
    event       LowCardinality(String),
    ip          String,
    utm_source  LowCardinality(String),
    utm_medium  LowCardinality(String)
)
ENGINE = ReplacingMergeTree                  -- exports can deliver a row twice; event_id collapses repeats
ORDER BY (toDate(ts), visitor_id, event_id);

CREATE TABLE IF NOT EXISTS accounts
(
    domain        String,
    name          String,
    industry      LowCardinality(String),
    employees     UInt32,
    region        LowCardinality(String),
    tech          String,                    -- pipe separated
    crm_status    LowCardinality(String),
    prev_stage    LowCardinality(String),
    alias_domains String,                    -- pipe separated
    est_reach     UInt32
)
ENGINE = MergeTree ORDER BY domain;

CREATE TABLE IF NOT EXISTS ip_lookups
(
    ip          String,
    provider    LowCardinality(String),
    domain      String,
    confidence  Float64,
    ip_type     LowCardinality(String)       -- business | isp | hosting
)
ENGINE = MergeTree ORDER BY (ip, provider);

CREATE TABLE IF NOT EXISTS intent
(
    domain  String,
    week    Date,
    topic   LowCardinality(String),
    score   Float64
)
ENGINE = MergeTree ORDER BY (domain, topic, week);

CREATE TABLE IF NOT EXISTS opportunities
(
    opp_id     String,
    domain     String,
    created    Date,
    amount     Float64,
    status     LowCardinality(String),       -- open | won | lost
    qualified  LowCardinality(String)        -- yes | no
)
ENGINE = MergeTree ORDER BY (domain, created);

-- Weights live in a table so a change is an INSERT with a date on it, not a hidden edit to a query.
CREATE TABLE IF NOT EXISTS signal_weights
(
    event           LowCardinality(String),
    weight          Float64,
    half_life_days  Float64
)
ENGINE = MergeTree ORDER BY event;
