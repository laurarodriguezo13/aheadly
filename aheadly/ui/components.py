"""Small reusable UI pieces (cards, pills, lists). HTML is built from trusted app data only."""

from __future__ import annotations

import calendar
import html
from datetime import date

import streamlit as st

from aheadly.timefmt import format_local
from aheadly.ui import copy
from aheadly.ui.charts import scenario_chart


def money(value: float) -> str:
    value = round(value)
    return f"-${-value:,}" if value < 0 else f"${value:,}"


def day(d) -> str:
    """Nov 10, 2026 (no zero padding, works on every operating system)."""
    return f"{d:%b} {d.day}, {d.year}"


def browser_time_zone() -> str | None:
    """The visitor's time zone as their browser reports it ("America/New_York"), if known."""
    try:
        return st.context.timezone
    except Exception:  # older Streamlit, or no browser (tests): unknown
        return None


def local_time(value) -> str:
    """A stored time (UTC) in the visitor's own time zone."""
    return format_local(value, browser_time_zone())


def statement_notice(end, start, lag_days: int, example_name: str | None = None) -> None:
    """Say when the statement stops before yesterday, so the forecast can't start today.
    The example business always says it is an example instead (its statement is fixed)."""
    if example_name:
        st.info(copy.EXAMPLE_NOTICE.format(name=example_name, end=day(end), start=day(start)))
    elif lag_days >= 7:
        st.warning(copy.STATEMENT_OLD.format(end=day(end), start=day(start), days=lag_days + 1))
    elif lag_days > 0:
        st.info(copy.STATEMENT_BEHIND.format(end=day(end), start=day(start)))


def weeks(n: int) -> str:
    return "1 week" if n == 1 else f"{n} weeks"


def stat_card(
    label: str, value: str, sub: str = "", tone: str = "", background: str = "lav", term: str | None = None
) -> None:
    """`term`: a glossary word; its meaning shows on the ⓘ next to the label (roadmap 5.3)."""
    tip = (
        f' <span class="ah-help" title="{html.escape(copy.meaning(term), quote=True)}">ⓘ</span>'
        if term
        else ""
    )
    st.markdown(
        f'<div class="ah-card {background}"><div class="ah-label">{html.escape(label)}{tip}</div>'
        f'<div class="ah-value {tone}">{html.escape(value)}</div>'
        f'<div class="ah-sub">{html.escape(sub)}</div></div>',
        unsafe_allow_html=True,
    )


def card(body_html: str, background: str = "") -> None:
    st.markdown(f'<div class="ah-card {background}">{body_html}</div>', unsafe_allow_html=True)


def info_card(title: str, body_html: str, background: str = "", icon: str = "", tall: bool = True) -> None:
    """Titled card used for the alert blocks (storyboard frame 4)."""
    icon_html = f'<span class="ah-icon">{html.escape(icon)}</span>' if icon else ""
    classes = f"ah-card {background} {'tall' if tall else ''}"
    st.markdown(
        f'<div class="{classes}"><div class="ah-card-title">{icon_html}{html.escape(title)}</div>{body_html}</div>',
        unsafe_allow_html=True,
    )


def section_title(title: str) -> None:
    st.markdown(f'<div class="ah-card-title">{html.escape(title)}</div>', unsafe_allow_html=True)


def rows_html(rows: list[tuple[str, str]]) -> str:
    return "".join(
        f'<div class="ah-row"><span>{html.escape(label)}</span><b>{html.escape(value)}</b></div>'
        for label, value in rows
    )


def dismissed_words(alerts) -> str:
    """'"Warning: your cash could run out"', or 'two alerts'."""
    if len(alerts) == 1:
        return f'"{alerts[0].title}"'
    return f"{len(alerts)} alerts"


def _alert_when(alert) -> str:
    """'in 5 weeks', or for a charge to check (roadmap R.1) the day it was charged."""
    if alert.type in ("duplicate_charge", "unusual_charge"):
        charged = date.fromisoformat(alert.facts["date"])
        return copy.CHARGED_ON.format(date=f"{charged:%b} {charged.day}")
    return f"in {weeks(alert.weeks_ahead)}"


