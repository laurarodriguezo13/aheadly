"""Deterministic, number-safe text built straight from facts and tool results.

Used by the offline StubClient and as the graceful fallback whenever a real
LLM call fails or the guardrail rejects its answer twice.
"""

from __future__ import annotations

from datetime import date


def money(value: float) -> str:
    value = round(value)
    return f"-${-value:,}" if value < 0 else f"${value:,}"


def day(iso: str) -> str:
    """'2026-12-15' → 'Dec 15, 2026' (anything else is returned as it is)."""
    try:
        return date.fromisoformat(str(iso)[:10]).strftime("%b %d, %Y").replace(" 0", " ")
    except ValueError:
        return str(iso)


def weeks(n: int) -> str:
    return "1 week" if n == 1 else f"{n} weeks"


def _picked_clause(picked: dict | None) -> str:
    """Issue 20: which day code chose for "next month", and why."""
    if not picked:
        return ""
    when = day(picked["day"])
    tried = f"I tried all {picked['days_tried']} weekdays next month for {picked['label']}: "
    if picked["why"] == "earliest_above_line":
        return tried + f"{when} is the earliest that keeps you above your low cash line. "
    return tried + f"none keeps you above your low cash line, and {when} leaves you the most. "


def answer_from_tool(tool: str, data: dict) -> str:
    if "error" in data:
        return f"I couldn't do that: {data['error']} Try asking in another way."
    if tool == "run_scenario":
        s = data["scenario"]
        verdict = {
            "safe": "That looks safe: even in a bad month you stay above your low cash line.",
            "watch": (
                "Your base case stays above your low cash line, but in a bad month you could dip below it, "
                "so keep an eye on it."
            ),
            "act_now": "That still looks tight, so I would wait or change something else first.",
        }[data["risk_level"]]
        return (
            _picked_clause(data.get("picked_day"))
            + f"If you do that, your lowest balance would be about {money(s['lowest_base_case'])} "
            f"around {day(s['lowest_date'])} (worst case {money(s['lowest_worst_case'])}, best case "
            f"{money(s['lowest_best_case'])}). Your low cash line is {money(data['low_cash_line'])}. {verdict}"
            + chance_clause(s.get("chance_below_line_pct"))
        )
    if tool == "get_forecast":
        low = data["lowest_point"]
        verdict = {
            "safe": "you stay above your low cash line, even in a bad month.",
            "watch": (
                "you stay above your low cash line in the base case, but in a bad month you could dip to "
                f"about {money(data['lowest_worst_case'])}, so keep an eye on it."
            ),
            "act_now": "you would dip below your low cash line, so it is worth acting early.",
        }[data["risk_level"]]
        period = (
            f"Between now and {day(data['until'])}"
            if data.get("until")
            else f"Over the next {data['weeks']} weeks"
        )
        return (
            f"{period} your lowest point is about {money(low['balance_base_case'])} "
            f"on {day(low['date'])}, which means {verdict}" + chance_clause(data.get("chance_below_line_pct"))
        )
    if tool == "get_cash_summary":
        return (
            f"You have {money(data['current_balance'])} today. In the last 30 days {money(data['money_in_30d'])} "
            f"came in and {money(data['money_out_30d'])} went out. Your low cash line is {money(data['low_cash_line'])}."
        )
    if tool == "get_upcoming_outflows":
        lines = ", ".join(
            f"{o['label']} {money(o['amount'])} on {day(o['date'])}" for o in data["outflows"][:3]
        )
        return f"The biggest payments coming up are: {lines}. Plan for those first."
    if tool == "safe_to_spend":
        line = money(data["low_cash_line"])
        if data["safe_to_spend_now"] > 0:
            text = (
                f"You could spend up to {money(data['safe_to_spend_now'])} today and even a bad month would "
                f"stay above your {line} line for the next 8 weeks."
            )
        else:
            text = (
                f"Nothing is safe to spend right now: in a bad month your cash could already dip to "
                f"{money(data['lowest_worst_case'])}, below your {line} line."
            )
        pay = data.get("owner_pay")
        if pay and pay["safe_per_payment"] <= 0:
            text += (
                f" For your own pay ({pay['how_often']}), even pausing it wouldn't keep a bad "
                f"month above the line (now {money(pay['now_per_payment'])} per payment)."
            )
        elif pay:
            text += (
                f" For your own pay ({pay['how_often']}), up to "
                f"{money(pay['safe_per_payment'])} per payment keeps a bad month above the line for the next "
                f"8 weeks (now {money(pay['now_per_payment'])})."
            )
        return text
    if tool == "compare_financing":
        return financing_answer(data)
    if tool == "get_insights":
        return insights_answer(data)
    if tool == "get_suggestions":
        return suggestions_answer(data)
    if tool == "get_alerts":
        if not data["alerts"]:
            return "You have no open alerts right now. Things look calm."
        first = data["alerts"][0]
        return f"{first['title']}: {first['body']}" + fixes_sentence(first.get("fixes", []))
    if tool == "get_transactions":
        return f"Here are your last {len(data['transactions'])} transactions."
    if tool == "propose_plan_items":
        if not data["proposed"]:
            return 'I couldn\'t find a payment or income in that. Try with the amount and the day, like "$1,650 on Dec 2".'
        parts = []
        for item in data["proposed"]:
            way = "coming in" if item["direction"] == "in" else "going out"
            amount = money(item["amount"]) if item["amount"] else "an amount you didn't say"
            when = f" on {_short_date(item['due_date'])}" if item["due_date"] else ""
            parts.append(f"{item['label']}, {amount} {way}{when}")
        return (
            "Here's what I understood: "
            + "; ".join(parts)
            + ". It isn't saved yet: check it below and press Add."
        )
    return "Here is what I found."


