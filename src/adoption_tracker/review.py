"""Assemble a portfolio review: metrics + recommendation + latest committee decision (US-08, US-09)."""
from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

from .data import Loaded, UseCase
from .gates import Recommendation, recommend
from .metrics import Metrics, compute

ORDER = {"Scale": 0, "At risk": 1, "Stop": 2, "Iterate": 3, "Insufficient data": 4, "Healthy": 5, "Not live": 6}


DECISION_FOR = {"Healthy": "Keep", "At risk": "Keep"}  # vocabulary: Scale, Iterate, Stop, Keep


@dataclass(frozen=True)
class Decision:
    use_case_id: str
    day: date
    decision: str
    decided_by_role: str
    note: str
    recommendation_seen: str = ""  # the recommendation in the pack the committee decided on
    changed_by_pack: str = ""      # "yes" if the committee says the pack changed this decision


@dataclass(frozen=True)
class Row:
    use_case: UseCase
    metrics: Metrics
    recommendation: Recommendation
    decision: Decision | None
    decision_current: bool = False  # taken inside this review window

    @property
    def override(self) -> bool:
        """The decision departs from the recommendation the committee had in front of it.

        Compared with `recommendation_seen` when the decision records it (works across quarterly
        cycles); otherwise with today's recommendation, for decisions inside this review window.
        Overrides are allowed (the committee decides); the report asks for the rationale.
        """
        if self.decision is None:
            return False
        seen = self.decision.recommendation_seen
        if not seen:
            if not self.decision_current:
                return False
            seen = self.recommendation.label
        if seen in ("Insufficient data", "Not live"):
            return False
        return self.decision.decision != DECISION_FOR.get(seen, seen)

    @property
    def rationale_missing(self) -> bool:
        return self.override and self.decision is not None and not self.decision.note


@dataclass(frozen=True)
class Review:
    as_of: date
    window_weeks: int
    hourly_cost_eur: float
    rows: tuple[Row, ...]
    issue_counts: dict[str, int]

    def totals(self) -> dict[str, float]:
        current = [r.decision for r in self.rows if r.decision and r.decision_current]
        live = [r for r in self.rows if r.use_case.stage in ("pilot", "scale")]
        return {
            "use_cases": len(self.rows),
            "live": len(live),
            "value_eur_month": round(sum(r.metrics.value_eur_month for r in live), 0),
            "cost_eur_month": round(sum(r.use_case.monthly_cost_eur for r in live), 0),
            "decisions_this_review": len(current),
            "decisions_changed_by_pack": sum(1 for d in current if d.changed_by_pack.lower() == "yes"),
            "overrides": sum(1 for r in self.rows if r.override),
            "overrides_without_rationale": sum(1 for r in self.rows if r.rationale_missing),
        }


def load_decisions(path: str | Path | None) -> dict[str, Decision]:
    if not path:
        return {}
    latest: dict[str, Decision] = {}
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            d = Decision(row["use_case_id"].strip(), date.fromisoformat(row["date"].strip()),
                         row["decision"].strip(), (row.get("decided_by_role") or "").strip(),
                         (row.get("note") or "").strip(), (row.get("recommendation_seen") or "").strip(),
                         (row.get("changed_by_pack") or "").strip())
            if d.use_case_id not in latest or d.day >= latest[d.use_case_id].day:
                latest[d.use_case_id] = d
    return latest


def build(loaded: Loaded, as_of: date, cfg: dict, decisions: dict[str, Decision] | None = None) -> Review:
    decisions = decisions or {}
    rows = []
    for uc in loaded.use_cases.values():
        if uc.stage == "retired":
            continue
        m = compute(uc, loaded.events, as_of, cfg["review_window_weeks"], cfg["hourly_cost_eur"])
        d = decisions.get(uc.id)
        d = d if d and d.day <= as_of else None
        current = bool(d and d.day > as_of - timedelta(days=7 * cfg["review_window_weeks"]))
        rows.append(Row(uc, m, recommend(uc, m, cfg), d, current))
    rows.sort(key=lambda r: (ORDER.get(r.recommendation.label, 9), r.use_case.id))
    return Review(as_of, cfg["review_window_weeks"], cfg["hourly_cost_eur"], tuple(rows), loaded.issue_counts())