def alert_list_html(alerts) -> str:
    items = "".join(
        f'<li><span class="ah-dot {a.severity}">!</span><div><b>{html.escape(a.title)}</b>'
        f'<div class="ah-muted">{_alert_when(a)}</div></div></li>'
        for a in alerts
    )
    return f'<ul class="ah-list">{items}</ul>'


def banner(text: str, icon: str = "✦") -> None:
    st.markdown(
        f'<div class="ah-banner"><span class="ah-icon">{icon}</span>{html.escape(text)}</div>',
        unsafe_allow_html=True,
    )


def chart_note(text: str | None) -> None:
    """The 1–3 sentences under a chart (roadmap 4.2)."""
    if text:
        st.markdown(f'<p class="ah-chart-note">{html.escape(text)}</p>', unsafe_allow_html=True)


def insight_heading(card: dict) -> str:
    """A thing we noticed: a pill saying how much it matters, then its title (roadmap 4.3)."""
    level = "medium" if card["severity"] == "medium" else "low"
    pill = f'<span class="ah-pill {level}">{html.escape(copy.INSIGHT_PILLS[level].upper())}</span>'
    return f'{pill} <span style="font-weight:700;color:var(--navy)">{html.escape(card["title"])}</span>'


def severity_pill(severity: str, below_zero: bool = False) -> str:
    """An alert's pill; one whose lowest point is below zero says URGENT (roadmap R.1)."""
    if below_zero:
        return f'<span class="ah-pill urgent">{copy.URGENT_PILL}</span>'
    return f'<span class="ah-pill {severity}">{severity.upper()}</span>'


def hero(title: str, body: str) -> None:
    st.markdown(
        f'<div class="ah-hero"><h2>{html.escape(title)}</h2><p>{html.escape(body)}</p></div>',
        unsafe_allow_html=True,
    )


def scenario_metrics(result) -> None:
    """Best / Base / Worst lowest balance of a what-if (storyboard frame 5 result card)."""
    scen = result.scenario
    cols = st.columns(3)
    values = [
        (copy.BEST_CASE, scen.min_p90, "teal", "best_case"),
        (copy.BASE_CASE, scen.lowest.balance_p50, "purple", "base_case"),
        (copy.WORST_CASE, scen.min_p10, "", "worst_case"),
    ]
    for col, (label, value, tone, term) in zip(cols, values):
        tone = "red" if value < result.low_cash_line else tone
        with col:
            stat_card(
                label, money(value), copy.LOWEST_BALANCE, tone, "sky" if tone != "red" else "rose", term
            )
    numbers = result.summary()  # the chance before and after (roadmap 3.1)
    before, after = numbers["baseline"]["chance_below_line_pct"], numbers["scenario"]["chance_below_line_pct"]
    if after is not None:
        st.caption(copy.CHANCE_SCENARIO.format(after=copy.chance_words(after), before=before))


def proposal_card(core, items, key: str) -> int:
    """Roadmap 2.4: plan items read from the owner's words, editable, saved only on Add.
    Returns how many were added (0 if not yet)."""
    names = {v: k for k, v in copy.DIRECTION_NAMES.items()}
    cols = copy.PROPOSAL_COLUMNS
    st.caption(copy.PROPOSAL_INTRO)
    rows = [
        {
            cols["label"]: i.label,
            cols["direction"]: copy.DIRECTION_NAMES[i.direction],
            cols["amount"]: i.amount,
            cols["due_date"]: i.due_date,
            cols["repeats"]: i.repeats,
            cols["maybe"]: i.certainty == "maybe",
        }
        for i in items
    ]
    edited = st.data_editor(
        rows,
        key=f"{key}-editor",
        hide_index=True,
        num_rows="dynamic",
        width="stretch",
        column_config={
            cols["direction"]: st.column_config.SelectboxColumn(options=list(copy.DIRECTION_NAMES.values())),
            cols["amount"]: st.column_config.NumberColumn(min_value=0.0, format="dollar"),
            cols["due_date"]: st.column_config.DateColumn(format="MMM D, YYYY"),
            cols["repeats"]: st.column_config.SelectboxColumn(
                options=["once", "weekly", "every two weeks", "monthly"]
            ),
        },
    )
    for item in items:
        if item.problem:
            st.caption(
                copy.PROPOSAL_PROBLEM.format(label=item.label or copy.PROPOSAL_UNNAMED, problem=item.problem)
            )
    if not st.button(copy.ADD_TO_PLAN, key=f"{key}-add", type="primary"):
        return 0
    chosen = [
        {
            "label": row.get(cols["label"]),
            "direction": names.get(row.get(cols["direction"]), "out"),
            "amount": row.get(cols["amount"]),
            "date": row.get(cols["due_date"]),
            "repeats": row.get(cols["repeats"]) or "once",
            "certainty": "maybe" if row.get(cols["maybe"]) else "sure",
        }
        for row in edited
        if row.get(cols["label"]) or row.get(cols["amount"])
    ]
    try:
        return core.add_plan_items(chosen)
    except ValueError as exc:
        st.error(copy.ADD_PROBLEM.format(problem=exc))
        return 0


