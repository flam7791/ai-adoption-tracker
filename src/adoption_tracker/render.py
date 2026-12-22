"""Render a Review as Markdown (for the committee pack), HTML (to open in a browser) and JSON."""
from __future__ import annotations

import html
import json

from .review import Review, Row

CHIP = {"Scale": "good", "Healthy": "good", "Iterate": "warn", "At risk": "bad", "Stop": "bad",
        "Insufficient data": "muted", "Not live": "muted"}


def _pct(x: float | None) -> str:
    return "n/a" if x is None else f"{x:.0%}"


def _ratio(x: float | None) -> str:
    return "n/a" if x is None else f"{x:.1f}x"


def _eur(x: float) -> str:
    return f"EUR {x:,.0f}"


def _decision_text(r: Row) -> str:
    if r.decision is None:
        return "none recorded"
    d = r.decision
    when = "this review" if r.decision_current else f"previous ({d.day.isoformat()})"
    t = f"{d.decision} - {d.decided_by_role}, {when}"
    if r.override:
        t += " - OVERRIDE: rationale missing" if r.rationale_missing else " - OVERRIDE (rationale recorded)"
    return t


def _checks(r: Row) -> list[str]:
    return [f"{c.text()}: {'met' if c.passed else 'not met'}" for c in r.recommendation.checks]


def _checks_short(r: Row) -> list[tuple[bool, str]]:
    """Compact form for the HTML table: (passed, 'adoption 67% / >= 40%')."""
    from .gates import LABELS, _fmt, shown
    out = []
    for c in r.recommendation.checks:
        v = "n/a" if c.value is None else shown(c.name, c.value, c.threshold)
        out.append((c.passed, f"{LABELS.get(c.name, c.name)} {v} / {c.direction} {_fmt(c.name, c.threshold)}"))
    return out


