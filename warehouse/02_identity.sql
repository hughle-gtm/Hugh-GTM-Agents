-- De-anonymization waterfall. Same rules as gtm_agents/identity.py:
-- known work email, then two providers agreeing, then one provider at 0.80 or better, otherwise unresolved.

CREATE OR REPLACE VIEW domain_map AS
SELECT domain AS any_domain, domain AS account_domain FROM accounts
UNION ALL
SELECT arrayJoin(splitByChar('|', alias_domains)) AS any_domain, domain AS account_domain
FROM accounts WHERE alias_domains != '';

CREATE OR REPLACE VIEW visitor_identity AS
SELECT
    visitor_id,
    argMax(lower(email), ts)                       AS person,
    argMax(splitByChar('@', lower(email))[-1], ts) AS email_domain
FROM events
WHERE position(email, '@') > 0
  AND splitByChar('@', lower(email))[-1] NOT IN
      ('gmail.com', 'outlook.com', 'hotmail.com', 'yahoo.com', 'icloud.com', 'proton.me', 'lanternbase.example')
GROUP BY visitor_id;

CREATE OR REPLACE VIEW ip_identity AS
SELECT
    l.ip                                                            AS ip,
    count()                                                         AS answers,
    uniqExact(if(m.account_domain = '', l.domain, m.account_domain)) AS companies,
    any(if(m.account_domain = '', l.domain, m.account_domain))      AS company,
    max(l.confidence)                                               AS best
FROM ip_lookups AS l
LEFT JOIN domain_map AS m ON m.any_domain = l.domain
WHERE l.ip_type = 'business' AND l.domain != 'lanternbase.example'
GROUP BY l.ip;

CREATE OR REPLACE VIEW resolved_events AS
SELECT
    e.event_id AS event_id, e.ts AS ts, e.event AS event, e.utm_source AS utm_source, e.utm_medium AS utm_medium,
    multiIf(v.person != '',                          'known_person',
            i.answers >= 2 AND i.companies = 1,      'provider_agree',
            i.answers = 1 AND i.best >= 0.80,        'single_provider',
                                                     'unresolved') AS method,
    multiIf(method = 'known_person', if(m.account_domain = '', v.email_domain, m.account_domain),
            method = 'unresolved', '', i.company)    AS domain,
    if(v.person != '', v.person, e.visitor_id)       AS person
FROM (SELECT * FROM events FINAL) AS e
LEFT JOIN visitor_identity AS v ON v.visitor_id = e.visitor_id
LEFT JOIN ip_identity      AS i ON i.ip = e.ip
LEFT JOIN domain_map       AS m ON m.any_domain = v.email_domain;