def owner_file_card(core, entry: dict, key: str) -> str | None:
    """Roadmap 2.5: one file the owner keeps: what we found, the kind (they can change it), and
    Use / Skip. `entry` = {"name", "content", "read"}. Returns "used", "skipped" or None."""
    read = entry["read"]
    kinds = list(copy.OWNER_KIND_NAMES)
    with st.container(border=True):
        st.markdown(f"**{html.escape(read.name)}**")
        current = kinds.index(read.kind) if read.kind in kinds else None
        picked = st.selectbox(
            copy.OWNER_FILE_KIND,
            kinds,
            index=current,
            format_func=lambda k: copy.OWNER_KIND_NAMES[k],
            key=f"{key}-kind",
            placeholder="Pick what this file is",
        )
        if picked and picked != read.kind:
            read = entry["read"] = core.read_owner_file(
                entry["content"], read.name, picked, entry.get("columns")
            )
        if read.details.get("kind_from") == "ai":
            st.caption(copy.OWNER_FILE_AI)
        if read.problem:
            st.warning(read.problem)
        missing = read.details.get("missing_roles", [])
        if missing:  # the titles didn't say: the owner points at the columns
            samples = read.details.get("samples", {})
            hint = dict(entry.get("columns") or {})
            for col, role in zip(st.columns(len(missing)), missing):
                choice = col.selectbox(
                    copy.OWNER_COLUMN_PICK.format(role=copy.OWNER_ROLE_NAMES.get(role, role)),
                    read.headers,
                    index=None,
                    format_func=lambda h: f"{h} (e.g. {samples[h]})" if samples.get(h) else h,
                    key=f"{key}-col-{role}",
                )
                if choice:
                    hint[role] = choice
            if hint != (entry.get("columns") or {}):
                entry["columns"] = hint
                entry["read"] = core.read_owner_file(entry["content"], read.name, picked or read.kind, hint)
                st.rerun()
        elif read.kind:
            st.write(owner_file_summary(read))
            if read.details.get("skipped"):
                st.caption(copy.OWNER_SKIPPED.format(n=read.details["skipped"]))
            if read.details.get("total_rows"):
                st.caption(copy.OWNER_TOTAL_ROWS.format(n=read.details["total_rows"]))
            if read.items:
                st.dataframe(
                    [
                        {"What": i.label, "Date": day(i.due_date), "Amount": money(i.amount),
                         "Sure?": "maybe" if i.certainty == "maybe" else "yes"}
                        for i in read.items
                    ],
                    hide_index=True,
                    width="stretch",
                )  # fmt: skip
            if read.details.get("already_planned"):
                st.caption(copy.OWNER_FILE_ALREADY.format(n=read.details["already_planned"]))
            if read.details.get("card_payments_left_out"):
                st.caption(copy.OWNER_FILE_CARD_LEFT_OUT.format(n=read.details["card_payments_left_out"]))
            if read.details.get("done"):
                st.caption(copy.OWNER_FILE_DONE.format(n=read.details["done"]))
            if read.details.get("paid_off"):
                st.caption(copy.OWNER_FILE_PAID_OFF.format(n=read.details["paid_off"]))
        use_col, skip_col = st.columns([1, 4])
        if use_col.button(copy.OWNER_FILE_USE, key=f"{key}-use", type="primary", disabled=bool(read.problem)):
            with st.spinner(copy.CHECKING_MONEY):  # the forecast reruns: up to a minute with Prophet
                added = core.use_owner_file(read)
            st.session_state.setdefault("owner_file_notes", []).append(
                copy.OWNER_FILE_USED.format(name=read.name, n=added)
                if read.items
                else copy.OWNER_FILE_NOTED.format(name=read.name)
            )
            return "used"
        if skip_col.button(copy.OWNER_FILE_SKIP, key=f"{key}-skip"):
            return "skipped"
    return None