def fixes_sentence(fixes: list[dict]) -> str:
    """Roadmap R.1: an alert answer says what would help, with what the tested fix changes."""
    if not fixes:
        return ""
    best = fixes[0]
    tested = best.get("tested")
    if tested:
        effect = (
            f", which takes your lowest point from {money(tested['lowest_before'])} to "
            f"{money(tested['lowest_after'])}"
        )
    else:
        effect = (
            f": {best['detail'][:1].lower()}{best['detail'][1:].rstrip('.')}" if best.get("detail") else ""
        )
    more = " More ideas are on the Alerts page." if len(fixes) > 1 else ""
    return f" What would help most: {best['label'][:1].lower()}{best['label'][1:]}{effect}.{more}"


def _short_date(iso: str) -> str:
    """'2026-12-02' → 'Dec 2'."""
    d = date.fromisoformat(iso)
    return f"{d:%b} {d.day}"


def chance_clause(pct: int | None) -> str:
    """For chat answers (roadmap 3.1): ' The chance of dipping below your line: about 64%.'"""
    if pct is None:
        return ""
    if pct == 0:
        return " None of the ways the coming weeks could go dips below your line."
    if pct == 100:
        return " Every way the coming weeks could go dips below your line."
    return f" The chance of dipping below your line: about {pct}%."


def chance_sentence(pct: int | None) -> str:
    """For the alert (roadmap 3.1): ' About 64% of the ways the coming weeks could go dip below it.'"""
    if pct is None:
        return ""
    if pct == 0:
        return " None of the ways the coming weeks could go dips below it."
    if pct == 100:
        return " Every way the coming weeks could go dips below it."
    return f" About {pct}% of the ways the coming weeks could go dip below it."


CHARGE_ALERTS = ("duplicate_charge", "unusual_charge")


def late_customer_sentence(facts: dict) -> str:
    """Roadmap R.3b: a customer paying later, whose money now lands after the tight days."""
    late = facts.get("late_customer")
    if not late:
        return ""
    return (
        f" {late['customer']} now pays every {late['every_days_now']} days instead of every "
        f"{late['every_days_before']}, so their payment comes {_short_date(late['at_new_pace'])}, after the tight days."
    )


BELOW_ZERO_SENTENCE = " Payments due that week could bounce or put you into overdraft."


def alert_title(facts: dict) -> str:
    """How serious it is, from the numbers: code picks the title, the model only writes the body."""
    kind = facts["type"]
    if kind == "idle_cash":
        return "Good news: you have cash to spare"
    if kind == "watch":
        return "Keep an eye on: a bad month could take you below your line"
    if kind == "duplicate_charge":
        return f"Check this charge: {facts['payee']} charged twice"
    if kind == "unusual_charge":
        return f"Check this charge: {facts['payee']}"
    if facts["lowest_balance"] < 0:
        return "Warning: your cash could run out"
    return "Heads up: you may run low on cash"


