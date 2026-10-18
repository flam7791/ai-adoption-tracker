# Operations: sample operating model for the pilot

Designed for a pilot; operated so far as a prototype on synthetic data. Thresholds below are the
plan, not measurements.

## 1. Release gate (ticked before each release to the pilot)

- [ ] CI green: all tests, `tools/trace.py` (every Done story has a test), scrub check
- [ ] Sample portfolio still produces one of each recommendation (`test_US08_sample_portfolio...`)
- [ ] Any change to metric definitions or gate defaults is in the PRD and the CHANGELOG
- [ ] DPO consulted if the event schema changed
- [ ] Previous release tag kept; the portfolio lead knows how to run it
- [ ] Portfolio lead told what changed, in two lines

A release that fails any line does not go out.

## 2. Rollout

One committee, 6-10 live use cases, two review cycles. Success metric and decision rules are fixed
in [05-metrics-and-pilot.md](docs/product/05-metrics-and-pilot.md) before launch: widen when prep
time is under one hour **and** at least one decision per review changed; stop when neither.

## 3. Monitoring

| Signal | Source | Frequency | Alert when |
|---|---|---|---|
| Use cases emitting events | `validate` output vs register | weekly | under 80% of live use cases by review 2 |
| Rejected rows | data-quality section, by rule | weekly | any `raw-email-rejected` after cycle 1; any rule over 1% of rows |
| Override rate | decisions.csv | per review | over 30%, or any override without a rationale |
| Pack preparation time | portfolio lead's log | per review | over 1 hour |
| Quality of recommendations | sampled review: 5 use cases per cycle re-checked by hand against the raw events | per review | any figure off by more than 1 percentage point |

There is no usage telemetry from the tool itself (it is a local command); the signals above are
the ones a two-cycle pilot needs. Format of the log: [ops/sample-monitoring-log.csv](ops/sample-monitoring-log.csv)
(invented values).

## 4. Feedback into tests

Every confirmed problem (a wrong figure, a misleading reason, a reject that should not have been)
becomes a test named after its story, failing, before the fix is merged.

## 5. Change and drift

Re-run the full test suite and regenerate the sample pack when: a metric definition or gate
default changes; the register or event schema changes; the source platform's export changes.
Roll back to the previous tag if a review is due within a week and the fix is not ready.

## 6. Incident runbook

| Incident | Detected by | Contain | Tell | Follow-up |
|---|---|---|---|---|
| Wrong figure relied on in a review | sampled re-check, or a member challenges a number | withdraw the pack; re-issue from the previous tag | committee chair, portfolio lead | failing test, fix, CHANGELOG line, note in the minutes |
| Personal data in an event file | `raw-email-rejected` count, or a manual spot check | delete the file at source; re-export pseudonymised | DPO the same day | schema check moved upstream; retention of event files reviewed |
| Recommendation gamed (inflated task logging) | weekly sparkline outliers; repeat use far below volume | flag the use case as "under review" in the minutes | use-case owner, CoE head | add the pattern as a data-quality rule |

## 7. Ownership and retirement

Owner: product manager. Backup: tech lead. Review every three months with the CoE head. Retire if
the committee stops using the pack for two consecutive reviews, or if the platform's own analytics
covers the same need: tell the committee, archive the repository with its last test run.
