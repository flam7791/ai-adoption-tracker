# Sprint plan

Planning assumption: two engineers, two-week sprints, 16 points per sprint (a guess until three
sprints of real velocity exist). Sprints 1 and 2 are the MVP in this repository: planned as
sprints so the scope and estimates can be inspected, but **built by one person for this
portfolio**, so the velocity is not evidence about a team. Sprint 3 is the first team sprint.

## Sprint 1 - "the numbers are right and comparable" (Done)

Goal: from two CSV files, every live use case has the same four metrics, and bad rows are counted
instead of silently skewing them.

| Story | Points | Result |
|---|---|---|
| US-01 Register with validation | 3 | Done |
| US-02 Events checked against the register | 3 | Done |
| US-03 Refuse raw personal identifiers | 2 | Done |
| US-04 Adoption, repeat use, satisfaction | 5 | Done |
| US-05 Estimated value against cost | 3 | Done |
| **Total** | **16** | |

Demo: the portfolio lead sees their portfolio's metrics and the reject counts.

## Sprint 2 - "a pack the committee can challenge" (Done)

Goal: the portfolio lead produces the review pack in one command, and every recommendation shows
its evidence.

| Story | Points | Result |
|---|---|---|
| US-06 Gate recommendations with reasons | 5 | Done |
| US-07 Scaled use cases at risk | 3 | Done |
| US-08 Review pack MD / HTML / JSON | 5 | Done |
| US-09 Decisions and overrides | 3 | Done |
| **Total** | **16** | |

Demo: the pack for the sample portfolio (one of each recommendation, one override).

## Sprint 3 - "value the committee can trust" (next; first team sprint)

Goal: the value line in the pack is measured, not assumed, for use cases with enough survey
responses; and the committee can see which pilots are stuck.

| Story | Points | Notes |
|---|---|---|
| US-10 Measured minutes saved (pulse survey) | 5 | Definition of Ready: survey channel and response file format (`survey.csv`: date, use_case_id, minutes_saved) agreed with HR and the DPO. Owner: PM. Due: refinement session of sprint 2, week 2 |
| US-12 Recommendation history, "stuck in Iterate" | 3 | Source: the JSON packs of earlier reviews (`review-*.json`) |
| US-11 Platform analytics import, one platform | 8 | Stretch: which platform depends on pilot week-1 data; split if not ready |
| **Total** | **16** (8 committed + 8 stretch) | |

Risks for the sprint: the survey channel is not agreed in time (then US-10 drops and US-11 moves
in); the platform export format changes (US-11 is explicitly stretch).

## Carry-over rule

Anything not Done at sprint end goes back to the top of the backlog with its estimate re-checked;
nothing is "90% done".