def alert_text(facts: dict) -> dict:
    if facts["type"] in CHARGE_ALERTS:  # roadmap R.1: the charge itself, as the insight words it
        return {
            "title": alert_title(facts),
            "body": insight_body(facts),
            "actions": insight_actions(facts.get("possible_actions", [])),
        }
    if facts["type"] == "watch":
        outflows = facts.get("top_outflows", [])
        names = " and ".join(f"{o['label']} ({money(o['amount'])})" for o in outflows[:2])
        cause = f" Around then {names} {'are' if len(outflows) > 1 else 'is'} due." if outflows else ""
        return {
            "title": alert_title(facts),
            "body": (
                f"In the most likely case you stay above your {money(facts['low_cash_line'])} line, but a bad month "
                f"could take you to about {money(facts['lowest_worst_case'])} in {weeks(facts['weeks_ahead'])}."
                + chance_sentence(facts.get("chance_below_line_pct"))
                + cause
                + late_customer_sentence(facts)
            ),
            "actions": _SHORTFALL_ACTIONS,
        }
    if facts["type"] == "idle_cash":
        return {
            "title": alert_title(facts),
            "body": (
                f"Even in a bad case your balance stays above {money(facts['lowest_worst_case'])} for the next "
                f"8 weeks. That money could work harder for you."
            ),
            "actions": [
                {
                    "label": "Pay a supplier early",
                    "detail": "Ask for a discount in exchange.",
                    "how_to": [
                        "Pick a supplier you pay every month.",
                        "Offer to pay early for a small discount.",
                    ],
                },
                {
                    "label": "Buy inventory in bulk",
                    "detail": "Lock in prices with your main suppliers.",
                    "how_to": [
                        "Ask your main supplier for a bulk price.",
                        "Buy only what you use in the next months.",
                    ],
                },
            ],
        }
    outflows = facts["top_outflows"]
    # payment names as written (lowercasing them broke names like "Christmas ingredients")
    cause = " and ".join(f"{o['label']} ({money(o['amount'])})" for o in outflows[:2])
    body = (
        f"Your balance could drop to about {money(facts['lowest_balance'])} in {weeks(facts['weeks_ahead'])}, "
        f"below your {money(facts['low_cash_line'])} line, because {cause} land close together."
    )
    body += chance_sentence(facts.get("chance_below_line_pct"))
    if facts["lowest_balance"] < 0:  # roadmap R.1: below zero says what it means
        body += BELOW_ZERO_SENTENCE
    body += late_customer_sentence(facts)
    return {
        "title": alert_title(facts),
        "body": body,
        "actions": _SHORTFALL_ACTIONS,
    }


_SHORTFALL_ACTIONS = [
    {
        "label": "Delay the planned purchase",
        "detail": "Moving a big purchase by a few weeks changes a lot.",
        "how_to": [
            "Look at what you plan to buy in the tight week.",
            "Ask whether it can wait a few weeks.",
        ],
    },
    {
        "label": "Collect invoices early",
        "detail": "Ask customers who owe you to pay a little sooner.",
        "how_to": ["List who owes you money.", "Ask the biggest ones to pay a little sooner."],
    },
    {
        "label": "Negotiate payment terms",
        "detail": "Split the big supplier bill in two.",
        "how_to": [
            "Call the supplier before the bill is due.",
            "Ask to pay half now and half later.",
        ],
    },
]


# ------------------------------------------------------------- actions (roadmap 3.2)
def action_words(
    kind: str,
    payee: str = "",
    amount: float = 0.0,
    when: str | None = None,
    new_when: str | None = None,
    pct: int = 0,
    weekly: float = 0.0,
) -> dict:
    """Label, detail and how-to steps for a suggestion worked out by code (it names the real payment)."""
    if kind == "owner_pay":
        label = (
            "Pause your own pay for the next 8 weeks"
            if pct >= 100
            else f"Pay yourself {pct}% less for the next 8 weeks"
        )
        return {
            "label": label,
            "detail": f"{payee}: {money(amount)} each time, {money(amount * (100 - pct) / 100)} instead.",
            "how_to": [
                "Work out what you need to live on for the next weeks.",
                "Change or skip the transfer to your own account until the tight weeks pass.",
                "Then press Save as my plan.",
            ],
        }
    if kind == "price":
        return {
            "label": f"Raise prices about {pct}%",
            "detail": f"If customers keep buying as they do now, about {money(weekly * pct / 100)} more comes in each week.",
            "how_to": [
                "Start with your best-selling items.",
                "Tell regular customers ahead, and keep quality the same.",
                "Check your sales for two weeks before counting on it; then press Save as my plan.",
            ],
        }
    old, new = _short_date(when), _short_date(new_when)
    if kind == "split_payment":  # roadmap 3.7
        return {
            "label": f"Pay {payee} in two parts",
            "detail": (
                f"Ask to pay half ({money(amount / 2)}) on {old} as planned and the other half on {new}, "
                f"instead of all {money(amount)} on {old}."
            ),
            "how_to": [
                f"Call or message them this week, before {old}: many suppliers accept part now, part later.",
                f"Agree on {money(amount / 2)} on {old} and {money(amount / 2)} on {new}, in writing.",
                "If they agree, press Save as my plan so the forecast uses both dates.",
            ],
        }
    if kind == "move_payment":
        return {
            "label": f"Move {payee} to {new}",
            "detail": f"Ask to pay the {money(amount)} due {old} on {new} instead.",
            "how_to": [
                f"Call or message them this week, before {old}.",
                f"Ask to pay on {new} instead of {old}, and confirm the new date in writing.",
                "If they agree, press Save as my plan so the forecast uses the new date.",
            ],
        }
    return {
        "label": f"Ask for {payee} by {new}",
        "detail": f"The {money(amount)} due {old} would arrive before the tight week.",
        "how_to": [
            "Message them a few days ahead.",
            f"Ask whether they could pay by {new} instead of {old}; a small discount for paying early can help.",
            "If they agree, press Save as my plan.",
        ],
    }


