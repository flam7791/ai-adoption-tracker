"""Acceptance tests. Each test name starts with the backlog story it proves (docs/team/backlog.csv).

tools/trace.py fails CI if a story marked Done has no test here: the Definition of Done is
enforced, not just written down.
"""
from __future__ import annotations

import csv
import json
from datetime import date, timedelta
from pathlib import Path

import pytest

from adoption_tracker.cli import main
from adoption_tracker.data import load
from adoption_tracker.gates import AT_RISK, HEALTHY, INSUFFICIENT, ITERATE, SCALE, STOP, load_config
from adoption_tracker.review import build, load_decisions

AS_OF = date(2026, 9, 30)
SAMPLE = Path(__file__).resolve().parent.parent / "data" / "sample"
HEADER = ["id", "name", "business_unit", "owner_role", "stage", "launch_date",
          "target_users", "minutes_saved_per_task", "monthly_cost_eur"]


def write_csv(path: Path, header: list[str], rows: list[list]) -> Path:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    return path


def uc_row(uc_id="UC1", stage="pilot", launch="2026-06-01", target=10, minutes=30, cost=100):
    return [uc_id, "Test case", "Unit", "Owner", stage, launch, target, minutes, cost]


def usage(uc_id: str, users: int, weeks: int, per_week_tasks: int = 2, pos: int = 1, neg: int = 0,
          end: date = AS_OF) -> list[list]:
    """Each of `users` active in each of the last `weeks` weeks, with feedback once per user."""
    rows = []
    for u in range(users):
        for w in range(weeks):
            day = end - timedelta(days=7 * w + 1)
            rows += [[day.isoformat(), uc_id, f"u{u}", "task_completed"]] * per_week_tasks
        rows += [[(end - timedelta(days=2)).isoformat(), uc_id, f"u{u}", "feedback_positive"]] * pos
        rows += [[(end - timedelta(days=2)).isoformat(), uc_id, f"u{u}", "feedback_negative"]] * neg
    return rows


def review(tmp_path, register_rows, event_rows, decisions=None):
    reg = write_csv(tmp_path / "register.csv", HEADER, register_rows)
    ev = write_csv(tmp_path / "events.csv", ["date", "use_case_id", "user_id", "action"], event_rows)
    dec = None
    if decisions:
        dec = write_csv(tmp_path / "decisions.csv",
                        ["use_case_id", "date", "decision", "decided_by_role", "note"], decisions)
    loaded = load(reg, ev)
    return build(loaded, AS_OF, load_config(None), load_decisions(dec)), loaded


# --- US-01 register -----------------------------------------------------------------------------

def test_US01_register_rows_with_missing_or_invalid_fields_are_flagged_not_loaded(tmp_path):
    rows = [uc_row("UC1"), uc_row("UC2", stage="pilotish"), ["UC3", "", "U", "O", "pilot", "2026-06-01", 5, 5, 5],
            uc_row("UC1"), uc_row("UC4", target=0)]
    _, loaded = review(tmp_path, rows, [])
    assert list(loaded.use_cases) == ["UC1"]
    assert loaded.issue_counts() == {"unknown-stage": 1, "missing-field": 1, "duplicate-id": 1, "bad-value": 1}
    assert [(i.row, i.rule) for i in loaded.issues] == [(2, "unknown-stage"), (3, "missing-field"),
                                                        (4, "duplicate-id"), (5, "bad-value")]


def test_US01_register_missing_a_column_is_refused(tmp_path):
    reg = write_csv(tmp_path / "r.csv", HEADER[:-1], [uc_row()[:-1]])
    ev = write_csv(tmp_path / "e.csv", ["date", "use_case_id", "user_id", "action"], [])
    with pytest.raises(ValueError, match="monthly_cost_eur"):
        load(reg, ev)


def test_US01_cli_reports_a_missing_column_as_an_error_not_a_traceback(tmp_path, capsys):
    reg = write_csv(tmp_path / "r.csv", HEADER[:-1], [uc_row()[:-1]])
    ev = write_csv(tmp_path / "e.csv", ["date", "use_case_id", "user_id", "action"], [])
    assert main(["validate", "--register", str(reg), "--events", str(ev)]) == 2
    assert "error: register is missing columns: monthly_cost_eur" in capsys.readouterr().err


# --- US-02 events -------------------------------------------------------------------------------

def test_US02_events_for_unknown_use_cases_or_actions_are_rejected_and_counted(tmp_path):
    ev = usage("UC1", 2, 1) + [["2026-09-20", "UC9", "u1", "task_completed"], ["2026-09-20", "UC1", "u1", "opened"]]
    rv, loaded = review(tmp_path, [uc_row()], ev)
    assert loaded.issue_counts() == {"unknown-use-case": 1, "unknown-action": 1}
    assert rv.rows[0].metrics.tasks == 4  # the two bad rows contribute nothing


