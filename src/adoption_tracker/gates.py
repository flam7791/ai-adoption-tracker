"""Stage-gate recommendations (US-06, US-07).

The tracker recommends; the review committee decides. Every recommendation carries the
checks behind it, with the measured value and the threshold, so a recommendation can be
challenged line by line. Thresholds live in a JSON config the committee owns, not in code.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from .data import UseCase
from .metrics import Metrics

DEFAULT_CONFIG: dict = {
    "review_window_weeks": 4,
    "hourly_cost_eur": 60,
    "pilot": {
        "min_weeks_live": 4,
        "min_feedback": 5,
        "scale_when_all": {"adoption": 0.40, "repeat_use": 0.50, "satisfaction": 0.70, "value_to_cost": 2.0},
        "stop_after_weeks": 8,
        "stop_when_any": {"adoption": 0.15, "satisfaction": 0.50, "value_to_cost": 1.0},
    },
    "scale": {"decline_alert": 0.20, "satisfaction_floor": 0.60},
}

SCALE, ITERATE, STOP, INSUFFICIENT = "Scale", "Iterate", "Stop", "Insufficient data"
HEALTHY, AT_RISK, NOT_LIVE = "Healthy", "At risk", "Not live"


@dataclass(frozen=True)
class Check:
    name: str
    value: float | None
    threshold: float
    passed: bool
    direction: str  # ">=" or "<"

    def text(self) -> str:
        v = "n/a" if self.value is None else shown(self.name, self.value, self.threshold)
        return f"{LABELS.get(self.name, self.name)} {v} (needs {self.direction} {_fmt(self.name, self.threshold)})"


@dataclass(frozen=True)
class Recommendation:
    use_case_id: str
    label: str
    reasons: tuple[str, ...]
    checks: tuple[Check, ...]


LABELS = {"adoption": "adoption", "repeat_use": "repeat use", "satisfaction": "satisfaction",
          "value_to_cost": "value/cost", "decline": "decline"}


def _fmt(name: str, x: float) -> str:
    if name in ("adoption", "repeat_use", "satisfaction", "decline"):
        return f"{x:.0%}"
    if name == "value_to_cost":
        return f"{x:.1f}x"
    return f"{x:g}"


def _exact(x: float) -> float:
    """Drop floating-point noise only: 1 - 8/10 is 0.19999999999999996, and a 20% drop is a 20% drop."""
    return round(x, 9)


def shown(name: str, value: float, threshold: float) -> str:
    """The value as the pack prints it, with more digits when rounding would hide a near miss
    ("1.996x (needs >= 2.0x)", never "2.0x (needs >= 2.0x)")."""
    text = _fmt(name, value)
    if text == _fmt(name, threshold) and _exact(value) != _exact(threshold):
        return f"{value:.3f}x" if name == "value_to_cost" else f"{value:.2%}"
    return text


def load_config(path: str | Path | None) -> dict:
    if not path:
        return json.loads(json.dumps(DEFAULT_CONFIG))
    with open(path, encoding="utf-8") as f:
        cfg = json.load(f)
    merged = json.loads(json.dumps(DEFAULT_CONFIG))
    for k, v in cfg.items():
        if isinstance(v, dict) and isinstance(merged.get(k), dict):
            merged[k].update(v)
        else:
            merged[k] = v
    return merged


def recommend(uc: UseCase, m: Metrics, cfg: dict) -> Recommendation:
    if uc.stage == "idea":
        return Recommendation(uc.id, NOT_LIVE, ("not launched; no usage expected",), ())
    if uc.stage == "scale":
        return _scaled(uc, m, cfg["scale"])
    return _pilot(uc, m, cfg["pilot"])


def _pilot(uc: UseCase, m: Metrics, p: dict) -> Recommendation:
    gaps = []
    if m.weeks_live < p["min_weeks_live"]:
        gaps.append(f"live {m.weeks_live} weeks (needs {p['min_weeks_live']})")
    if m.feedback_count < p["min_feedback"]:
        gaps.append(f"{m.feedback_count} feedback responses (needs {p['min_feedback']})")
    if gaps:
        return Recommendation(uc.id, INSUFFICIENT, tuple(gaps), ())

    values = {"adoption": m.adoption, "repeat_use": m.repeat_use,
              "satisfaction": m.satisfaction, "value_to_cost": m.value_to_cost}
    scale_checks = tuple(
        Check(k, values[k], t, values[k] is not None and _exact(values[k]) >= t, ">=")
        for k, t in p["scale_when_all"].items()
    )
    if all(c.passed for c in scale_checks):
        return Recommendation(uc.id, SCALE, ("all scale criteria met",), scale_checks)

    failed = [c for c in scale_checks if not c.passed]
    if m.weeks_live >= p["stop_after_weeks"]:
        stop_hits = [
            (k, values[k], t) for k, t in p["stop_when_any"].items()
            if values[k] is not None and _exact(values[k]) < t
        ]
        if stop_hits:
            reasons = tuple(f"{LABELS[k]} {shown(k, v, t)} is below the stop floor of {_fmt(k, t)}" for k, v, t in stop_hits)
            return Recommendation(uc.id, STOP, reasons + (f"live {m.weeks_live} weeks",), scale_checks)
    return Recommendation(uc.id, ITERATE, tuple(f"not yet: {c.text()}" for c in failed), scale_checks)


def _scaled(uc: UseCase, m: Metrics, s: dict) -> Recommendation:
    reasons = []
    decline = _exact(1 - m.active_users / m.prev_active_users) if m.prev_active_users else 0.0
    checks = (
        Check("decline", decline, s["decline_alert"], decline < s["decline_alert"], "<"),
        Check("satisfaction", m.satisfaction, s["satisfaction_floor"],
              m.satisfaction is None or m.satisfaction >= s["satisfaction_floor"], ">="),
    )
    if decline >= s["decline_alert"]:
        reasons.append(f"active users down {decline:.0%} on the previous window "
                       f"({m.prev_active_users} -> {m.active_users})")
    elif m.active_users == 0:
        reasons.append("no active users in this window or the previous one")
    if m.satisfaction is not None and m.satisfaction < s["satisfaction_floor"]:
        reasons.append(f"satisfaction {m.satisfaction:.0%} below floor {s['satisfaction_floor']:.0%}")
    if reasons:
        return Recommendation(uc.id, AT_RISK, tuple(reasons), checks)
    return Recommendation(uc.id, HEALTHY, ("usage and satisfaction within bounds",), checks)
