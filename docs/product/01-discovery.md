# 1. Discovery: why AI pilots stall between pilot and scale

Status: v0.1, October 2026. Owner: product manager (Flavio).

## How this discovery was done, and what it is not

This is an **assumption-led discovery**. It draws on my own work running AI adoption in large
organisations and on public research. **No user interviews were run for this portfolio MVP.**
Every claim about users below is therefore written as a hypothesis, and
[05-metrics-and-pilot.md](05-metrics-and-pilot.md) says how each one would be tested in the first
four weeks with real users, and what result would kill it.

## The problem

Large groups set up a generative-AI centre of excellence (CoE), and within a year it has a
portfolio: a dozen or more pilots spread across business units, each with an enthusiastic owner.
Few of them become scaled services. Gartner predicted in July 2024 that at least 30% of
generative-AI projects would be abandoned after proof of concept by the end of 2025, citing poor
data quality, inadequate risk controls, escalating costs or unclear business value
([press release](https://www.gartner.com/en/newsroom/press-releases/2024-07-29-gartner-predicts-30-percent-of-generative-ai-projects-will-be-abandoned-after-proof-of-concept-by-end-of-2025)).

The part of that problem this product addresses is narrow on purpose: **the CoE cannot see, in
one comparable view, which pilots are actually used and which are worth what they cost.** So the
quarterly review runs on anecdotes and on whoever presents best. Pilots that should stop keep
running; pilots that should scale wait.

## Who has the problem

| Persona | Job to be done | What hurts today (hypothesis) |
|---|---|---|
| **CoE portfolio lead** (primary user) | "When I prepare the quarterly review, I want every use case's adoption and value on one page, so that I can recommend scale, iterate or stop with numbers." | Assembles the pack by hand from owners' slides; every owner defines "active user" differently; often days of work per review. |
| **Review committee member** (decision maker) | "When I approve or stop a pilot, I want to see the evidence behind the recommendation, so that I can challenge it line by line." | Sees verdicts, not evidence; cannot compare a 40-user pilot with a 400-user one. |
| **Use-case owner** (contributor) | "When my pilot is reviewed, I want the criteria known in advance, so that I know what scaling requires." | Learns the bar at the meeting. |
| **Data protection officer** (constraint holder) | "When usage is tracked, I want no one identified by name, so that adoption tracking does not become staff monitoring." | Usage spreadsheets carry names and emails. |

## Hypotheses (tested in the pilot, see 05)

- **H1 Problem.** Portfolio leads spend more than half a day (four hours) per quarterly review
  assembling adoption evidence by hand. *Kill if* fewer than half of five interviewed leads report over four hours.
- **H2 Value.** A shared, written definition of adoption plus explicit gate thresholds changes at
  least one committee decision per review compared with the anecdote-based process.
  *Kill if* two consecutive reviews change no decision.
- **H3 Feasibility.** Each live use case can emit three event types (task completed, thumbs up,
  thumbs down) with a pseudonymous user id, without platform work. *Kill if* more than a third cannot.
- **H4 Trust.** Committees accept a recommendation they can challenge more readily than a score.
  *Signal:* override rate (decisions that depart from the recommendation) stays below 30%, and
  every override carries a rationale.

## What the evidence does not tell us yet

- Whether "minutes saved per task", today an owner's estimate, is close to reality. This is the
  weakest number in the product and the first thing the roadmap replaces (US-10).
- Whether business units will accept a common definition of adoption at all. The pilot tests
  this with one committee before any wider rollout.

## Alternatives considered

| Option | Why not first |
|---|---|
| The assistant platform's own analytics dashboards | Platform-specific, cover one tool each, no value or cost line, no gate logic. Imported later (US-11). |
| A BI dashboard on a spreadsheet | Fast, but definitions live in formulas nobody reviews, and nothing enforces that a recommendation shows its evidence. |
| A full portfolio-management suite | Months to configure; the CoE needs a decision aid for the next review, not a system of record. |