# --- US-03 privacy ------------------------------------------------------------------------------

def test_US03_raw_email_identifiers_are_rejected_and_never_echoed(tmp_path, capsys):
    ev = [["2026-09-20", "UC1", "someone@example.org", "task_completed"]]
    reg = write_csv(tmp_path / "r.csv", HEADER, [uc_row()])
    evf = write_csv(tmp_path / "e.csv", ["date", "use_case_id", "user_id", "action"], ev)
    loaded = load(reg, evf)
    assert loaded.events == []
    assert loaded.issue_counts() == {"raw-email-rejected": 1}
    main(["validate", "--register", str(reg), "--events", str(evf)])
    assert "someone@example.org" not in capsys.readouterr().out


# --- US-04 metrics ------------------------------------------------------------------------------

def test_US04_adoption_repeat_use_and_satisfaction_follow_the_written_definitions(tmp_path):
    ev = usage("UC1", users=4, weeks=4, pos=3, neg=1)       # 4 users, every week
    ev += usage("UC1", users=1, weeks=1)[:2]                 # placeholder user u0 again: no new user
    ev += [["2026-09-28", "UC1", "solo", "task_completed"]]  # one user, one week only
    rv, _ = review(tmp_path, [uc_row(target=10)], ev)
    m = rv.rows[0].metrics
    assert m.active_users == 5
    assert m.adoption == pytest.approx(0.5)
    assert m.repeat_use == pytest.approx(4 / 5)
    assert m.satisfaction == pytest.approx(12 / 16)


def test_US04_events_outside_the_window_do_not_count(tmp_path):
    old = usage("UC1", users=3, weeks=1, end=AS_OF - timedelta(days=60))
    rv, _ = review(tmp_path, [uc_row()], old)
    assert rv.rows[0].metrics.active_users == 0


# --- US-05 value --------------------------------------------------------------------------------

def test_US05_value_is_tasks_per_month_times_assumed_minutes_and_hourly_cost(tmp_path):
    # 28 tasks in a 28-day window -> 30.44 tasks/month; 30 min each at EUR 60/h -> EUR 913.20
    ev = [[(AS_OF - timedelta(days=d)).isoformat(), "UC1", "u1", "task_completed"] for d in range(28)]
    rv, _ = review(tmp_path, [uc_row(minutes=30, cost=100)], ev)
    m = rv.rows[0].metrics
    assert m.value_eur_month == pytest.approx(913.2)
    assert m.value_to_cost == pytest.approx(9.132)


def test_US05_the_pack_labels_value_as_an_estimate(tmp_path):
    out = tmp_path / "out"
    main(["review", "--register", str(SAMPLE / "register.csv"), "--events", str(SAMPLE / "events.csv"),
          "--as-of", "2026-09-30", "--out", str(out)])
    assert "value assumes the register's minutes saved" in (out / "review-2026-09-30.md").read_text()
    assert "Value is an estimate" in (out / "review-2026-09-30.html").read_text()


# --- US-06 recommendations ----------------------------------------------------------------------

def test_US06_every_recommendation_shows_each_measured_value_and_threshold(tmp_path):
    out = tmp_path / "out"
    main(["review", "--register", str(SAMPLE / "register.csv"), "--events", str(SAMPLE / "events.csv"),
          "--as-of", "2026-09-30", "--out", str(out)])
    md = (out / "review-2026-09-30.md").read_text()
    page = (out / "review-2026-09-30.html").read_text()
    for line in ("adoption 67% (needs >= 40%): met", "value/cost 7.9x (needs >= 2.0x): met",
                 "satisfaction 37% (needs >= 70%): not met", "decline 23% (needs < 20%): not met"):
        assert line in md
    for ok, cell in ((True, "adoption 67% / &gt;= 40%"), (True, "value/cost 7.9x / &gt;= 2.0x"),
                     (False, "satisfaction 37% / &gt;= 70%"), (False, "decline 23% / &lt; 20%")):
        assert f"aria-label='{'met' if ok else 'not met'}'>{'&#10003;' if ok else '&#10007;'}</span> {cell}" in page


def test_US06_a_pilot_below_a_stop_floor_before_eight_weeks_is_iterate_not_stop(tmp_path):
    rv, _ = review(tmp_path, [uc_row(target=100, launch="2026-08-12")], usage("UC1", users=8, weeks=4, pos=0, neg=1))
    assert rv.rows[0].recommendation.label == ITERATE

def test_US06_pilot_meeting_every_scale_criterion_is_recommended_for_scale(tmp_path):
    rv, _ = review(tmp_path, [uc_row(target=10)], usage("UC1", users=6, weeks=4, pos=1))
    r = rv.rows[0].recommendation
    assert r.label == SCALE
    assert all(c.passed for c in r.checks)


