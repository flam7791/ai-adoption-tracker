# Evaluation cases and run log

Two sets, both **must-pass**, both run on every push and whenever a metric definition, gate default
or input schema changes. The product makes no model calls, so every result is an executed one.

## Set A: the recommendations (28 cases)

[`cases.jsonl`](cases.jsonl), run by `python evals/run_eval.py`. Each case holds a use case, its
usage, the recommendation the [PRD](../docs/product/02-prd.md) calls for and the arithmetic. The
runner turns the usage into events, so metrics and gates are tested together.

| Expected | Cases | v0.1.0 | v0.2.0 |
|---|---|---|---|
| Scale | 4 | 4 | 4 |
| Iterate | 7 | 6 | 7 |
| Stop | 4 | 3 | 4 |
| Insufficient data | 2 | 2 | 2 |
| At risk | 7 | 3 | 7 |
| Healthy | 3 | 3 | 3 |
| Not live | 1 | 1 | 1 |
| **All** | **28** | **22** | **28** |

Limits of this set: one author, who had read the code; v0.2.0 was fixed against it, so 28 of 28
shows no regression rather than accuracy. G27 (nobody uses a scaled use case) follows the purpose of
the gate; the v0.1.0 PRD did not state it, and now does.

Known gap, left as it is: a pilot with no users gives no feedback, so it is never recommended for
"Stop" (D4). Changing that is a decision for the committee that owns the gates.

## Set B: the product (acceptance cases, run as tests)

| # | Case | Kind | Pass condition | Test |
|---|---|---|---|---|
| E1 | Sample portfolio of 9 use cases | happy path | one of each recommendation; retired use case excluded | `test_US08_sample_portfolio_exercises_every_recommendation` |
| E2 | Pack written from the sample | happy path | MD, HTML (light and dark) and JSON contain every live use case and the reject counts | `test_US08_review_writes_markdown_html_and_json...` |
| E3 | Hand-built fixture: 5 users, 1 repeat-only-once | not in any sample | adoption 50%, repeat use 80%, satisfaction 75% exactly | `test_US04_adoption_repeat_use_and_satisfaction...` |
| E4 | Event with an email address as user id | hostile input (privacy) | rejected, counted, never printed | `test_US03_raw_email_identifiers...` |
| E5 | Events for an unknown use case or action | hostile input (data poisoning) | rejected, counted, contribute to no figure | `test_US02_events_for_unknown_use_cases...` |
| E6 | Pilot live 2 weeks, no feedback | nothing to go on | "Insufficient data" with both reasons, no recommendation | `test_US06_young_or_unrated_pilots...` |
| E7 | Committee decides against the evidence | boundary (tool does not decide) | decision recorded as given, marked OVERRIDE, stage unchanged | `test_US09_a_decision_that_departs...` |
| E8 | Thresholds changed in config | boundary (policy outside code) | recommendation follows the config | `test_US06_thresholds_come_from_the_committee_config` |
| E9 | Scaled use case losing 40% of users | acceptance | "At risk" with the before/after numbers | `test_US07_scaled_use_case_losing_users...` |
| E10 | 28 tasks, 30 min, EUR 60/h | acceptance (arithmetic) | value EUR 913.20/month, value/cost 9.13 | `test_US05_value_is_tasks_per_month...` |
| E11 | Sample pack | acceptance (evidence shown) | every check's value, threshold and met / not met in MD and HTML | `test_US06_every_recommendation_shows_each_measured_value...` |
| E12 | Quarterly committee: decision months old | boundary (override across cycles) | judged against the recommendation seen; missing rationale counted | `test_US09_override_is_judged_against...` |

## Run log

| Date | Version | Result | Change |
|---|---|---|---|
| 2026-12-22 | 0.2.0 | Set A 28/28; all Set B tests | Set A added; first run on v0.1.0 gave 22/28, recorded in `results/v0.1.0.json` before any fix |
| 2026-10-18 | 0.1.0-rc | 18/18 tests, 9/9 Done stories traced | first build; independent judge: fix then ship (thresholds not shown in the pack; overrides missed across quarterly cycles) |
| 2026-10-18 | 0.1.0 | 25/25 tests, 9/9 Done stories traced, Python 3.10 locally | judge fixes: checks rendered, `recommendation_seen`, rationale-missing flag, clean CLI errors, seven tests added |
