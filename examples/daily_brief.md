# Daily brief, 2026-12-15

_Sample data for Lanternbase, a made-up incident-response software company._

**2 alerts, 8 decisions waiting, 7 accounts newly sales-ready.** 80% of web events were tied to a company.

## Fix first

| severity | platform | name | kind | detail |
|---|---|---|---|---|
| critical | google | search_ga_all_all_all_incident-software_202612 | tracking_break | 0 conversions in 4 days, 5.2 expected (chance 0.6%). Check the tag before touching budget |
| high | reddit | brand_rd_all_software_aware_on-call-stories_202612 | spend | spend +161% against its 28-day median (z +32.1) |

## Needs your decision

| id | type | platform | entity_name | change | reason | policy_note |
|---|---|---|---|---|---|---|
| 7ad37a8aa6 | budget_increase | google | search_ga_all_all_all_pagerduty-alternative_202612 | $140 to $168 a day | on track to spend 71% of budget with cost per conversion under target | autonomy=approve |
| aee4361b85 | budget_decrease | linkedin | abm_li_t1_fintech_engaged_roi-guide_202612 | $180 to $144 a day | on track to spend 130% of budget | autonomy=approve |
| 52d1bac661 | audience_sync | linkedin | LinkedIn: tier 1, engaged or sales-ready | see reason | +2 / -2 accounts | 50% churn is over the 40% automatic limit |
| ee8a1846e6 | audience_sync | stackadapt | StackAdapt: good fit, not aware yet | see reason | +5 / -0 accounts | 56% churn is over the 40% automatic limit |
| 09f3f999f2 | audience_sync | google | Google: known contacts at warm accounts | see reason | +9 / -1 accounts; reach 29 is under the 100 minimum, so it won't serve yet | 333% churn is over the 40% automatic limit |
| 24ab78ef32 | add_keyword | google | incident management tool for sre | add 'incident management tool for sre' (exact) | 4 conversions and not yet a keyword | autonomy=approve |
| 25c152cdd6 | add_keyword | google | pagerduty alternative for healthcare | add 'pagerduty alternative for healthcare' (exact) | 2 conversions and not yet a keyword | autonomy=approve |
| 9bb53b4621 | add_keyword | google | lanternbase pricing | add 'lanternbase pricing' (exact) | 3 conversions and not yet a keyword | autonomy=approve |

## Worth a look (no change proposed)

- search_ga_all_all_all_incident-software_202612: frozen. open tracking_break alert; fix that before any budget change
- abm_li_t1_healthcare_aware_downtime-report_202612: hold. underpacing, but cost per conversion ($1014) is over the $350 target. Move the money instead of forcing it
- abm_sa_t1_fintech_unaware_ctv-story_202612: constrained. spends only 54% of its daily budget; more budget won't help. Check bids, audience size and disapprovals
- brand_rd_all_software_aware_on-call-stories_202612: frozen. open spend alert; fix that before any budget change
- Search term "on call software for hospitals" ($260): contains protected phrase 'on call software'; a person decides
- Search term "incident management course" ($90): blocking 'course' would also block converting 'incident command course for sre teams'

## Accounts for Sales today

| name | total | people | why |
|---|---|---|---|
| Medlantern | 98.9 | 4 | fit 100, 4 people, top signals: demo_request, webinar_attended, content_download; intent on on-call-management |
| Quillbank | 96.6 | 2 | fit 100, 2 people, top signals: signup, demo_request, webinar_attended; intent on incident-response |
| Larkfield Systems | 83.5 | 4 | fit 100, 4 people, top signals: pricing_view, content_download, ad_click; intent on on-call-management |
| Brightledger | 82.5 | 4 | fit 100, 4 people, top signals: content_download, pricing_view, docs_view; intent on on-call-management |
| Stackmoor | 79.9 | 3 | fit 100, 3 people, top signals: demo_request, signup, webinar_attended |
| Fernhollow Health | 76.5 | 4 | fit 100, 4 people, top signals: content_download, ad_click, docs_view; intent on incident-response |
| Cartwheel | 75.7 | 2 | fit 100, 2 people, top signals: content_download, pricing_view, docs_view; intent on incident-response |

## Cleared by policy (nothing has been sent)

- audience-builder: audience_sync on linkedin, LinkedIn: open opportunities: +2 / -0 accounts
- audience-builder: consent_removal on google, Google: known contacts at warm accounts: 1 contact(s) withdrew consent
- audience-builder: audience_sync on meta, Meta: contacts at PagerDuty accounts: +1 / -0 accounts; reach 9 is under the 100 minimum, so it won't serve yet
- creative-producer: creative_refresh_brief on linkedin, Your on-call rota is a retention problem: CTR 0.83% at launch, 0.46% now; frequency 4.6
- creative-producer: creative_refresh_brief on stackadapt, Incidents don't wait for stand-up: CTR 0.26% at launch, 0.14% now; frequency 8.3
- search-term-miner: add_negative on google, incident response jobs: 'jobs' signals the wrong intent
- search-term-miner: add_negative on google, free incident report template: 'free' signals the wrong intent
- search-term-miner: add_negative on google, fire department incident command: $372 spent, 0 conversions, target is $220
- search-term-miner: add_negative on google, incident response definition: 'definition' signals the wrong intent
- search-term-miner: add_negative on google, security incident response retainer: $348 spent, 0 conversions, target is $220

## Spend and pipeline

| platform | spend | sourced_opps | sourced | influenced | pipeline_per_dollar |
|---|---|---|---|---|---|
| google | 17856 | 4 | 178000 | 298000 | 10.0 |
| linkedin | 17186 | 0 | 0 | 310000 | 0.0 |
| stackadapt | 7140 | 2 | 208000 | 232000 | 29.1 |
| reddit | 2322 | 0 | 0 | 0 | 0.0 |
| meta | 2037 | 0 | 0 | 0 | 0.0 |

Sourced gives each opportunity to one platform (last paid visit), so it can be added up. Influenced overlaps between platforms, so it can't.
