"""What the page about this tool lets a visitor change, and how the answer is worked out."""
from __future__ import annotations

from datetime import date
from pathlib import Path

from adoption_tracker.data import load
from adoption_tracker.gates import load_config
from adoption_tracker.review import build

REPO = "ai-adoption-tracker"
FILES = ["src", "examples/northwind"]
ABOUT = "Eight AI pilots at a fictional group: how many people use each one, and what that says about scaling, changing or stopping it."
CONTROLS_TITLE = "Set the committee's bar"
CASE = Path(__file__).resolve().parents[1] / "examples/northwind"
LOADED = load(CASE / "register.csv", CASE / "events.csv")
CONFIG = load_config(CASE / "config.json")
AS_OF = date(2026, 11, 30)
STATE = {"adoption": 40, "satisfaction": 70, "value": 2.0, "belief": 100}
CONTROLS = [
    {"name": "adoption", "type": "range", "label": "Share of people who must use it", "min": 10, "max": 95, "step": 5, "unit": "%",
     "hint": "Needed to scale a pilot. The stop line stays at 15%."},
    {"name": "satisfaction", "type": "range", "label": "Positive ratings needed", "min": 50, "max": 95, "step": 5, "unit": "%"},
    {"name": "value", "type": "range", "label": "Value for each euro it costs", "min": 1, "max": 6, "step": 0.5, "unit": "x"},
    {"name": "belief", "type": "range", "label": "How much of the assumed time saving do you believe?", "min": 25, "max": 125, "step": 25, "unit": "%",
     "hint": "Owners assume the minutes saved per task. Chapter 3 measures them."},
]
TONE = {"Scale": "good", "Healthy": "good", "Iterate": "warn", "Insufficient data": "warn", "At risk": "bad", "Stop": "bad"}


def _review(state: dict):
    cfg = {**CONFIG, "hourly_cost_eur": CONFIG["hourly_cost_eur"] * state["belief"] / 100, "pilot": {**CONFIG["pilot"]}}
    cfg["pilot"]["scale_when_all"] = {**CONFIG["pilot"]["scale_when_all"], "adoption": state["adoption"] / 100,
                                      "satisfaction": state["satisfaction"] / 100, "value_to_cost": float(state["value"])}
    return build(LOADED, AS_OF, cfg)


def view(state: dict) -> dict:
    rows = sorted(_review(state).rows, key=lambda r: -r.metrics.adoption)
    usual = {r.use_case.id: r.recommendation.label for r in _review(STATE).rows}
    moved = [r for r in rows if r.recommendation.label != usual[r.use_case.id]]
    top = rows[0]
    table = []
    for r in rows:
        m, label = r.metrics, r.recommendation.label
        before = "" if label == usual[r.use_case.id] else f"was: {usual[r.use_case.id].lower()}. "
        table.append({"picked": bool(before), "cells": [
            {"text": r.use_case.name, "sub": r.use_case.business_unit},
            "-" if m.satisfaction is None else f"{m.satisfaction:.0%}", "-" if m.value_to_cost is None else f"{m.value_to_cost:.1f}x",
            {"text": label, "tone": TONE.get(label, ""), "sub": before + "; ".join(r.recommendation.reasons)}]})
    scale = [r.use_case.name for r in rows if r.recommendation.label == "Scale"]
    changed = f" With your bar, {len(moved)} recommendation{'s' if len(moved) != 1 else ''} changed." if moved else ""
    return {"answer": f"{top.use_case.name} is the favourite: {top.metrics.adoption:.0%} of the people it is for use it, and the tracker says "
                      f"{top.recommendation.label.lower()}. Usage cannot tell you that it may be against the law. Chapter 4 can.{changed}",
            "blocks": [
                {"type": "bars", "title": "Share of intended users active in the last four weeks",
                 "rows": [{"label": r.use_case.name, "value": round(100 * r.metrics.adoption), "text": f"{r.metrics.adoption:.0%}",
                           "tone": TONE.get(r.recommendation.label, "")} for r in rows]},
                {"type": "table", "title": f"What the tracker recommends: scale {len(scale)} of {len(rows)}",
                 "columns": [{"text": "Use"}, {"text": "Satisfied", "num": True}, {"text": "Value/cost", "num": True}, {"text": "Recommendation"}],
                 "rows": table}]}
