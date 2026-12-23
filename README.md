# ai-adoption-tracker

[![CI](https://github.com/flam7791/ai-adoption-tracker/actions/workflows/ci.yml/badge.svg)](https://github.com/flam7791/ai-adoption-tracker/actions/workflows/ci.yml) [![Licence: MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE) ![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)

**Which AI pilots to scale, change or stop, and why.**

**[Try it in your browser](https://flam7791.github.io/ai-adoption-tracker/)**, nothing to install. Chapter 2 of 6 of the [Northwind story](https://github.com/flam7791/governed-ai-platform/tree/main/northwind): one fictional group, eight AI uses, six tools.

**The problem.** A group soon has a dozen AI pilots and no common view of which ones are used and worth what they cost. Reviews run on anecdotes.

[![The demo page: share of intended users per AI use, with a recommendation for each](docs/img/demo.png)](https://flam7791.github.io/ai-adoption-tracker/)

**The result.** Two spreadsheets in, one recommendation per pilot out, each with the measured value and the threshold behind it. Move the committee's bar in the demo and the recommendations follow. The committee decides.

> Independent project. Every organisation in it is fictional and all data is synthetic.

## Read it as a product case (about 10 minutes)

This repository is as much about the product work as the code. The order a reviewer would want:

| Question | Where |
|---|---|
| What problem, for whom, and how sure are we? | [Discovery](docs/product/01-discovery.md): personas, jobs to be done, four falsifiable hypotheses, what is *not* known |
| What exactly are we building, and not building? | [PRD](docs/product/02-prd.md): goal, non-goals, requirements, gate thresholds, success metrics, risks |
| Why these features first? | [Prioritisation](docs/product/03-prioritisation.md): RICE table with the cut line and the calls worth explaining |
| Where does it go next, and when do we stop? | [Roadmap](docs/product/04-roadmap.md): Now / Next / Later with exit conditions and kill criteria |
| How will we know it works? | [Metrics and pilot](docs/product/05-metrics-and-pilot.md): metric tree, two-cycle pilot, decision rules fixed before launch |
| Which decisions could be questioned later? | [Decision log](docs/product/06-decision-log.md) |
| What does a team get on day one? | [Team brief](docs/team/team-brief.md) (mission, constraints, RACI), [backlog](docs/team/backlog.csv), [sprint plan](docs/team/sprint-plan.md), [working agreement](docs/team/working-agreement.md), issue and PR templates |
| Is "done" real? | [Traceability](docs/team/traceability.md): every Done story is proved by a named test, and CI fails otherwise |
| How would it run in a pilot? | [OPERATIONS.md](OPERATIONS.md): release gate, monitoring, incident runbook |

## See it

![Portfolio review pack for the sample portfolio](docs/img/portfolio-review.png)

The sample portfolio is built to show every answer the tool can give: one pilot ready to scale
(UC01), one scaled service losing users (UC05), one pilot that should stop where the committee chose
to continue with a recorded rationale (UC03, an override), two pilots to iterate, each with the
criterion they miss (UC02, and UC08, which the committee scaled anyway with no rationale, so the
pack marks it in red), one too young to judge (UC06), and three bad event rows counted in the
data-quality section instead of skewing the figures. Below the table, the pack lists every check
behind every recommendation: measured value, threshold, met or not met.

## Quick start

```bash
pip install -e ".[dev]"
adoption-tracker validate --register data/sample/register.csv --events data/sample/events.csv
adoption-tracker review --register data/sample/register.csv --events data/sample/events.csv \
  --decisions data/sample/decisions.csv --as-of 2026-09-30 --out out
# open out/review-2026-09-30.html
pytest -q && python tools/trace.py
```

## How it works

```mermaid
flowchart LR
    R[register.csv] --> V{validate}
    E[events.csv] --> V
    V -- bad rows counted --> Q[data-quality section]
    V --> M[four metrics per use case<br/>adoption, repeat use,<br/>satisfaction, value/cost]
    C[gates.json<br/>committee-owned] --> G
    M --> G{gate checks}
    G --> P[review pack<br/>MD / HTML / JSON]
    D[decisions.csv] --> P
    P --> K((committee<br/>decides))
    K -.-> D
```

| Recommendation | Rule (defaults; the committee owns them in `gates.json`) |
|---|---|
| Insufficient data | live under 4 weeks, or fewer than 5 feedback responses |
| Scale | adoption >= 40%, repeat use >= 50%, satisfaction >= 70% and value/cost >= 2.0, all together |
| Stop | after 8 weeks, adoption < 15%, satisfaction < 50% or value/cost < 1.0, any one |
| Iterate | everything else, naming the criteria not yet met |
| At risk (scaled use cases) | active users down 20% or more on the previous window, no active users at all, or satisfaction under 60% |

Definitions are written once ([`metrics.py`](src/adoption_tracker/metrics.py), the PRD) and
applied to every use case, so a 40-user pilot and a 400-user service are compared the same way.

## Evaluation: the thresholds, tested where they bite

[28 cases](evals/cases.jsonl) written from the product spec, most of them on or next to a threshold,
each with its arithmetic. The runner writes the usage out as events, so the metric definitions and
the gates are tested together. The released version was scored before anything was fixed.

| Version | Cases passed | What failed |
|---|---|---|
| [0.1.0](evals/results/v0.1.0.json) | 22 of 28 | A drop of exactly 20% read as "Healthy" (floating-point error, three cases); a scaled use case nobody used read as "Healthy"; value/cost of 1.996 rounded up into "Scale", and 0.996 out of "Stop" |
| [0.2.0](evals/results/v0.2.0.json) | 28 of 28 | Nothing. A regression result on the cases it was fixed against, not an estimate on new ones |

## From backlog to code

Each story in [`docs/team/backlog.csv`](docs/team/backlog.csv) has acceptance criteria. Each Done
story has at least one test named after it (`test_US06_...`), and
[`tools/trace.py`](tools/trace.py) fails CI if one is missing. A team does not have to trust that
the Definition of Done was followed; the pipeline checks it.
`python tools/seed_issues.py --repo <owner>/<repo>` turns the open stories into GitHub issues
(dry run by default).

## Design decisions

- **Recommend, never decide.** Decisions are recorded separately, with the recommendation the
  committee saw; overrides are allowed but flagged, and marked when no rationale is recorded (D2, D8). A committee that cannot overrule a tool stops using it.
- **"Insufficient data" is an answer.** A young pilot killed by a confident wrong number costs more
  than one more cycle (D4).
- **Value ships as a labelled estimate**, with measured minutes saved as the first Next item (D5).
- **No personal data.** Events with an email address as the user id are refused and never printed (D6).
- **CSV and a generated report, not an app**, for the first pilot (D1).

All entries: [decision log](docs/product/06-decision-log.md).

## Companion MVP

[obligations-register](https://github.com/flam7791/obligations-register) is use case UC06 in the
sample portfolio: a document-intelligence pilot that logs its own runs and reviewer feedback in
this tracker's event format, so its stage-gate review rests on usage.

## How it was built

Context first (a [build spec](docs/build-spec.md) and the discovery), then the loop the user
follows (validate, measure, recommend, decide), then acceptance criteria written before code,
then the build, then the tests, every one tied to a story. The [evaluation](evals/EVALS.md) runs
beside them on every push. The pilot operating model is
in [OPERATIONS.md](OPERATIONS.md); designed for a pilot, operated so far as a prototype on
synthetic data.

## Limitations

Intended use, failure modes and oversight are in the [system card](SYSTEM_CARD.md).

- Value relies on owners' assumed minutes saved until US-10 ships.
- Thresholds are a reasoned starting point, not calibrated on real portfolios.
- A pilot that nobody uses gives no feedback, so it stays at "Insufficient data" however old it is
  (D4). The weeks live and zero users are in the pack; the committee has to read them.
- Discovery is assumption-led; no user interviews were run for this portfolio version (the pilot
  plan starts with them).
- Repeat use as defined saturates for healthy pilots (D7).

## Related repositories

- [ai-value-realisation](https://github.com/flam7791/ai-value-realisation): the value side of the same review. This tracker shows whether a pilot is used; that one shows whether its benefits were measured against a baseline and validated by Finance, and keeps hours freed apart from cash.
- [feedback-to-roadmap](https://github.com/flam7791/feedback-to-roadmap): what users say about a pilot the committee chose to iterate.

## Author

Built by Flavio ([@flam7791](https://github.com/flam7791)). MIT licence.
