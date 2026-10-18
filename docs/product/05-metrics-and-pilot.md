# 5. Metrics and pilot design

## Metric tree

```mermaid
flowchart TD
    NS["North star<br/>Review pack produced in under 1 hour<br/>with evidence behind every line"]
    NS --> O1["Outcome: decisions changed by evidence<br/>(>= 1 per review)"]
    NS --> O2["Adoption of the product:<br/>share of live use cases emitting events (80%)"]
    O1 --> G1["Guardrail: override rate < 30%,<br/>100% with rationale"]
    O2 --> G2["Guardrail: zero rows with personal data<br/>after the first cycle"]
    O2 --> I1["Input: owners know the gate thresholds<br/>before the review"]
```

## Pilot: one committee, two review cycles

| Item | Plan |
|---|---|
| Who | One CoE review committee, its portfolio lead, 6-10 live use cases |
| Duration | Two quarterly cycles (or two monthly cycles if the committee meets monthly) |
| Baseline | Portfolio lead logs time spent on the last manual pack (H1); committee minutes of the last review (H2) |
| Week 0 | Interview five portfolio leads or committee members (H1). Agree thresholds with the committee chair. DPO signs off the event schema |
| Weeks 1-4 | Owners start emitting the four events (H3). Weekly `validate` run; reject counts shared with owners |
| Review 1 | Pack produced by the tool alongside the usual slides. Record time, decisions, overrides |
| Review 2 | Pack produced by the tool only. Same measures |

## Decision rules, fixed before launch

| Result after two reviews | Decision |
|---|---|
| Prep time under 1 hour **and** at least one decision changed per review | Widen to a second committee; start v0.2 |
| One of the two met | Iterate: fix the weaker part, run one more cycle |
| Neither met | Stop; write up why (product kill criteria in [04](04-roadmap.md)) |
| Override rate over 30% in a review | Before the next review, the committee revisits the gate thresholds; the overrides' rationales are the input |
| Any personal-data reject after cycle 1, or a DPO objection | Pause until resolved, regardless of the above |

## What is instrumented in v0.1, and what is manual

Instrumented by the tool: reject counts by rule, overrides and overrides without a rationale,
decisions changed by the pack (from the `changed_by_pack` column the secretary fills in at the
meeting), use cases emitting events. Manual (by design, for a two-cycle pilot): preparation time,
interview notes.
Automating these is not worth it until the pilot says the product should continue.
