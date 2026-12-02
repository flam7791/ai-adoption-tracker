# AGENTS.md

Instructions for coding agents working in this repository.

## Commands

```bash
pip install -e ".[dev]"
pytest -q                          # acceptance tests, one or more per backlog story
python tools/trace.py              # every Done story must have a test
adoption-tracker validate --register data/sample/register.csv --events data/sample/events.csv
adoption-tracker review --register data/sample/register.csv --events data/sample/events.csv --decisions data/sample/decisions.csv --as-of 2026-09-30 --out out
python tools/scrub_check.py .
```

## Invariants nobody may weaken

1. Recommend, never decide: decisions are recorded separately with the recommendation the committee saw; overrides are allowed, flagged, and marked when no rationale is recorded (D2, D8).
2. "Insufficient data" is a valid answer; never force a scale or stop on too few events (D4).
3. Value ships as a labelled estimate until minutes saved are measured (D5).
4. Events with an email address as the user id are refused and never printed (D6).
5. Every new story gets a test; a story is Done only when `tools/trace.py` passes.