def financing_words(plan: dict) -> dict:
    """Label, detail and how-to steps for one of the owner's own ways to cover a gap (roadmap 3.6)."""
    kind, name = plan["kind"], plan["label"]
    take, repay = _short_date(plan["take"].isoformat()), _short_date(plan["repay"].isoformat())
    cost = money(plan["cost"])
    if kind == "supplier_terms":
        return {
            "label": f"Ask {plan['option']['payment']} for {int(plan['days'])} more days",
            "detail": f"Pay the {money(plan['amount'])} on {repay} instead of {take}; costs {cost}.",
            "how_to": [
                f"Call them before {take} and ask for the {int(plan['days'])} extra days they offer.",
                "Get the new date (and any fee) in writing.",
                "Press Test this, then Save as my plan.",
            ],
        }
    if kind == "invoice_early":
        return {
            "label": f"Get {plan['option']['payment']} paid early",
            "detail": f"The {money(plan['amount'])} due {repay} would arrive by {take}, less a {cost} fee.",
            "how_to": [
                "Ask your customer, or the service that pays invoices early, a week ahead.",
                "Check the fee in dollars before you accept.",
                "Press Test this, then Save as my plan.",
            ],
        }
    if kind == "own_money":
        return {
            "label": f"Put in {money(plan['amount'])} of your own money",
            "detail": f"From {take}, taken back on {repay}, when the business can afford it.",
            "how_to": [
                "Only use money you won't need yourself in these weeks.",
                "Write down the date and amount, so it's clear the business owes it to you.",
                "Press Test this, then Save as my plan.",
            ],
        }
    return {
        "label": f"Use your {name.lower()}: {money(plan['amount'])}",
        "detail": (
            f"Take it on {take} and pay it back on {repay} ({plan['days']} days): about {cost} in "
            f"interest and fees ({plan['yearly_rate']:g}% a year)."
        ),
        "how_to": [
            f"Check with your bank that the {money(plan['amount'])} is available by {take}.",
            f"Pay it back on {repay}: the forecast checks the repayment doesn't leave you short again.",
            "Press Test this, then Save as my plan.",
        ],
    }


def financing_answer(data: dict) -> str:
    """The chat's answer from the compare_financing tool."""
    line = money(data["low_cash_line"])
    if data["verdict"] == "none":
        return f"You don't need to cover anything: even a bad month stays above your {line} line."
    if data["verdict"] == "structural":
        return (
            f"This doesn't look like a timing gap. A normal week changes your cash by about "
            f"{money(data['normal_week'])} over the next {data['weeks']} weeks, so borrowing would only delay "
            "the problem. Look at your prices and costs first (the suggested fixes on Alerts show what they'd do)."
        )
    short = data["base_short"] or data["worst_short"]
    case = "your base case" if data["base_short"] else "a bad month"
    text = f"It looks like a timing gap: {case} could be about {money(short)} below your {line} line"
    if data.get("recovery"):
        text += f", and it's back above it by {day(data['recovery'])}"
    text += "."
    usable = [o for o in data["options"] if o["usable"]]
    if usable:
        best = usable[0]
        text += (
            f" Of the options you told me about, the cheapest that covers it is {best['label']}: about "
            f"{money(best['cost'])} ({best['yearly_rate']:g}% a year)."
        )
    elif data["options"]:
        text += " None of the options you told me about covers it as it stands."
    else:
        text += " Tell me what you have (a credit line, a card, longer supplier terms) on the Alerts page and I'll compare what each would cost."
    return text + " This isn't financial advice."


def message_text(facts: dict) -> str:
    """A short message the owner can copy and send (the app never sends it)."""
    who = (
        f"This is {facts['owner']} from {facts['business']}"
        if facts.get("owner")
        else f"This is {facts['business']}"
    )
    old, new = _short_date(facts["date"]), _short_date(facts["new_date"])
    if facts["kind"] == "split_payment":
        part = money(facts.get("part", facts["amount"] / 2))
        return (
            f"Hi! {who}. About the {facts['payee']} payment of {money(facts['amount'])} due {old}: could we pay "
            f"it in two parts, {part} on {old} and {part} on {new}? It would really help us this month. Thank you!"
        )
    if facts["kind"] == "move_payment":
        return (
            f"Hi! {who}. Could we move the {facts['payee']} payment of {money(facts['amount'])} from {old} "
            f"to {new}? It would really help us this month. Thank you!"
        )
    return (
        f"Hi! {who}. About {facts['payee']} ({money(facts['amount'])}, due {old}): would it be possible to "
        f"pay a little earlier, by {new}? It would really help us this month. Thank you!"
    )


# ------------------------------------------------------------- names (roadmap 4.2)
# bank wording in front of the payee's name ("TRANSF RECIBIDA CAFE MOLIENDA AZUL")
_BANK_PREFIXES = (
    "transf recibida",
    "transf de",
    "transf a",
    "transf",
    "pago pse",
    "pago recibido",
    "pago",
    "compra",
    "abono",
    "consignacion",
)
# categories whose plain name says more than the bank's wording ("Pago nomina" → "Payroll")
CATEGORY_WORDS = {
    "payroll": "Payroll",
    "owner_pay": "Your own pay",
    "rent": "Rent",
    "utilities": "Utilities",
    "taxes": "Taxes",
    "loan": "Loan payment",
    "bank_fees": "Bank fees",
    "suppliers": "suppliers",
    "equipment": "equipment",
    "sales": "sales",
}


