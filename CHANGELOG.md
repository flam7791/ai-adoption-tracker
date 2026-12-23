# Changelog

## v0.3.0 - 2026-12-23

- **Added:** a [demo page](https://flam7791.github.io/ai-adoption-tracker/) that runs this repository's own code in the browser. CI tries every option of every control.
- **Added:** `examples/northwind`, this tool's chapter in a [story shared by six tools](https://github.com/flam7791/governed-ai-platform/tree/main/northwind), each using what the others produced.
- CI now checks style, types and a complexity limit; the results are unchanged.
- README: the same short opening as every other project here: the problem, a picture, the result.

## v0.2.0 - 2026-12-22

Some recommendations change: re-run the last pack before comparing it with a new one.

- **Fixed:** a scaled use case that lost exactly 20% of its users is "At risk", as documented. Floating-point error made it "Healthy" (10 to 8 users, 5 to 4, 35 to 28).
- **Fixed:** a scaled use case with no users in two windows is "At risk". It was reported "Healthy".
- **Fixed:** value/cost is compared unrounded: 1.996 no longer passes a gate of 2.0, and 0.996 no longer escapes the stop floor of 1.0. The pack prints the extra digits when rounding would hide the difference.
- **Added:** an evaluation of 28 cases written from the product spec, run in CI, with the v0.1.0 result (22/28) recorded.
- System card; `aief check --strict` in CI, so the repository is held to the portfolio's engineering standards.
- `value_to_cost` in the JSON pack has three decimals instead of two.
- Repository hygiene, no behaviour change: Dependabot for GitHub Actions and Python dependencies; actions/checkout and actions/setup-python at v7, as in the platform repositories; SECURITY.md and CITATION.cff; AGENTS.md for coding agents.

## v0.1.0 - 2026-10-18

First public version: the MVP and its product and team pack.

- Register and event loading with validation and reject counts (US-01, US-02); raw email identifiers refused (US-03)
- Adoption, repeat use, satisfaction and estimated value against cost per use case (US-04, US-05)
- Scale / Iterate / Stop / Insufficient data recommendations with evidence; thresholds in a committee-owned config (US-06); scaled use cases at risk (US-07)
- Review pack as Markdown, HTML and JSON (US-08); committee decisions and overrides (US-09)
- Product pack (discovery, PRD, RICE, roadmap, pilot design, decision log) and team pack (brief, RACI, backlog, sprint plan, working agreement, issue templates); CI enforces that every Done story has a test
