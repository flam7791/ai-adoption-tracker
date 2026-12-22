"""Evaluate the recommendations on portfolios built event by event from the product spec.

    python evals/run_eval.py                 # print the result; exit 1 if any case fails
    python evals/run_eval.py --out FILE.json # also record it

Each case in cases.jsonl describes a use case and its usage, the recommendation the spec
(docs/product/02-prd.md) calls for, and the arithmetic behind it. The runner writes the usage out
as events, so the metric definitions are tested together with the gates.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))

from adoption_tracker import __version__  # noqa: E402
from adoption_tracker.data import Event, UseCase  # noqa: E402
from adoption_tracker.gates import load_config, recommend  # noqa: E402
from adoption_tracker.metrics import compute  # noqa: E402

AS_OF = date(2026, 9, 30)


def events(case: dict) -> list[Event]:
    """Usage as an event log: every user completes a task this week, `repeat_users` of them also
    the week before; the remaining tasks go to the first user."""
    w, uid = case["window"], case["id"]
    first = [f"u{i}" for i in range(w["users"])]
    log = [(AS_OF, u, "task_completed") for u in first]
    log += [(AS_OF - timedelta(days=7), u, "task_completed") for u in first[: w["repeat_users"]]]
    spare = w["tasks"] - len(log)
    if spare < 0:
        raise ValueError(f"{uid}: fewer tasks than the users and repeat users imply")
    log += [(AS_OF, "u0", "task_completed")] * spare
    log += [(AS_OF, first[i % len(first)], "feedback_positive") for i in range(w["positive"])]
    log += [(AS_OF, first[i % len(first)], "feedback_negative") for i in range(w["negative"])]
    log += [(AS_OF - timedelta(days=28), f"p{i}", "task_completed") for i in range(case["previous_window_users"])]
    return [Event(day, uid, user, action) for day, user, action in log]


def check(case: dict, cfg: dict) -> dict:
    u = case["use_case"]
    uc = UseCase(case["id"], case["title"], "Eval", "Owner", u["stage"], AS_OF - timedelta(weeks=u["weeks_live"]),
                 u["target_users"], u["minutes_saved"], u["monthly_cost"])
    rec = recommend(uc, compute(uc, events(case), AS_OF, cfg["review_window_weeks"], cfg["hourly_cost_eur"]), cfg)
    return {"id": case["id"], "title": case["title"], "basis": case["basis"], "expected": case["expect"],
            "got": rec.label, "passed": rec.label == case["expect"]}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cases", type=Path, default=HERE / "cases.jsonl")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args(argv)
    cfg = load_config(None)
    rows = [check(json.loads(x), cfg) for x in a.cases.read_text(encoding="utf-8").splitlines() if x.strip()]
    failed = [r for r in rows if not r["passed"]]
    print(f"ai-adoption-tracker {__version__}: {len(rows) - len(failed)}/{len(rows)} cases pass")
    for name, n in Counter(r["expected"] for r in rows).items():
        print(f"  {name:18} {sum(r['passed'] for r in rows if r['expected'] == name)}/{n}")
    for r in failed:
        print(f"FAIL {r['id']} {r['title']}: got {r['got']}, expected {r['expected']} ({r['basis']})")
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(json.dumps({"version": __version__, "cases": len(rows), "passed": len(rows) - len(failed),
                                     "failures": failed}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return 1 if failed or not rows else 0


if __name__ == "__main__":
    sys.exit(main())
