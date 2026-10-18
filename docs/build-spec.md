# Build spec - ai-adoption-tracker v0.1.0

Type: product MVP (command-line tool + generated report)    Platform: Python 3.10+, no runtime dependencies
Stage: prototype, designed for a pilot (OPERATIONS.md is the pilot operating model)
Owner: product manager (Flavio)    Backup: tech lead (to be named at pilot)
Users: CoE portfolio lead (runs it), review committee (reads it)
Spend cap: none (no model calls)
Confidentiality: public; all data synthetic; fictional company (Northwind Group)

## Job
A portfolio lead gives it the use-case register and usage events; they get back a review pack in
which every recommendation shows its evidence.

## Loop
- Intake: register CSV, events CSV, optional decisions CSV and gate config
- Step 1 Validate: reject bad rows by rule, count them -> `validate`
- Step 2 Measure: four metrics and value per use case for the window
- Step 3 Recommend: gate checks with values and thresholds; "Insufficient data" when too young or unrated
- Step 4 Pack: MD / HTML / JSON; decisions and overrides shown
- Human checkpoint: the committee decides; the tool never changes a stage
- Fallbacks: missing column -> stop with its name; bad row -> skip and count; no feedback -> satisfaction n/a
- Never: stores or prints raw email identifiers; presents value as measured

## Acceptance criteria
- AC1 Every Done backlog story is proved by a named test (CI: tools/trace.py)
- AC2 The sample portfolio exercises every recommendation label
- AC3 Every recommendation's reasons cite the measured value and the threshold
- AC4 No event with an email identifier contributes to any figure, and the identifier is never output

## Assumptions
- [ASSUMPTION] Four event types are enough for a first pilot (H3 tests this)
- [ASSUMPTION] Default thresholds are a starting position for the committee, not a finding