def payee_name(description: str) -> str:
    """'TRANSF RECIBIDA CAFE MOLIENDA AZUL' → 'Cafe Molienda Azul'; a name with nothing left after
    the bank's words ('TRANSF 0045 REF 88213') stays as it is, only in plain capitals."""
    text = " ".join(str(description).split())
    lower = text.lower()
    rest = text
    for prefix in _BANK_PREFIXES:
        if lower.startswith(prefix + " "):
            rest = text[len(prefix) + 1 :]
            break
    if not any(ch.isalpha() for ch in rest.replace("ref", "").replace("REF", "")):
        rest = text
    if rest.isupper() or rest.islower():
        return " ".join(w[:1].upper() + w[1:].lower() for w in rest.split())
    return rest


def payment_name(label: str, category: str | None, from_statement: bool) -> str:
    """How a payment is called in an alert: a payment found in the statement whose category has a
    plain name gets that name (live check, 2026-11-13: "Pago nomina" → "Payroll"); the owner's
    own names stay as they wrote them."""
    if not from_statement:
        return label
    if category in ("payroll", "owner_pay", "rent", "utilities", "taxes", "loan", "bank_fees"):
        return CATEGORY_WORDS[category]
    return payee_name(label)


# ------------------------------------------------------------- things we noticed (roadmap 4.2)
def readable_insight(insight: dict) -> dict:
    """The facts as the words use them: payee names without the bank's wording and a plain
    category name. Numbers are untouched (the guardrail checks against these facts)."""
    facts = dict(insight["facts"])
    for key in ("customer", "payee"):
        if key in facts:
            facts[key] = payee_name(facts[key])
    if "category" in facts:
        facts["category_name"] = CATEGORY_WORDS.get(facts["category"], facts["category"]).lower()
    return {"type": insight["type"], **facts}


INSIGHT_TITLES = {
    "thin_cushion": "Your cash cushion is thin",
    "cost_creeping_up": "Spending on {category} is creeping up",
    "costs_faster_than_sales": "Costs are growing faster than sales",
    "net_flow_shrinking": "Less is left over each month",
    "owner_pay_high": "Your pay takes most of what's left",
    "few_customers": "One customer brings a big share of your money",
    "customers_paying_later": "{customer} is paying later",
    "duplicate_charge": "A charge that looks doubled",
    "unusual_charge": "A charge worth checking",
    "new_recurring_charge": "A new regular payment",
    "sales_slowing": "Sales are slowing",
    "idle_cash": "You have cash to spare",
}


def insight_title(facts: dict) -> str:
    """Code picks the title, like an alert's: the model writes only the body."""
    return INSIGHT_TITLES[facts["type"]].format(
        category=facts.get("category_name", ""), customer=facts.get("customer", "")
    )


def _pct(value: float) -> str:
    return f"{abs(round(value))}%"


