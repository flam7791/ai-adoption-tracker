# 2. Product requirements: AI use-case adoption tracker v0.1

Status: approved for MVP build, October 2026. Owner: product manager. Reviewers (planned): CoE head,
data protection officer, tech lead.

## Problem statement

The CoE review committee decides which AI pilots to scale, iterate or stop without comparable
evidence of use and value. The result is slow scaling of what works and long tails of pilots that
do not. (Evidence and hypotheses: [01-discovery.md](01-discovery.md).)

## Goal for v0.1

**One review cycle run on evidence.** A portfolio lead produces the quarterly review pack from two
CSV files in under an hour, and every recommendation in it shows the measured values and the
thresholds behind it.

## Non-goals for v0.1

- Not a system of record for use cases (the register stays a spreadsheet the CoE already keeps).
- Not automatic decisions: the tool recommends, the committee decides, and overrides are allowed.
- No connectors to assistant platforms (CSV export first; connectors are US-11).
- No measurement of individuals: user ids are pseudonymised before they reach the tool.
- No user interface beyond a generated report.

## Users and the core flow

1. The portfolio lead exports the **register** (one row per use case) and the **usage events**
   (date, use case, pseudonymous user, action).
2. `adoption-tracker validate` lists bad rows by rule; the lead fixes or accepts them.
3. `adoption-tracker review --as-of <date>` produces the pack: Markdown for the committee paper,
   HTML to project, JSON for other tools.
4. The committee decides; the secretary records each decision in `decisions.csv` with the
   recommendation the committee saw and whether the pack changed the decision. The next pack shows
   them, flags overrides, and marks the ones without a rationale.

## Requirements

| ID | Requirement | Priority | Story |
|---|---|---|---|
| R1 | Load the register and events from CSV; reject bad rows with row and rule, never stop on one bad row | Must | US-01, US-02 |
| R2 | Refuse events whose user id is an email address, without echoing it | Must | US-03 |
| R3 | Apply one written definition of adoption, repeat use and satisfaction to every use case | Must | US-04 |
| R4 | Show estimated value per month against running cost, labelled as an estimate | Must | US-05 |
| R5 | Recommend Scale / Iterate / Stop / Insufficient data for pilots, and list each check's measured value and threshold in the pack | Must | US-06 |
| R6 | Read gate thresholds from a config file owned by the committee | Must | US-06 |
| R7 | Flag scaled use cases losing users or satisfaction | Should | US-07 |
| R8 | Produce the pack as Markdown, HTML (light and dark) and JSON | Must | US-08 |
| R9 | Show the latest committee decision; flag overrides against the recommendation the committee saw, and whether a rationale is recorded; count decisions changed by the pack | Should | US-09 |

Acceptance criteria per story: [../team/backlog.csv](../team/backlog.csv). Each Done story is proved
by a named test ([../team/traceability.md](../team/traceability.md)).

## Default gate thresholds (committee-owned, in config)

| Gate | Rule |
|---|---|
| Insufficient data | live under 4 weeks, or under 5 feedback responses in the window |
| Scale | adoption >= 40% **and** repeat use >= 50% **and** satisfaction >= 70% **and** value/cost >= 2.0 |
| Stop | after 8 weeks, adoption < 15% **or** satisfaction < 50% **or** value/cost < 1.0 |
| Iterate | everything else, naming the criteria not yet met |
| At risk (scaled) | active users down 20%+ on the previous window, no active users at all, or satisfaction under 60% |

Why these numbers: they are a starting position for the committee to argue with, not a finding.
The decision log ([06](06-decision-log.md), D3) records why they live in config.

## Success metrics

| Metric | Type | Target for the pilot | Source |
|---|---|---|---|
| Time to produce the review pack | North star (user value) | from the week-0 baseline (H1 expects over four hours) to under 1 hour | portfolio lead's log, before and after |
| Decisions changed by the evidence | Outcome | at least 1 per review (H2) | `changed_by_pack` in decisions.csv, recorded by the secretary at the meeting; counted in the pack |
| Override rate | Guardrail (trust) | under 30%, 100% with rationale (H4) | decisions.csv |
| Share of live use cases emitting events | Adoption of the product | 80% by the second review (H3) | register vs events |
| Rows rejected for personal data | Guardrail (privacy) | 0 after the first cycle | data-quality section |

## Risks

| Risk | Mitigation |
|---|---|
| Owners game the metrics (log tasks to reach the bar) | Repeat use and satisfaction sit next to volume; outliers visible in the weekly sparkline; sampled review in OPERATIONS.md |
| "Value" is trusted more than it deserves | Labelled as an estimate everywhere; replaced by measured minutes saved in US-10 |
| Tracking reads as staff monitoring | Pseudonymised ids only, raw emails refused, no per-user output; data protection officer is a reviewer of this PRD |
| The committee ignores the tool | Pilot with one committee, success metric fixed before launch, stop rule in OPERATIONS.md |

## Release criteria for v0.1

All Must stories Done and proved by tests in CI; the sample portfolio exercises every
recommendation; the scrub check is clean; the README states that data is synthetic.