def test_US06_pilot_below_a_stop_floor_after_eight_weeks_is_recommended_to_stop(tmp_path):
    rv, _ = review(tmp_path, [uc_row(target=100, launch="2026-05-01")], usage("UC1", users=8, weeks=4, pos=0, neg=1))
    r = rv.rows[0].recommendation
    assert r.label == STOP
    assert any("adoption 8% is below the stop floor of 15%" in x for x in r.reasons)


def test_US06_pilot_between_floors_is_iterate_and_names_the_missed_criteria(tmp_path):
    rv, _ = review(tmp_path, [uc_row(target=20)], usage("UC1", users=6, weeks=4, pos=1))
    r = rv.rows[0].recommendation
    assert r.label == ITERATE
    assert r.reasons == ("not yet: adoption 30% (needs >= 40%)",)


def test_US06_young_or_unrated_pilots_get_insufficient_data_not_a_guess(tmp_path):
    rv, _ = review(tmp_path, [uc_row(launch="2026-09-16")], usage("UC1", users=9, weeks=2, pos=0))
    r = rv.rows[0].recommendation
    assert r.label == INSUFFICIENT
    assert r.reasons == ("live 2 weeks (needs 4)", "0 feedback responses (needs 5)")


def test_US06_thresholds_come_from_the_committee_config(tmp_path):
    cfg_path = tmp_path / "gates.json"
    cfg_path.write_text(json.dumps({"pilot": {"scale_when_all": {"adoption": 0.25, "repeat_use": 0.5,
                                                                   "satisfaction": 0.7, "value_to_cost": 2}}}))
    reg = write_csv(tmp_path / "r.csv", HEADER, [uc_row(target=20)])
    ev = write_csv(tmp_path / "e.csv", ["date", "use_case_id", "user_id", "action"], usage("UC1", 6, 4))
    rv = build(load(reg, ev), AS_OF, load_config(cfg_path))
    assert rv.rows[0].recommendation.label == SCALE


# --- US-07 scaled use cases ---------------------------------------------------------------------

def test_US06_a_near_miss_is_neither_passed_nor_printed_as_a_pass():
    from adoption_tracker.gates import Check, shown
    assert shown("value_to_cost", 1.996, 2.0) == "1.996x" and shown("value_to_cost", 2.17, 2.0) == "2.2x"
    assert shown("adoption", 0.3997, 0.40) == "39.97%" and shown("adoption", 0.40, 0.40) == "40%"
    assert "1.996x (needs >= 2.0x)" in Check("value_to_cost", 1.996, 2.0, False, ">=").text()


def test_US07_scaled_use_case_losing_users_is_flagged_at_risk(tmp_path):
    before = usage("UC1", users=10, weeks=4, end=AS_OF - timedelta(days=28))
    now = usage("UC1", users=6, weeks=4)
    rv, _ = review(tmp_path, [uc_row(stage="scale", launch="2026-01-01")], before + now)
    r = rv.rows[0].recommendation
    assert r.label == AT_RISK
    assert "active users down 40%" in r.reasons[0]


def test_US07_scaled_use_case_with_satisfaction_below_the_floor_is_at_risk(tmp_path):
    ev = usage("UC1", 8, 4, end=AS_OF - timedelta(days=28)) + usage("UC1", 8, 4, pos=1, neg=1)
    rv, _ = review(tmp_path, [uc_row(stage="scale", launch="2026-01-01")], ev)
    r = rv.rows[0].recommendation
    assert r.label == AT_RISK
    assert r.reasons == ("satisfaction 50% below floor 60%",)


@pytest.mark.parametrize("before,now", [(10, 8), (5, 4), (35, 28)])
def test_US07_a_drop_of_exactly_the_alert_level_is_at_risk(tmp_path, before, now):
    ev = usage("UC1", before, 4, end=AS_OF - timedelta(days=28)) + usage("UC1", now, 4)
    rv, _ = review(tmp_path, [uc_row(stage="scale", launch="2026-01-01", target=60)], ev)
    assert rv.rows[0].recommendation.label == AT_RISK


def test_US07_a_scaled_use_case_nobody_uses_is_at_risk(tmp_path):
    rv, _ = review(tmp_path, [uc_row(stage="scale", launch="2026-01-01")], [])
    r = rv.rows[0].recommendation
    assert r.label == AT_RISK and "no active users" in r.reasons[0]


def test_US07_stable_scaled_use_case_is_healthy(tmp_path):
    ev = usage("UC1", 8, 4, end=AS_OF - timedelta(days=28)) + usage("UC1", 8, 4)
    rv, _ = review(tmp_path, [uc_row(stage="scale", launch="2026-01-01")], ev)
    assert rv.rows[0].recommendation.label == HEALTHY