def insight_body(f: dict) -> str:
    """1–3 sentences: what we saw and why it matters. Every number comes from the facts."""
    kind = f["type"]
    if kind == "thin_cushion":
        return (
            f"You have {money(f['current_balance'])}, about {f['weeks_covered']:g} weeks of what normally goes "
            f"out ({money(f['weekly_money_out'])} a week). A cushion of two weeks or more gives you room when a "
            "customer pays late or a bill comes early."
        )
    if kind == "cost_creeping_up":
        return (
            f"You spent about {money(f['monthly_now'])} a month on {f['category_name']} over the last three "
            f"months, up from {money(f['monthly_before'])} in the three before ({_pct(f['change_pct'])} more). "
            "Worth checking whether prices went up or something new was added."
        )
    if kind == "costs_faster_than_sales":
        sales = (
            f"sales grew {_pct(f['sales_change_pct'])}"
            if f["sales_change_pct"] > 0
            else (
                f"sales fell {_pct(f['sales_change_pct'])}"
                if f["sales_change_pct"] < 0
                else "sales stayed the same"
            )
        )
        return (
            f"Over the last three months your costs rose {_pct(f['costs_change_pct'])} while {sales}. "
            f"If that keeps up, less is left each month from the {money(f['monthly_sales_now'])} of sales."
        )
    if kind == "net_flow_shrinking":
        now, before = f["monthly_net_now"], f["monthly_net_before"]
        if now < 0:
            first = f"Over the last three months about {money(-now)} more went out than came in each month"
        else:
            first = (
                f"Over the last three months about {money(now)} was left each month after everything went out"
            )
        if before < 0:
            then = f"{money(-before)} more out than in during the three months before"
        else:
            then = f"{money(before)} left each month in the three months before"
        return f"{first}, against {then}. A shrinking margin is easier to fix early."
    if kind == "owner_pay_high":
        left = f["monthly_left_before_pay"]
        if f.get("share_pct") and f["share_pct"] <= 100:
            return (
                f"You take about {money(f['monthly_owner_pay'])} a month, {f['share_pct']}% of the "
                f"{money(left)} the business makes before your pay. That leaves little to build a cushion."
            )
        made = (
            f"made only about {money(left)} a month"
            if left > 0
            else "didn't make money over the last 6 months"
        )
        return (
            f"You take about {money(f['monthly_owner_pay'])} a month, but before your pay the business {made}. "
            "Part of your pay is coming out of the cash you already had."
        )
    if kind == "few_customers":
        return (
            f"{f['customer']} brought {f['share_pct']}% of the money coming in over the last 6 months "
            f"({money(f['amount_6_months'])}). If they paid late or left, you'd feel it quickly."
        )
    if kind == "customers_paying_later":
        return (
            f"{f['customer']} used to pay about every {f['days_between_before']} days; lately it's about every "
            f"{f['days_between_now']} days (last payment {_short_date(f['last_paid'])}). A friendly reminder now can "
            "stop it slipping further."
        )
    if kind == "duplicate_charge":
        return (
            f"{f['payee']} charged {_money2(f['amount'])} twice on {_short_date(f['date'])}. If it was a mistake, you "
            "can ask for the money back."
        )
    if kind == "unusual_charge":
        return (
            f"{f['payee']} charged {_money2(f['amount'])} on {_short_date(f['date'])}: a payee you hadn't paid before, "
            "and bigger than your usual payments. Worth checking it's right."
        )
    if kind == "new_recurring_charge":
        return (
            f"{f['payee']} has charged {_money2(f['amount'])} {f['how_often']} since {_short_date(f['since'])}. If you "
            "don't need it any more, cancelling saves money every time."
        )
    if kind == "sales_slowing":
        return (
            f"Sales averaged {money(f['monthly_sales_now'])} a month over the last three months, "
            f"{_pct(f['change_pct'])} below the {money(f['monthly_sales_before'])} of the three months before."
        )
    if kind == "idle_cash":
        return (
            f"Even in a bad case your balance stays above {money(f['lowest_worst_case'])} for the next "
            f"{f['horizon_weeks']} weeks, more than three months of what goes out "
            f"({money(f['three_months_of_outflows'])}). That money could work harder for you."
        )
    return "Something in your statement is worth a look."


def _money2(value: float) -> str:
    """$4,000 or $39.90: cents only when there are some."""
    return money(value) if float(value).is_integer() else f"${value:,.2f}"


# what could help, per action key from the pattern rules (4.3 shows them and tests the ones it can)
INSIGHT_ACTIONS = {
    "build_buffer": (
        "Build a small cushion",
        "Set a little aside each week until cash covers two weeks.",
        [
            "Pick an amount you won't miss, even $50 a week.",
            "Move it on the same day each week until you reach two weeks of spending.",
        ],
    ),
    "lower_owner_pay_for_a_while": (
        "Take a little less for a while",
        "A smaller pay for a few weeks rebuilds the cushion.",
        [
            "Work out what you need to live on for the next weeks.",
            "Lower the transfer to your own account until the cushion is back.",
        ],
    ),
    "compare_suppliers": (
        "Compare prices",
        "Ask one or two other suppliers for a quote.",
        ["List what you buy most from them.", "Ask two other suppliers for the same list and compare."],
    ),
    "raise_prices_to_cover": (
        "Check your prices",
        "If the cost stays higher, a small price rise covers it.",
        [
            "Start with the items that use this cost the most.",
            "Raise them a little and watch sales for two weeks.",
        ],
    ),
    "review_prices": (
        "Review your prices",
        "See whether your prices kept up with your costs.",
        [
            "Compare what you charge with what each item costs you now.",
            "Raise the ones that no longer leave enough.",
        ],
    ),
    "renegotiate_with_suppliers": (
        "Talk to your suppliers",
        "Ask for a better price or longer terms.",
        [
            "Start with the supplier you pay the most.",
            "Ask for a better price for steady orders, or more days to pay.",
        ],
    ),
    "cut_a_cost": (
        "Trim one cost",
        "Pick one regular payment you could lower or drop.",
        [
            "Look at your regular payments on How we built it.",
            "Pick one to lower or drop, and test it with a what-if.",
        ],
    ),
    "find_another_customer": (
        "Find another customer like them",
        "A second big customer spreads the risk.",
        [
            "Ask your best customer who else could use what you sell.",
            "Offer a first order on the same terms.",
        ],
    ),
    "ask_for_deposits": (
        "Ask for deposits",
        "On big orders, ask for part of the money up front.",
        ["Add a deposit to your next quote, for example a third.", "Start the work once it arrives."],
    ),
    "send_reminder": (
        "Send a friendly reminder",
        "A short message before the next due date.",
        ["Send it a few days before the payment is due.", "Thank them, and say the date you expect it."],
    ),
    "shorten_terms": (
        "Agree on a due date",
        "Put a clear payment date on each invoice.",
        ["Write the due date on every invoice.", "Agree on it with the customer when they order."],
    ),
    "ask_for_refund": (
        "Ask for a refund",
        "Call the payee or your bank with the date and amount.",
        [
            "Find both charges on your statement.",
            "Call the payee, or your bank if they don't answer, and ask for one back.",
        ],
    ),
    "check_the_charge": (
        "Check this charge",
        "Make sure you recognise it; if not, call your bank.",
        ["Look for the receipt or the order.", "If you don't recognise it, call your bank the same day."],
    ),
    "cancel_if_not_needed": (
        "Cancel it if you don't need it",
        "Check what it's for and whether you still use it.",
        [
            "Find out what the charge is for.",
            "If you don't use it, cancel it with them, then test the change.",
        ],
    ),
    "promotion_on_slow_days": (
        "Bring customers back",
        "A small offer on your slowest days.",
        ["Pick your quietest day of the week.", "Try a small offer that day for a month and compare."],
    ),
    "pay_supplier_early_for_discount": (
        "Pay a supplier early",
        "Ask for a discount in exchange.",
        ["Pick a supplier you pay every month.", "Offer to pay early for a small discount."],
    ),
    "buy_inventory_in_bulk": (
        "Buy inventory in bulk",
        "Lock in prices with your main suppliers.",
        ["Ask your main supplier for a bulk price.", "Buy only what you use in the next months."],
    ),
}