def owner_file_summary(read) -> str:
    """One plain sentence or two about what a file holds."""
    d = read.details
    if read.kind == "upcoming_payments":
        dates = sorted(i.due_date for i in read.items) or [None]
        return copy.OWNER_SUMMARY["upcoming_payments"].format(
            rows=read.rows,
            n_in=sum(1 for i in read.items if i.amount > 0),
            n_out=sum(1 for i in read.items if i.amount < 0),
            first=day(dates[0]) if dates[0] else "-",
            last=day(dates[-1]) if dates[-1] else "-",
            past=d.get("already_past", 0),
        )
    if read.kind == "receivables":
        return copy.OWNER_SUMMARY["receivables"].format(
            rows=read.rows,
            total=money(read.total),
            overdue=read.overdue_rows,
            doubtful=len(d.get("doubtful", [])),
        )
    if read.kind == "employees":
        text = copy.OWNER_SUMMARY["employees"].format(
            rows=read.rows,
            total=money(read.total),
            period=d["period"],
            per_month=money(d["per_month"]),
            found=money(d.get("payroll_found_per_month", 0)),
        )
        found = d.get("payroll_found_per_month", 0)
        if found and abs(found - d["per_month"]) > 0.1 * d["per_month"]:
            text += " " + copy.OWNER_SUMMARY["employees_mismatch"]
        return text
    if read.kind == "ledger":
        return copy.OWNER_SUMMARY["ledger"].format(rows=read.rows, total=money(read.total))
    low = d.get("below_reorder", [])
    names = f": {', '.join(low[:5])}" if low else ""
    return copy.OWNER_SUMMARY["inventory"].format(
        rows=read.rows, total=money(read.total), low=len(low), names=names
    )


def seasons_editor(core, key: str, busy: list[int], slow: list[int], own: dict[int, float]) -> tuple:
    """Roadmap 2.7: pick busy and slow months; for each, what the statement says about it and the
    owner's own estimate. Returns (busy, slow, changes): `changes` holds only months where the owner's
    number differs from the statement's."""
    months = list(range(1, 13))
    name = lambda m: calendar.month_name[m]  # noqa: E731
    left, right = st.columns(2)
    busy = left.multiselect(copy.BUSY_MONTHS, months, default=busy, format_func=name, key=f"{key}-busy")
    slow = right.multiselect(
        copy.SLOW_MONTHS, [m for m in months if m not in busy], default=[m for m in slow if m not in busy],
        format_func=name, key=f"{key}-slow",
    )  # fmt: skip
    found = core.season_estimates(busy, slow)
    changes: dict[int, float] = {}
    for month in sorted(set(busy) | set(slow)):
        change = found.get(month)
        is_busy = month in busy
        if change is None:
            st.caption(copy.SEASON_NOT_IN_STATEMENT.format(month=name(month)))
            default = 0
        else:
            words = {
                "month": name(month),
                "pct": f"{abs(change):.0%}",
                "more_less": "more" if change > 0 else "less",
            }
            agrees = change != 0 and (change > 0) == is_busy
            st.caption((copy.SEASON_FOUND if agrees else copy.SEASON_DISAGREES).format(**words))
            default = round(change * 100) if agrees else 0
        if month in own:
            default = round(own[month] * 100)
        typed = st.number_input(
            copy.SEASON_ESTIMATE.format(month=name(month)),
            min_value=-70,
            max_value=200,
            value=int(default),
            step=5,
            key=f"{key}-pct-{month}",
        )
        statement_default = round(change * 100) if change is not None and (change > 0) == is_busy else 0
        if typed != statement_default:
            changes[month] = typed / 100
    st.caption(copy.SEASON_HOW)
    return busy, slow, changes


def impact_line(impact: dict) -> str:
    return copy.ACTION_IMPACT.format(
        before=money(impact["lowest_before"]),
        after=money(impact["lowest_after"]),
        risk_before=copy.risk_name(impact["risk_before"], impact["lowest_before"]),
        risk_after=copy.risk_name(impact["risk_after"], impact["lowest_after"]),
        chance_before=impact["chance_before"],
        chance_after=impact["chance_after"],
    )


