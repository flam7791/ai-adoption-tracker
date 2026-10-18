# 3. Prioritisation: what made v0.1, and what did not

Method: RICE (Reach x Impact x Confidence / Effort). Reach = review cycles or use cases touched per
quarter in the pilot (scale 1-10); Impact 0.5 / 1 / 2 / 3; Confidence 50 / 80 / 100%; Effort in
person-weeks, estimated before the build. Scores are relative, for ordering only; rows are grouped
by decision. The v0.1 cut line adds up to about 7 person-weeks, which is what the goal ("one review
cycle run on evidence") needs. The sprint plan then sizes the same stories in points (32 points,
two sprints for two engineers, 8 person-weeks of capacity); the two estimates were made separately
and the gap is the slack.

| Candidate | R | I | C | E | RICE | Decision |
|---|---|---|---|---|---|---|
| Common metric definitions (US-04) | 10 | 3 | 100% | 1.0 | **30.0** | v0.1: without it nothing is comparable |
| Validation and reject counts (US-01, US-02) | 10 | 2 | 100% | 1.0 | **20.0** | v0.1: a review pack built on silent bad data is worse than none |
| Gate recommendations with evidence (US-06) | 10 | 3 | 80% | 1.5 | **16.0** | v0.1: the reason the committee would use it |
| Review pack MD/HTML/JSON (US-08) | 10 | 2 | 100% | 1.5 | **13.3** | v0.1 |
| Privacy guard on identifiers (US-03) | 10 | 1 | 100% | 0.5 | **20.0** | v0.1: low effort, and a blocker for any real pilot |
| Value vs cost estimate (US-05) | 8 | 2 | 50% | 0.5 | **16.0** | v0.1, labelled as an estimate (confidence is the issue, not effort) |
| Decisions and overrides (US-09) | 6 | 2 | 80% | 0.5 | **19.2** | v0.1: closes the loop between evidence and decision |
| Scaled use cases at risk (US-07) | 4 | 2 | 80% | 0.5 | **12.8** | v0.1 |
| Measured minutes saved via pulse survey (US-10) | 8 | 3 | 80% | 1.5 | **12.8** | **Next**: needs a survey channel agreed with HR and the DPO first |
| Recommendation history, "stuck in Iterate" (US-12) | 6 | 2 | 80% | 0.5 | **19.2** | **Next**: needs two reviews of data to be useful at all |
| Platform analytics import (US-11) | 8 | 2 | 50% | 3.0 | **2.7** | **Next**: high effort, and which platform comes first is unknown until the pilot |
| Business-unit filtered views (US-13) | 4 | 1 | 80% | 1.5 | **2.1** | Later: only matters once packs go to units |
| Link to intake record and risk tier (US-14) | 4 | 1 | 50% | 0.5 | **4.0** | Later |
| Web app with logins | 6 | 1 | 50% | 6.0 | 0.5 | **Not planned**: a generated report meets the v0.1 goal |
| Automatic stage changes | 10 | 1 | 50% | 0.5 | 10.0 | **Rejected**: conflicts with "the committee decides" (D2) |

## Two calls worth explaining

- **Value went in despite low confidence.** A committee asked to scale something will ask "what
  is it worth?" whatever we ship. Shipping a labelled estimate now, and a measured one next, is
  better than leaving the question to slideware.
- **History (US-12) scores high but waits.** It is only useful after two review cycles exist, so
  building it in v0.1 would deliver nothing until the second review.
