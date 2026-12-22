# System card: ai-adoption-tracker

| | |
|---|---|
| Type | Rule-based stage-gate recommendations from usage data |
| Model | The code is deterministic, has no dependencies, makes no model or network call and runs offline. |
| Stage | Prototype on synthetic data; [OPERATIONS.md](OPERATIONS.md) is a sample operating model |

## Intended use

Give a review committee the evidence to scale, iterate or stop each AI pilot, and to see which
scaled use cases are losing users.

## Out of scope

- Deciding: decisions are recorded separately, and may go against the recommendation
- Monitoring individual staff
- Proving value: value is an estimate from assumed minutes saved

## Data

Synthetic usage events with pseudonymous ids. An event with an email address as the user id is
refused and never printed.

## How it can fail

- **A confident answer from thin data.** Under four weeks or five feedback responses, the tool
  recommends nothing.
- **A threshold is applied wrongly at the margin.** v0.1.0 read an exact 20% drop as healthy. 28
  cases, most of them on a threshold, now guard this.
- **A pilot nobody uses stays at "Insufficient data"** because it gets no feedback. The committee
  has to read the weeks live and the user count.
- **Value looks measured.** It rests on the owner's assumption and is labelled so everywhere.

## Evaluation

28 cases written from the product spec, a gate in CI: 28 of 28 for v0.2.0 (v0.1.0: 22), a regression
result. See [evals/EVALS.md](evals/EVALS.md).

## Human oversight

The committee owns the thresholds and takes each decision. A decision against the recommendation is
flagged, and marked when it has no rationale.

## Running without a commercial API

Nothing to configure: there is no model in this version.