def open_suggestion(action: dict, source: str, context: list[dict] | None = None) -> None:
    """Opens one suggestion on the Suggestions sub-tab (roadmap R.3)."""
    st.session_state["open_suggestion"] = {"action": action, "source": source, "context": context or []}
    st.session_state.pop("suggestion_mine", None)
    st.session_state.pop("suggestion_message", None)
    st.switch_page("aheadly/ui/views/suggestion.py")


def suggestion_cards(
    actions: list[dict], key_prefix: str, source: str, title: str = copy.ACTIONS_TITLE, context=None
) -> None:
    """Roadmap R.3: each suggestion as a compact card (what, its effect, Open); the detail, how to do
    it, changing it and "Not for me" are on the Suggestions sub-tab. General advice (nothing to test)
    stays here with its steps."""
    if not actions:
        return
    st.markdown(f"**{title}**")
    for i, action in enumerate(actions):
        with st.container(border=True):
            if action.get("adjustments"):
                left, right = st.columns([5, 1], vertical_alignment="center")
                left.markdown(f"**{action['label']}**")
                left.caption(impact_line(action["impact"]))
                if right.button(copy.SUGGESTION_OPEN, key=f"{key_prefix}-open-{i}", type="primary"):
                    open_suggestion(action, source, context)
            else:
                st.markdown(f"**{action['label']}**  \n{action.get('detail', '')}")
                st.caption(copy.ACTION_GENERAL)
                if action.get("how_to"):
                    with st.expander(copy.ACTION_HOW):
                        st.markdown("\n".join(f"{n}. {step}" for n, step in enumerate(action["how_to"], 1)))


def action_rows(core, actions: list[dict], key_prefix: str, title: str = copy.ACTIONS_TITLE) -> None:
    """Roadmap 3.2–3.3 (alerts) and 4.3 (insights): each suggestion with what it changes, Test this,
    how to do it and a message."""
    if not any(a.get("how_to") for a in actions):
        return
    st.markdown(f"**{title}**")
    for i, action in enumerate(actions):
        key = f"{key_prefix}-{i}"
        with st.container(border=True):
            st.markdown(f"**{action['label']}**  \n{action.get('detail', '')}")
            if action.get("impact"):
                st.caption(impact_line(action["impact"]))
            else:
                st.caption(copy.ACTION_GENERAL)
            with st.expander(copy.ACTION_HOW):
                st.markdown("\n".join(f"{n}. {step}" for n, step in enumerate(action.get("how_to", []), 1)))
                if action.get("kind") in ("move_payment", "split_payment", "collect_early"):
                    if st.button(copy.ACTION_DRAFT, key=f"{key}-draft"):
                        st.session_state[f"{key}-message"] = core.draft_message(action)
                    if st.session_state.get(f"{key}-message"):
                        st.code(st.session_state[f"{key}-message"], language=None, wrap_lines=True)
                        st.caption(copy.ACTION_DRAFT_NOTE)
            if action.get("adjustments"):
                if st.button(copy.ACTION_TEST, key=f"{key}-test", type="primary"):
                    st.session_state[f"{key}-result"] = core.run_what_if(
                        action["adjustments"], name=action["label"]
                    )
                result = st.session_state.get(f"{key}-result")
                if result is not None:
                    st.plotly_chart(
                        scenario_chart(result.baseline, result.scenario, result.low_cash_line),
                        width="stretch",
                        config={"displayModeBar": False},
                        key=f"{key}-chart",
                    )
                    chart_note(core.scenario_chart_summary(result))
                    scenario_metrics(result)
                    if st.button(copy.SAVE_PLAN, key=f"{key}-save"):
                        with st.spinner(copy.SAVING_PLAN):
                            core.save_plan(result)
                        st.session_state.pop(f"{key}-result", None)
                        st.toast(copy.ACTION_SAVED)
                        st.rerun()


def glossary() -> None:
    """Roadmap 5.3: every money word and what it means, folded (the ⓘ tips don't work on a phone)."""
    with st.expander(copy.GLOSSARY_TITLE):
        st.caption(copy.GLOSSARY_HELP)
        st.markdown("\n".join(f"- **{name}**: {text}" for name, text in copy.GLOSSARY.values()))
