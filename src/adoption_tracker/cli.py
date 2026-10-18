"""Command line: `adoption-tracker validate` and `adoption-tracker review`."""
from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

from . import __version__
from .data import load
from .gates import load_config
from .render import html_page, markdown, to_json
from .review import build, load_decisions


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="adoption-tracker", description="AI use-case adoption tracker")
    ap.add_argument("--version", action="version", version=__version__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p: argparse.ArgumentParser) -> None:
        p.add_argument("--register", required=True, help="use-case register CSV")
        p.add_argument("--events", required=True, help="usage events CSV")

    v = sub.add_parser("validate", help="check the inputs and list data issues")
    common(v)

    r = sub.add_parser("review", help="build the portfolio review")
    common(r)
    r.add_argument("--as-of", required=True, help="review date, YYYY-MM-DD")
    r.add_argument("--config", help="gate thresholds JSON (defaults built in)")
    r.add_argument("--decisions", help="committee decisions CSV")
    r.add_argument("--out", default="out", help="output folder")

    a = ap.parse_args(argv)
    try:
        loaded = load(a.register, a.events)
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if a.cmd == "validate":
        print(f"use cases: {len(loaded.use_cases)}  events: {len(loaded.events)}  issues: {len(loaded.issues)}")
        for i in loaded.issues:
            print(f"  {i.source} row {i.row}: {i.rule}: {i.detail}")
        return 1 if any(i.source == "register" for i in loaded.issues) else 0

    rv = build(loaded, date.fromisoformat(a.as_of), load_config(a.config), load_decisions(a.decisions))
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    stem = f"review-{rv.as_of.isoformat()}"
    (out / f"{stem}.md").write_text(markdown(rv), encoding="utf-8")
    (out / f"{stem}.html").write_text(html_page(rv), encoding="utf-8")
    (out / f"{stem}.json").write_text(to_json(rv), encoding="utf-8")
    labels = ", ".join(f"{r.use_case.id}={r.recommendation.label}" for r in rv.rows)
    print(f"wrote {out / stem}.(md|html|json)\n{labels}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
