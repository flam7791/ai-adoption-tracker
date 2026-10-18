"""Generate the synthetic sample portfolio in data/sample/ (deterministic, seed fixed).

Northwind Group is a fictional company. Every row is invented. Each use case is given a usage
profile so the sample exercises every recommendation the tracker can make, plus three
deliberately bad event rows so the data-quality path is visible in the report.

    python tools/make_sample.py
"""
from __future__ import annotations

import csv
import hashlib
import random
from datetime import date, timedelta
from pathlib import Path

AS_OF = date(2026, 9, 30)
OUT = Path(__file__).resolve().parent.parent / "data" / "sample"

# id, name, unit, owner role, stage, launch, target users, minutes saved/task, cost/month,
# profile: (pool of users who try it, weekly active prob, tasks per active week, feedback prob, positive rate,
#           late-decline factor applied to the last 4 weeks)
USE_CASES = [
    ("UC01", "Customer email drafting", "Customer Service", "Head of Customer Care", "pilot", date(2026, 6, 1),
     120, 6, 1800, (80, 0.85, 9, 0.30, 0.88, 1.0)),
    ("UC02", "Claims file summariser", "Operations", "Claims Operations Lead", "pilot", date(2026, 5, 18),
     80, 12, 2500, (34, 0.75, 4, 0.30, 0.78, 1.0)),
    ("UC03", "HR policy assistant", "Human Resources", "HR Services Manager", "pilot", date(2026, 4, 20),
     200, 3, 3000, (40, 0.45, 2, 0.35, 0.42, 1.0)),
    ("UC04", "Meeting minutes assistant", "Group Functions", "Chief of Staff", "scale", date(2026, 1, 12),
     400, 8, 4200, (300, 0.70, 3, 0.10, 0.82, 1.0)),
    ("UC05", "Sales proposal generator", "Sales", "Sales Excellence Lead", "scale", date(2026, 2, 2),
     150, 20, 3500, (120, 0.75, 2, 0.15, 0.70, 0.25)),
    ("UC06", "Contract obligations register", "Legal", "Legal Operations Manager", "pilot", date(2026, 9, 9),
     25, 15, 600, (12, 0.80, 3, 0.20, 0.80, 1.0)),
    ("UC07", "Supplier risk screening", "Procurement", "Procurement Director", "idea", date(2026, 11, 2),
     40, 25, 0, (0, 0, 0, 0, 0, 1.0)),
    ("UC08", "Code review helper", "IT", "Engineering Manager", "pilot", date(2026, 7, 6),
     60, 15, 900, (42, 0.80, 5, 0.40, 0.60, 1.0)),
    ("UC09", "Internal translation bot", "Group Functions", "Chief of Staff", "retired", date(2025, 10, 1),
     300, 5, 0, (0, 0, 0, 0, 0, 1.0)),
]

# use_case_id, date, decision, decided_by_role, note, recommendation_seen, changed_by_pack
DECISIONS = [
    ("UC02", "2026-07-15", "Iterate", "AI Review Committee", "Add claim-type templates before re-review", "Iterate", "no"),
    ("UC05", "2026-06-30", "Keep", "AI Review Committee", "Scaled to all regions in June", "Healthy", "no"),
    ("UC01", "2026-09-24", "Scale", "AI Review Committee", "Roll out to second-line support in Q4", "Scale", "yes"),
    ("UC03", "2026-09-24", "Iterate", "AI Review Committee", "Sponsor asked for one more cycle after content refresh",
     "Stop", "no"),
    ("UC08", "2026-09-24", "Scale", "AI Review Committee", "", "Iterate", "no"),
]


def uid(uc: str, n: int) -> str:
    return "u_" + hashlib.sha256(f"{uc}-{n}".encode()).hexdigest()[:10]


def main() -> None:
    rnd = random.Random(20261018)
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "register.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "name", "business_unit", "owner_role", "stage", "launch_date",
                    "target_users", "minutes_saved_per_task", "monthly_cost_eur"])
        for uc in USE_CASES:
            w.writerow([uc[0], uc[1], uc[2], uc[3], uc[4], uc[5].isoformat(), uc[6], uc[7], uc[8]])

    events = []
    for (uc_id, *_rest) in USE_CASES:
        launch, profile = _rest[4], _rest[8]
        pool, p_week, tasks_wk, p_fb, pos_rate, late = profile
        if pool == 0 or launch > AS_OF:
            continue
        week_start = launch
        while week_start <= AS_OF:
            late_window = (AS_OF - week_start).days < 28
            p = p_week * (late if late_window else 1.0)
            # adoption ramps up over the first three weeks
            ramp = min(1.0, ((week_start - launch).days // 7 + 1) / 3)
            for n in range(pool):
                if rnd.random() > p * ramp:
                    continue
                user = uid(uc_id, n)
                for _ in range(max(1, int(rnd.gauss(tasks_wk, tasks_wk / 3)))):
                    day = week_start + timedelta(days=rnd.randrange(5))
                    if day > AS_OF:
                        continue
                    events.append((day.isoformat(), uc_id, user, "task_completed"))
                if rnd.random() < p_fb:
                    day = min(AS_OF, week_start + timedelta(days=rnd.randrange(5)))
                    action = "feedback_positive" if rnd.random() < pos_rate else "feedback_negative"
                    events.append((day.isoformat(), uc_id, user, action))
            week_start += timedelta(days=7)

    # three deliberately bad rows (data-quality path)
    events.append(("2026-09-21", "UC01", "first.last@example.org", "task_completed"))
    events.append(("2026-09-22", "UC99", uid("UC99", 1), "task_completed"))
    events.append(("2026-09-23", "UC02", uid("UC02", 3), "opened"))
    events.sort()

    with open(OUT / "events.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date", "use_case_id", "user_id", "action"])
        w.writerows(events)

    with open(OUT / "decisions.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["use_case_id", "date", "decision", "decided_by_role", "note", "recommendation_seen", "changed_by_pack"])
        w.writerows(DECISIONS)
    print(f"wrote {len(events)} events for {len(USE_CASES)} use cases to {OUT}")


if __name__ == "__main__":
    main()