def markdown(rv: Review) -> str:
    t = rv.totals()
    out = [
        f"# AI use-case portfolio review - {rv.as_of.isoformat()}",
        "",
        f"Window: last {rv.window_weeks} weeks. Live use cases: {t['live']} of {t['use_cases']}. "
        f"Estimated value {_eur(t['value_eur_month'])}/month against running cost {_eur(t['cost_eur_month'])}/month "
        f"(value assumes the register's minutes saved per task at EUR {rv.hourly_cost_eur:g}/hour).",
        "",
        "The tracker recommends; the committee decides. Each line shows the evidence behind the recommendation.",
        "",
        "| Use case | Unit | Stage | Recommendation | Adoption | Repeat use | Satisfaction | Value/cost | Decision |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rv.rows:
        m, uc = r.metrics, r.use_case
        if uc.stage == "idea":
            out.append(f"| {uc.id} {uc.name} | {uc.business_unit} | idea | **Not live** | - | - | - | - | - |")
            continue
        out.append(
            f"| {uc.id} {uc.name} | {uc.business_unit} | {uc.stage} | **{r.recommendation.label}** | "
            f"{_pct(m.adoption)} ({m.active_users}/{uc.target_users}) | {_pct(m.repeat_use)} | "
            f"{_pct(m.satisfaction)} (n={m.feedback_count}) | {_ratio(m.value_to_cost)} | {_decision_text(r)} |"
        )
    out.insert(4, f"Decisions this review: {t['decisions_this_review']}, of which the committee says the pack changed "
                  f"{t['decisions_changed_by_pack']}. Overrides: {t['overrides']} "
                  f"(rationale missing: {t['overrides_without_rationale']}).")
    out.insert(5, "")
    out += ["", "## Why: the evidence behind each recommendation", ""]
    for r in rv.rows:
        out.append(f"- **{r.use_case.id} {r.recommendation.label}**: " + "; ".join(r.recommendation.reasons))
        out += [f"  - {c}" for c in _checks(r)]
    out += ["", "## Data quality", ""]
    if rv.issue_counts:
        out += [f"- {k}: {v}" for k, v in sorted(rv.issue_counts.items())]
        out.append("")
        out.append("Rejected rows are excluded from every figure above.")
    else:
        out.append("- no issues")
    return "\n".join(out) + "\n"


def to_json(rv: Review) -> str:
    rows = []
    for r in rv.rows:
        m = r.metrics
        rows.append({
            "id": r.use_case.id, "name": r.use_case.name, "business_unit": r.use_case.business_unit,
            "stage": r.use_case.stage, "recommendation": r.recommendation.label,
            "reasons": list(r.recommendation.reasons),
            "metrics": {
                "weeks_live": m.weeks_live, "active_users": m.active_users, "target_users": r.use_case.target_users,
                "adoption": round(m.adoption, 4), "repeat_use": m.repeat_use and round(m.repeat_use, 4),
                "satisfaction": m.satisfaction and round(m.satisfaction, 4), "feedback": m.feedback_count,
                "tasks": m.tasks, "value_eur_month": m.value_eur_month, "value_to_cost": None if m.value_to_cost is None else round(m.value_to_cost, 3),
                "weekly_active": list(m.weekly_active),
            },
            "decision": None if r.decision is None else {
                "decision": r.decision.decision, "date": r.decision.day.isoformat(),
                "current": r.decision_current, "override": r.override},
        })
    return json.dumps({"as_of": rv.as_of.isoformat(), "window_weeks": rv.window_weeks,
                       "totals": rv.totals(), "data_issues": rv.issue_counts, "use_cases": rows}, indent=2)


def _spark(values: tuple[int, ...]) -> str:
    w, h, pad = 120, 28, 2
    top = max(values) or 1
    step = (w - 2 * pad) / max(1, len(values) - 1)
    pts = " ".join(f"{pad + i * step:.1f},{h - pad - (v / top) * (h - 2 * pad):.1f}" for i, v in enumerate(values))
    last_x = pad + (len(values) - 1) * step
    last_y = h - pad - (values[-1] / top) * (h - 2 * pad)
    return (f'<svg class="spark" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="weekly active users, last 12 weeks: {", ".join(map(str, values))}">'
            f'<polyline points="{pts}" fill="none" stroke="currentColor" stroke-width="1.5"/>'
            f'<circle cx="{last_x:.1f}" cy="{last_y:.1f}" r="2.2" fill="currentColor"/></svg>')


CSS = """
:root{--bg:#fbfaf7;--fg:#1d1d1b;--muted:#6b6a65;--line:#e4e1d8;--card:#ffffff;
--good:#1f7a4d;--good-bg:#e3f2ea;--warn:#8a5a00;--warn-bg:#fbefd6;--bad:#a3312b;--bad-bg:#f8e1df;--mute-bg:#eeece6;--accent:#2b5ea7}
@media (prefers-color-scheme:dark){:root{--bg:#161614;--fg:#ecebe6;--muted:#a3a198;--line:#33322e;--card:#1f1f1c;
--good:#7fd1a6;--good-bg:#1d3328;--warn:#f0c46c;--warn-bg:#3a2f17;--bad:#f19a92;--bad-bg:#3d1f1c;--mute-bg:#2a2a26;--accent:#8fb4ee}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:1180px;margin:0 auto;padding:32px 16px 64px}h1{font-size:26px;margin:0 0 4px}h2{font-size:18px;margin:36px 0 10px}
.sub{color:var(--muted);margin:0 0 24px}.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px}
.tile{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px}.tile b{display:block;font-size:24px;font-variant-numeric:tabular-nums}
.tile span{color:var(--muted);font-size:13px}.wrap{overflow-x:auto;background:var(--card);border:1px solid var(--line);border-radius:10px;margin-top:20px}
table{border-collapse:collapse;width:100%;min-width:900px}th,td{text-align:left;padding:10px 12px;border-bottom:1px solid var(--line);vertical-align:top}
th{font-size:12px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted);font-weight:600}td.num{font-variant-numeric:tabular-nums;white-space:nowrap}
tr:last-child td{border-bottom:0}.chip{display:inline-block;padding:2px 9px;border-radius:999px;font-size:13px;font-weight:600;white-space:nowrap}
.good{color:var(--good);background:var(--good-bg)}.warn{color:var(--warn);background:var(--warn-bg)}.bad{color:var(--bad);background:var(--bad-bg)}
.muted{color:var(--muted);background:var(--mute-bg)}.why{color:var(--muted);font-size:13px;margin-top:4px}.spark{color:var(--accent);display:block}
.ovr{color:var(--bad);font-weight:600}.checks{margin:6px 0 0;padding:0;list-style:none;font-size:12px;color:var(--muted);font-variant-numeric:tabular-nums}.checks li{white-space:nowrap}.checks .met span{color:var(--good)}.checks .unmet span{color:var(--bad)}.small{font-size:13px;color:var(--muted)}ul{padding-left:20px}
"""


def html_page(rv: Review) -> str:
    t = rv.totals()
    e = html.escape
    counts: dict[str, int] = {}
    for r in rv.rows:
        counts[r.recommendation.label] = counts.get(r.recommendation.label, 0) + 1
    tiles = [
        (f"{t['live']}/{t['use_cases']}", "use cases live"),
        (str(counts.get("Scale", 0)), "ready to scale"),
        (str(counts.get("Stop", 0) + counts.get("At risk", 0)), "stop or at risk"),
        (_eur(t["value_eur_month"]), "estimated value / month"),
        (_eur(t["cost_eur_month"]), "running cost / month"),
    ]
    rows_html = []
    for r in rv.rows:
        m, uc = r.metrics, r.use_case
        if uc.stage == "idea":
            rows_html.append(
                f"<tr><td><b>{e(uc.id)}</b> {e(uc.name)}<div class='why'>{e(uc.business_unit)} - idea, launch planned "
                f"{uc.launch_date.isoformat()}</div></td><td><span class='chip muted'>Not live</span></td>"
                "<td class='num'>-</td><td class='num'>-</td><td class='num'>-</td><td class='num'>-</td><td></td>"
                f"<td class='small'>{e(_decision_text(r))}</td></tr>")
            continue
        dec = e(_decision_text(r))
        if r.rationale_missing:
            dec = f'<span class="ovr">{dec}</span>'
        rows_html.append(
            "<tr>"
            f"<td><b>{e(uc.id)}</b> {e(uc.name)}<div class='why'>{e(uc.business_unit)} - {e(uc.stage)}, "
            f"{m.weeks_live} weeks live</div></td>"
            f"<td><span class='chip {CHIP.get(r.recommendation.label, 'muted')}'>{e(r.recommendation.label)}</span>"
            f"<div class='why'>{'<br>'.join(e(x) for x in r.recommendation.reasons)}</div>"
            + (("<ul class='checks'>" + "".join(
                f"<li class='{'met' if ok else 'unmet'}'><span aria-label='{'met' if ok else 'not met'}'>"
                f"{'&#10003;' if ok else '&#10007;'}</span> {e(t)}</li>" for ok, t in _checks_short(r)) + "</ul>")
               if r.recommendation.checks else "")
            + "</td>"
            f"<td class='num'>{_pct(m.adoption)}<div class='why'>{m.active_users} of {uc.target_users}</div></td>"
            f"<td class='num'>{_pct(m.repeat_use)}</td>"
            f"<td class='num'>{_pct(m.satisfaction)}<div class='why'>n={m.feedback_count}</div></td>"
            f"<td class='num'>{_ratio(m.value_to_cost)}<div class='why'>{_eur(m.value_eur_month)}/mo</div></td>"
            f"<td>{_spark(m.weekly_active)}</td>"
            f"<td class='small'>{dec}</td>"
            "</tr>"
        )
    issues = "".join(f"<li>{e(k)}: {v}</li>" for k, v in sorted(rv.issue_counts.items())) or "<li>no issues</li>"
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Portfolio review {rv.as_of.isoformat()}</title><style>{CSS}</style></head>
<body><main>
<h1>AI use-case portfolio review</h1>
<p class="sub">As of {rv.as_of.isoformat()} - last {rv.window_weeks} weeks - the tracker recommends, the committee decides</p>
<div class="tiles">{''.join(f'<div class="tile"><b>{e(a)}</b><span>{e(b)}</span></div>' for a, b in tiles)}</div>
<div class="wrap"><table>
<thead><tr><th>Use case</th><th>Recommendation</th><th>Adoption</th><th>Repeat use</th><th>Satisfaction</th>
<th>Value / cost</th><th>Weekly active, 12 wks</th><th>Committee decision</th></tr></thead>
<tbody>{''.join(rows_html)}</tbody></table></div>
<h2>Data quality</h2><ul>{issues}</ul>
<p class="small">Rejected rows are excluded from every figure. Value is an estimate: tasks completed x the register's assumed
minutes saved per task x EUR {rv.hourly_cost_eur:g}/hour. Thresholds come from the committee's gate configuration.</p>
</main></body></html>
"""
