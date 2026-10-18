"""Loading and validating the use-case register and the usage-event log.

Both inputs are plain CSV so a CoE can start from a spreadsheet export on day one.
Problems are collected as DataIssue records instead of raising: a portfolio review
should still run when three events out of ten thousand are malformed, and the
report should say so (US-01, US-02, US-03).
"""
from __future__ import annotations

import csv
import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

STAGES = ("idea", "pilot", "scale", "retired")
ACTIONS = ("task_completed", "feedback_positive", "feedback_negative")
REGISTER_FIELDS = (
    "id", "name", "business_unit", "owner_role", "stage", "launch_date",
    "target_users", "minutes_saved_per_task", "monthly_cost_eur",
)
EVENT_FIELDS = ("date", "use_case_id", "user_id", "action")
_EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.[A-Za-z]{2,}")


@dataclass(frozen=True)
class UseCase:
    id: str
    name: str
    business_unit: str
    owner_role: str
    stage: str
    launch_date: date
    target_users: int
    minutes_saved_per_task: float
    monthly_cost_eur: float


@dataclass(frozen=True)
class Event:
    day: date
    use_case_id: str
    user_id: str
    action: str


@dataclass(frozen=True)
class DataIssue:
    source: str  # "register" or "events"
    row: int     # 1-based data row (header excluded)
    rule: str
    detail: str


@dataclass
class Loaded:
    use_cases: dict[str, UseCase] = field(default_factory=dict)
    events: list[Event] = field(default_factory=list)
    issues: list[DataIssue] = field(default_factory=list)

    def issue_counts(self) -> dict[str, int]:
        counts: dict[str, int] = {}
        for i in self.issues:
            counts[i.rule] = counts.get(i.rule, 0) + 1
        return counts


def _parse_date(text: str) -> date:
    return date.fromisoformat(text.strip())


def load_register(path: str | Path, loaded: Loaded | None = None) -> Loaded:
    loaded = loaded or Loaded()
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing_cols = [c for c in REGISTER_FIELDS if c not in (reader.fieldnames or [])]
        if missing_cols:
            raise ValueError(f"register is missing columns: {', '.join(missing_cols)}")
        for n, row in enumerate(reader, 1):
            empty = [c for c in REGISTER_FIELDS if not (row.get(c) or "").strip()]
            if empty:
                loaded.issues.append(DataIssue("register", n, "missing-field", ", ".join(empty)))
                continue
            stage = row["stage"].strip().lower()
            if stage not in STAGES:
                loaded.issues.append(DataIssue("register", n, "unknown-stage", row["stage"]))
                continue
            uc_id = row["id"].strip()
            if uc_id in loaded.use_cases:
                loaded.issues.append(DataIssue("register", n, "duplicate-id", uc_id))
                continue
            try:
                uc = UseCase(
                    id=uc_id,
                    name=row["name"].strip(),
                    business_unit=row["business_unit"].strip(),
                    owner_role=row["owner_role"].strip(),
                    stage=stage,
                    launch_date=_parse_date(row["launch_date"]),
                    target_users=int(row["target_users"]),
                    minutes_saved_per_task=float(row["minutes_saved_per_task"]),
                    monthly_cost_eur=float(row["monthly_cost_eur"]),
                )
            except ValueError as exc:
                loaded.issues.append(DataIssue("register", n, "bad-value", str(exc)))
                continue
            if uc.target_users <= 0:
                loaded.issues.append(DataIssue("register", n, "bad-value", "target_users must be > 0"))
                continue
            loaded.use_cases[uc.id] = uc
    return loaded


def load_events(path: str | Path, loaded: Loaded) -> Loaded:
    """Load events. Requires the register to be loaded first (unknown ids are rejected)."""
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing_cols = [c for c in EVENT_FIELDS if c not in (reader.fieldnames or [])]
        if missing_cols:
            raise ValueError(f"events file is missing columns: {', '.join(missing_cols)}")
        for n, row in enumerate(reader, 1):
            user = (row.get("user_id") or "").strip()
            if _EMAIL.search(user):
                # Never keep, print or echo the identifier itself.
                loaded.issues.append(DataIssue("events", n, "raw-email-rejected", "user_id looks like an email address"))
                continue
            uc_id = (row.get("use_case_id") or "").strip()
            if uc_id not in loaded.use_cases:
                shown = "(redacted)" if _EMAIL.search(uc_id) else (uc_id or "(blank)")
                loaded.issues.append(DataIssue("events", n, "unknown-use-case", shown))
                continue
            action = (row.get("action") or "").strip()
            if action not in ACTIONS:
                loaded.issues.append(DataIssue("events", n, "unknown-action", action or "(blank)"))
                continue
            if not user:
                loaded.issues.append(DataIssue("events", n, "missing-field", "user_id"))
                continue
            try:
                day = _parse_date(row.get("date") or "")
            except ValueError:
                loaded.issues.append(DataIssue("events", n, "bad-value", "date"))
                continue
            loaded.events.append(Event(day, uc_id, user, action))
    return loaded


def load(register: str | Path, events: str | Path) -> Loaded:
    return load_events(events, load_register(register))