# --- US-08 report -------------------------------------------------------------------------------

def test_US08_review_writes_markdown_html_and_json_with_every_live_use_case(tmp_path):
    out = tmp_path / "out"
    code = main(["review", "--register", str(SAMPLE / "register.csv"), "--events", str(SAMPLE / "events.csv"),
                 "--decisions", str(SAMPLE / "decisions.csv"), "--as-of", "2026-09-30", "--out", str(out)])
    assert code == 0
    md = (out / "review-2026-09-30.md").read_text()
    page = (out / "review-2026-09-30.html").read_text()
    data = json.loads((out / "review-2026-09-30.json").read_text())
    ids = {u["id"] for u in data["use_cases"]}
    assert ids == {"UC01", "UC02", "UC03", "UC04", "UC05", "UC06", "UC07", "UC08"}  # UC09 retired
    for uc in ids:
        assert uc in md and uc in page
    assert "prefers-color-scheme:dark" in page
    assert data["data_issues"] == {"raw-email-rejected": 1, "unknown-action": 1, "unknown-use-case": 1}


def test_US08_sample_portfolio_exercises_every_recommendation():
    rv = build(load(SAMPLE / "register.csv", SAMPLE / "events.csv"), AS_OF, load_config(None))
    labels = {r.use_case.id: r.recommendation.label for r in rv.rows}
    assert labels == {"UC01": SCALE, "UC02": ITERATE, "UC03": STOP, "UC04": HEALTHY, "UC05": AT_RISK,
                      "UC06": INSUFFICIENT, "UC07": "Not live", "UC08": ITERATE}


# --- US-09 decisions ----------------------------------------------------------------------------

def test_US09_a_decision_that_departs_from_the_evidence_is_marked_as_an_override(tmp_path):
    reg = [uc_row("UC1", target=100, launch="2026-05-01"), uc_row("UC2", target=10)]
    ev = usage("UC1", users=8, weeks=4, pos=0, neg=1) + usage("UC2", users=6, weeks=4)
    decisions = [["UC1", "2026-09-25", "Iterate", "Committee", ""],
                 ["UC2", "2026-09-25", "Scale", "Committee", ""],
                 ["UC2", "2026-07-01", "Iterate", "Committee", "older"]]
    rv, _ = review(tmp_path, reg, ev, decisions)
    rows = {r.use_case.id: r for r in rv.rows}
    assert rows["UC1"].override is True        # evidence says Stop, committee chose Iterate
    assert rows["UC2"].override is False       # latest decision matches the evidence
    assert rows["UC2"].decision.note == ""     # the latest decision wins


def test_US09_override_is_judged_against_the_recommendation_the_committee_saw(tmp_path):
    # Quarterly cycle: the decision is months old, but it recorded what the pack recommended then.
    reg = [uc_row("UC1", target=10), uc_row("UC2", target=10)]
    ev = usage("UC1", users=6, weeks=4) + usage("UC2", users=6, weeks=4)
    header = ["use_case_id", "date", "decision", "decided_by_role", "note", "recommendation_seen", "changed_by_pack"]
    dec = write_csv(tmp_path / "d.csv", header, [["UC1", "2026-06-30", "Scale", "Committee", "", "Iterate", "no"],
                                                 ["UC2", "2026-06-30", "Iterate", "Committee", "why", "Stop", "yes"]])
    reg_f = write_csv(tmp_path / "r.csv", HEADER, reg)
    ev_f = write_csv(tmp_path / "e.csv", ["date", "use_case_id", "user_id", "action"], ev)
    rv = build(load(reg_f, ev_f), AS_OF, load_config(None), load_decisions(dec))
    rows = {r.use_case.id: r for r in rv.rows}
    assert rows["UC1"].override and rows["UC1"].rationale_missing
    assert rows["UC2"].override and not rows["UC2"].rationale_missing
    assert rv.totals()["overrides_without_rationale"] == 1


def test_US09_the_pack_counts_decisions_changed_by_the_evidence(tmp_path):
    rv = build(load(SAMPLE / "register.csv", SAMPLE / "events.csv"), AS_OF, load_config(None),
               load_decisions(SAMPLE / "decisions.csv"))
    t = rv.totals()
    assert (t["decisions_this_review"], t["decisions_changed_by_pack"], t["overrides"],
            t["overrides_without_rationale"]) == (3, 1, 2, 1)


def test_US09_decisions_from_earlier_reviews_are_context_not_overrides(tmp_path):
    reg = [uc_row("UC1", target=100, launch="2026-05-01")]
    ev = usage("UC1", users=8, weeks=4, pos=0, neg=1)
    rv, _ = review(tmp_path, reg, ev, [["UC1", "2026-07-01", "Iterate", "Committee", ""]])
    assert rv.rows[0].decision is not None and rv.rows[0].override is False
