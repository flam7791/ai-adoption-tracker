# Team brief: AI use-case adoption tracker

One page for the people who take this from v0.1 to a running pilot. Read this first; everything
else is linked.

## Mission

Give the AI review committee evidence it can challenge, so that pilots that work scale sooner and
pilots that do not stop sooner.

## Where we are

v0.1 works end to end on synthetic data: CSV in, review pack out, every recommendation showing its
evidence ([README](../../README.md#see-it)). Nine stories are Done and proved by tests in CI.
What we do **not** know yet is whether a real committee changes decisions because of it. Finding
that out is the team's job for the next six weeks.

## What done looks like for the next six weeks

1. Sprint 3 delivered: measured minutes saved (US-10) and recommendation history (US-12); the
   import mapping for one platform (US-11) if the stretch lands. See [sprint-plan.md](sprint-plan.md).
2. The pilot committee has run review 1 on the pack, and the measures in
   [05-metrics-and-pilot.md](../product/05-metrics-and-pilot.md) are recorded.
3. Every confirmed problem from the pilot is a backlog item with a failing test.

## Constraints that are not up for debate in this phase

- **The tool recommends; the committee decides** (decision D2). No feature changes a use case's
  stage on its own.
- **No personal data.** Pseudonymised ids only; raw emails refused (D6). Anything touching the
  event schema goes past the DPO before it merges.
- **Definitions are written down.** A change to how a metric is computed updates
  [02-prd.md](../product/02-prd.md) and its test in the same pull request.
- **No new runtime dependencies** without a decision-log entry: the pilot runs on locked-down
  machines.

## Team and decision rights

| Role | Who (planned) | Owns |
|---|---|---|
| Product manager | Flavio | Problem, priorities, backlog order, pilot design, acceptance of stories |
| Tech lead / engineer | to be named | Architecture, code quality, estimates, release |
| Engineer | to be named | Delivery of stories, tests |
| Content / UX designer (20%) | to be named | Report readability, wording of recommendations and reasons |
| Data protection officer | reviewer | Event schema, pseudonymisation, retention of event files |
| CoE head | sponsor | Gate thresholds (with the committee), go / no-go after the pilot |

### RACI for the decisions that come up most

| Decision | PM | Tech lead | Engineer | Designer | DPO | CoE head |
|---|---|---|---|---|---|---|
| Backlog order and sprint goal | **A/R** | C | C | C | I | I |
| Story accepted as Done | **A** | R | R | C | - | - |
| Metric definition changes | **A** | R | C | C | I | C |
| Gate thresholds | C | I | - | - | - | **A** (with committee) |
| Event schema / any personal-data question | R | C | I | - | **A** | I |
| Release to the pilot | R | **A** | C | I | C | I |
| Continue / widen / stop after the pilot | R | C | I | I | C | **A** |

A = accountable (one per row), R = responsible, C = consulted, I = informed.

## How we work

Two-week sprints; planning Monday, demo to the portfolio lead every second Friday (the user is in
the room, not a proxy). Working agreement, Definition of Ready and Definition of Done:
[working-agreement.md](working-agreement.md). Backlog as issues:
`python tools/seed_issues.py --repo <owner>/<repo>` (dry run first).

## Where to start, by role

- **Engineers:** README quick start, then `src/adoption_tracker/gates.py` (the logic the
  committee will argue about), then the tests named after stories in `tests/`.
- **Designer:** open the generated HTML pack; the reasons column is the part users read most.
- **Everyone:** [01-discovery.md](../product/01-discovery.md) hypotheses H1-H4. If something we
  learn contradicts one, say so at the next stand-up, not at the demo.
