"""Per-use-case metrics for one review window (US-04, US-05).

Definitions are deliberately simple and written down, because the review committee
argues about definitions before it argues about decisions:

- active users      distinct users with any event in the window
- adoption          active users / target users in the register
- repeat use        share of active users who were active in 2+ distinct weeks of the window
- satisfaction      positive feedback / all feedback in the window (None if no feedback)
- value (EUR/month) tasks per month x assumed minutes saved per task / 60 x hourly cost
- value to cost     value per month / running cost per month

Value is an *estimate* built on the register's assumed minutes saved; the report labels it so.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from .data import Event, UseCase

DAYS_PER_MONTH = 30.44


@dataclass(frozen=True)
class Metrics:
    use_case_id: str
    weeks_live: int
    active_users: int
    prev_active_users: int
    adoption: float
    repeat_use: float | None
    tasks: int
    feedback_positive: int
    feedback_negative: int
    satisfaction: float | None
    value_eur_month: float
    value_to_cost: float | None
    weekly_active: tuple[int, ...]  # oldest first, last 12 weeks

    @property
    def feedback_count(self) -> int:
        return self.feedback_positive + self.feedback_negative


def _in(day: date, start: date, end: date) -> bool:
    """Half-open window (start, end]."""
    return start < day <= end


def compute(uc: UseCase, events: list[Event], as_of: date, window_weeks: int, hourly_cost_eur: float) -> Metrics:
    mine = [e for e in events if e.use_case_id == uc.id and e.day <= as_of]
    days = 7 * window_weeks
    start = as_of - timedelta(days=days)
    prev_start = start - timedelta(days=days)

    window = [e for e in mine if _in(e.day, start, as_of)]
    prev = [e for e in mine if _in(e.day, prev_start, start)]

    users = {e.user_id for e in window}
    weeks_by_user: dict[str, set[int]] = {}
    for e in window:
        weeks_by_user.setdefault(e.user_id, set()).add((as_of - e.day).days // 7)
    repeat = (sum(1 for w in weeks_by_user.values() if len(w) >= 2) / len(users)) if users else None

    tasks = sum(1 for e in window if e.action == "task_completed")
    pos = sum(1 for e in window if e.action == "feedback_positive")
    neg = sum(1 for e in window if e.action == "feedback_negative")
    sat = pos / (pos + neg) if (pos + neg) else None

    tasks_per_month = tasks * DAYS_PER_MONTH / days
    value = tasks_per_month * uc.minutes_saved_per_task / 60 * hourly_cost_eur
    v2c = value / uc.monthly_cost_eur if uc.monthly_cost_eur > 0 else None

    weekly = []
    for k in range(11, -1, -1):
        w_end = as_of - timedelta(days=7 * k)
        w_start = w_end - timedelta(days=7)
        weekly.append(len({e.user_id for e in mine if _in(e.day, w_start, w_end)}))

    return Metrics(
        use_case_id=uc.id,
        weeks_live=max(0, (as_of - uc.launch_date).days // 7),
        active_users=len(users),
        prev_active_users=len({e.user_id for e in prev}),
        adoption=len(users) / uc.target_users,
        repeat_use=repeat,
        tasks=tasks,
        feedback_positive=pos,
        feedback_negative=neg,
        satisfaction=sat,
        value_eur_month=round(value, 2),
        value_to_cost=v2c,  # not rounded: 1.996 is not 2.0 at a gate
        weekly_active=tuple(weekly),
    )