def insight_actions(keys: list[str]) -> list[dict]:
    return [
        {
            "key": k,
            "label": INSIGHT_ACTIONS[k][0],
            "detail": INSIGHT_ACTIONS[k][1],
            "how_to": INSIGHT_ACTIONS[k][2],
        }
        for k in keys
        if k in INSIGHT_ACTIONS
    ]


# ------------------------------------------------------------- chart summaries (roadmap 4.2)
def chart_summary(f: dict) -> str:
    """1–3 sentences under a chart: what it shows, what stands out, why it matters."""
    if f["chart"] == "forecast":
        return _forecast_summary(f)
    if f["chart"] == "scenario":
        return _scenario_summary(f)
    if f["chart"] == "money_in_out":
        return _money_in_out_summary(f)
    if f["chart"] == "spending":
        return _spending_summary(f)
    if f["chart"] == "cushion":
        return _cushion_summary(f)
    if f["chart"] == "income_sources":
        return _income_summary(f)
    return "Nothing unusual here."


def _money_in_out_summary(f: dict) -> str:
    first = (
        f"Over the last {f['months']} months about {money(f['average_in'])} came in and "
        f"{money(f['average_out'])} went out in a typical month."
    )
    worst, best = f["worst_month"], f["best_month"]
    if f["months_more_out"] == 0:
        return (
            first
            + f" Every month ended with more coming in than going out; the best was {best['month']} ({money(best['net'])})."
        )
    months = "month" if f["months_more_out"] == 1 else "months"
    return (
        first + f" {f['months_more_out']} {months} ended with more going out than coming in, the hardest "
        f"{worst['month']} ({money(worst['net'])}). The best was {best['month']} ({money(best['net'])})."
    )


def _spending_summary(f: dict) -> str:
    big = f["biggest"]
    text = (
        f"Your biggest cost is {big['category'].lower()}, about {money(big['monthly'])} a month "
        f"({big['share_pct']}% of what goes out)."
    )
    grew = f.get("grew_most")
    if grew:
        return text + (
            f" {grew['category']} grew the most: about {money(grew['monthly_now'])} a month over the last "
            f"three months against {money(grew['monthly_before'])} before."
        )
    return text + " No cost grew much over the last three months."


def _cushion_summary(f: dict) -> str:
    low, high, now = f["lowest"], f["highest"], f["weeks_now"]
    text = f"Today your cash covers about {now:g} weeks of what normally goes out."
    # today against the months' ends: "lowest at the end of Oct (2.1 weeks)" read wrong when today
    # was 1.5 (the café; second comprehensive check)
    if now < low["weeks"]:
        text += f" That's less than at the end of any month here (the lowest was {low['weeks']:g} weeks, {low['month']})."
    elif now > high["weeks"]:
        text += f" That's more than at the end of any month here (the highest was {high['weeks']:g} weeks, {high['month']})."
    else:
        text += (
            f" Over this time it was lowest at the end of {low['month']} ({low['weeks']:g} weeks) and highest "
            f"at the end of {high['month']} ({high['weeks']:g} weeks)."
        )
    if f["weeks_now"] < f["target_weeks"]:
        text += " Two weeks or more gives you room when a payment comes in late."
    return text


_GROUPS = ("Card, cash and app sales", "Other money in")


