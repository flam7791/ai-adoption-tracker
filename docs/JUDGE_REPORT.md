# Judge report - ai-adoption-tracker v0.1.0 - 2026-10-18

Pass 1: isolated reviewer (separate agent, read-only). Pass 2: fixes verified by the builder (self-judged).
Stage: prototype, designed for a pilot.

## Pass 1: 11/16, verdict "fix then ship"

| # | Criterion | Score | Main finding |
|---|---|---|---|
| 1 | Problem framing and evidence honesty | 2 | Hypotheses labelled; no interviews claimed; citation accurate |
| 2 | Scope and prioritisation | 1 | Person-weeks and story points inconsistent |
| 3 | Metrics and pilot design | 1 | "Decisions changed" had no measurement; override guardrail had no consequence |
| 4 | Team handover | 1 | US-10 dependency without owner or date |
| 5 | Working MVP and traceability | 1 | Pack did not show thresholds, though the README said it did; several tests weaker than their criteria |
| 6 | Consistency | 1 | Override flag vs rationale; US-11 committed vs stretch |
| 7 | Boundaries and safety | 2 | Raw emails refused; tool never decides |
| 8 | Hiring-manager read | 2 | Leads with the product case; limitations honest |

## Fixed before release

1. Every check's measured value, threshold and met / not met now rendered in MD and HTML (AC3), with a test.
2. Overrides judged against `recommendation_seen` recorded with each decision, so quarterly committees are covered (D8).
3. Overrides marked "rationale missing" only when no note exists; counts in the pack header.
4. Missing columns reported as a clean error (exit 2), with a test.
5. `changed_by_pack` column makes the outcome metric measurable; rule added for override rate over 30%.
6. Estimates note, US-10 Definition of Ready owner and date, US-11 marked stretch everywhere.
7. Seven tests added (row numbers, CLI error, estimate label, thresholds shown, under-8-weeks, satisfaction branch, overrides across cycles).

## Pass 2 (self-judged)

25/25 tests, 9/9 Done stories traced, scrub clean, fresh-environment install and CLI run verified.
Residual top issue: thresholds and discovery are assumption-led until the pilot (stated in the README).
Verdict: ship as a portfolio prototype.
