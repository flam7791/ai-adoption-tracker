# 6. Product decision log

One entry per decision that someone could reasonably question later. Newest last.

### D1 - CSV in, report out; no app for v0.1 (Oct 2026)
**Context.** The CoE already keeps its register in a spreadsheet; platforms export usage as CSV.
**Decision.** The MVP is a command-line tool that reads CSV and writes a report.
**Trade-off.** No interactivity, no logins. In exchange: zero integration work for the pilot, and
the definitions live in reviewed code rather than spreadsheet formulas.
**Revisit when.** More than one committee uses it, or units need filtered views (US-13).

### D2 - The tool recommends; the committee decides (Oct 2026)
**Context.** Automating stage changes is easy and was proposed.
**Decision.** Recommendations only, each with its checks; decisions recorded separately; overrides
allowed but flagged for a rationale.
**Why.** A committee that cannot overrule a tool will stop using it. An override with a rationale
is useful information about the thresholds.

### D3 - Gate thresholds in a committee-owned config, not in code (Oct 2026)
**Decision.** Defaults ship in code; the committee's JSON file overrides them.
**Why.** The numbers are policy, not engineering. Changing them should be a committee decision
recorded in their minutes, not a pull request.

### D4 - "Insufficient data" is a first-class answer (Oct 2026)
**Decision.** Under 4 weeks live or under 5 feedback responses, the tool refuses to recommend.
**Why.** The cost of a confident wrong recommendation on a young pilot (killed too early) is
higher than the cost of waiting one cycle.

### D5 - Value ships as a labelled estimate (Oct 2026)
**Decision.** Value uses the owner's assumed minutes saved, labelled as such everywhere, with a
measured replacement next (US-10). See [03](03-prioritisation.md).

### D6 - Pseudonymised identifiers only; raw emails refused (Oct 2026)
**Decision.** The tool rejects any event whose user id looks like an email and never prints it.
Producers pseudonymise upstream.
**Why.** Adoption tracking must not become staff monitoring; it is also the condition for a DPO
to approve the pilot.

### D7 - Repeat use defined as active in 2+ weeks of a 4-week window (Oct 2026)
**Context.** With the sample data, most healthy pilots score near 100%, so the measure separates
weak pilots (UC05 at 46%) better than strong ones.
**Decision.** Keep the simple definition for v0.1; revisit after the pilot with real data
(candidate: active in 3+ of 4 weeks).

### D8 - Overrides judged against the recommendation the committee saw (Oct 2026)
**Context.** Comparing a decision with *today's* recommendation fails for quarterly committees:
by the next pack, the evidence has moved and the decision is out of the window.
**Decision.** Each decision records `recommendation_seen`; overrides are judged against it, and
the pack marks overrides without a rationale. Decisions without it fall back to today's
recommendation inside the window.

### D9 - Evaluate at the thresholds, separately from the story tests (Dec 2026)
**Context.** All 25 tests of v0.1.0 were green while a drop of exactly 20% read as "Healthy".
**Decision.** 28 cases written from the PRD, most of them on or next to a threshold, run in CI as a
gate. Values are compared unrounded, and the pack prints extra digits when rounding would hide a
near miss.
**Why.** A committee will argue about the case that sits on the line, so the tool has to be right
there first.