def _income_summary(f: dict) -> str:
    top = f["top"]
    text = (
        f"Over the last {f['months']} months {money(f['total'])} came in, and the biggest part came from "
        f"{top['source'].lower() if top['source'][:1].isupper() and top['source'] in _GROUPS else top['source']} "
        f"({top['share_pct']}%)."
    )
    if top["many_customers"]:
        return text + " Money from many customers spreads the risk."
    if top["share_pct"] >= 25 and top["source"] not in _GROUPS:  # a group of payers isn't one customer
        return text + " Leaning on one customer this much means a late payment from them would hurt."
    return text


def _forecast_summary(f: dict) -> str:
    line = money(f["low_cash_line"])
    parts = []
    if f.get("balance_weeks_ago") is not None:
        then, now = f["balance_weeks_ago"], f["balance_today"]
        way = "rose" if now > then else "fell" if now < then else "stayed"
        parts.append(f"Your cash {way} from {money(then)} to {money(now)} over the last {f['weeks']} weeks.")
    low = f"The forecast's lowest point is about {money(f['lowest_base_case'])} around {_short_date(f['lowest_date'])}"
    pay = f.get("payment_before_lowest")
    if pay:
        low += f", after {pay['label']} ({money(pay['amount'])})"
    parts.append(low + ".")
    verdict = {
        "safe": f"Even a bad month stays above your {line} line",
        "watch": (
            f"The base case stays above your {line} line, but a bad month could dip to "
            f"{money(f['lowest_worst_case'])}"
        ),
        "act_now": f"That is below your {line} line, so it's worth acting before then",
    }[f["risk_level"]]
    end = f["end_base_case"]
    if end - f["lowest_base_case"] <= max(1.0, 0.01 * abs(f["lowest_base_case"])):
        parts.append(f"{verdict}, and it's still there at the end of the {f['weeks']} weeks.")
    else:
        parts.append(f"{verdict}; by the end it's back near {money(end)}.")
    return " ".join(parts)


def _scenario_summary(f: dict) -> str:
    base, scen, line = f["baseline"], f["scenario"], money(f["low_cash_line"])
    first = (
        f"With this {f.get('what', 'change')} the lowest point is about {money(scen['lowest_base_case'])} around "
        f"{_short_date(scen['lowest_date'])}, against {money(base['lowest_base_case'])} without it."
    )
    if scen["lowest_base_case"] < f["low_cash_line"]:
        if base["lowest_base_case"] < f["low_cash_line"]:
            return first + f" That is still below your {line} line."
        return first + f" That takes you below your {line} line."
    if scen["lowest_worst_case"] < f["low_cash_line"]:
        return first + (
            f" The base case stays above your {line} line, but a bad month could dip to "
            f"{money(scen['lowest_worst_case'])}."
        )
    return first + f" Even a bad month stays above your {line} line."


def cancel_words(name: str, amount: float, how_often: str) -> dict:
    """A regular charge the owner may not need any more (roadmap 4.3)."""
    return {
        "label": f"Cancel {name}",
        "detail": f"It's {_money2(amount)} {how_often}; cancelling takes it out of the forecast.",
        "how_to": [
            "Find out what the charge is for.",
            "If you don't use it, cancel it with them.",
            "Then press Save as my plan so the forecast leaves it out.",
        ],
    }


def insights_answer(data: dict) -> str:
    """The chat's answer about things we noticed, from the get_insights tool (roadmap 4.3)."""
    found = data["insights"]
    if not found:
        return "Nothing stands out in your statement right now: no costs creeping up, no doubled charges."
    first = found[0]
    text = f"Here's what stands out. {first['title']}: {first['body']}"
    if len(found) > 1:
        others = "; ".join(i["title"] for i in found[1:3])
        text += f" Also worth a look: {others}."
    return text + " The Insights page has the details and what could help."


def suggestions_answer(data: dict) -> str:
    """The chat's answer about what would help, from the get_suggestions tool (roadmap R.3b). When
    the most likely case stays above the line ("watch"), a suggestion's effect is on a bad month."""
    short = data.get("short_by")
    when = _short_date(data["lowest_date"]) if data.get("lowest_date") else ""
    text = (
        f"You're about {money(short)} short of your {money(data['low_cash_line'])} line around {when}."
        if short
        else ""
    )
    found = data["suggestions"]
    if not found:
        none = (
            "Nothing needs fixing in the next 8 weeks."
            if not short
            else " I have no tested suggestion for it."
        )
        return (text + none).strip()

    def effect(s: dict) -> str:
        if short or s["lowest_after"] != s["lowest_before"]:
            return f"lowest point {money(s['lowest_before'])} → {money(s['lowest_after'])}"
        return f"a bad month's lowest point {money(s['worst_before'])} → {money(s['worst_after'])}"

    first = found[0]
    text += f" What would help most: {first['label'][:1].lower()}{first['label'][1:]} ({effect(first)})."
    if len(found) > 1:
        second = found[1]
        text += f" Next: {second['label'][:1].lower()}{second['label'][1:]} ({effect(second)})."
    if data.get("still_short_after_best"):
        text += (
            f" Even after the best one you'd still be about {money(data['still_short_after_best'])} short."
        )
    return text.strip() + " Open them on the Suggestions tab to change one or save it."
