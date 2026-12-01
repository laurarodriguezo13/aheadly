"""What the second comprehensive check found (2026-11-18), on the six test businesses and ClimaSam."""

from datetime import date

from aheadly.ai import recurring, templates
from aheadly.core import alert_rules
from aheadly.core.areas.understanding import _chance_pair
from tests.test_businesses import import_business


def test_a_tax_the_owner_listed_is_never_moved_or_split():
    """The costume shop's "VAT (IVA, bimonthly)" (a known payment, no category) was offered to split."""
    shop = import_business("disfraces-la-fantasia", with_one_offs=True)
    labels = [s["action"]["label"] for s in shop.all_suggestions()]
    assert labels and not [label for label in labels if "VAT" in label]


def test_a_shortfall_alert_is_never_low():
    """The café's shortfall 8 weeks out said LOW next to the dashboard's "act now"."""
    assert alert_rules.severity_for(8, 942) == "medium"
    cafe = import_business("cafe-la-tertulia", with_one_offs=True)
    shortfall = next(a for a in cafe.get_alerts() if a.type == "shortfall")
    assert shortfall.severity == "medium"


def test_the_cushion_summary_when_today_is_outside_the_months():
    base = {"chart": "cushion", "target_weeks": 2}
    low, high = {"month": "Oct 2026", "weeks": 2.1}, {"month": "May 2026", "weeks": 4.5}
    text = templates.chart_summary({**base, "weeks_now": 1.5, "lowest": low, "highest": high})
    assert "less than at the end of any month" in text and "lowest at the end" not in text
    text = templates.chart_summary({**base, "weeks_now": 24.1, "lowest": low, "highest": high})
    assert "more than at the end of any month" in text


def test_a_group_of_payers_is_not_one_customer():
    """The studio: "the biggest part came from other money in (43%). Leaning on one customer…"."""
    facts = {
        "chart": "income_sources",
        "months": 6,
        "total": 72735,
        "top": {"source": "Other money in", "share_pct": 43, "many_customers": False},
    }
    assert "one customer" not in templates.chart_summary(facts)


def test_safe_pay_says_how_often_once():
    data = {
        "safe_to_spend_now": 0,
        "low_cash_line": 2000,
        "lowest_worst_case": -1793,
        "owner_pay": {
            "payment": "Your own pay",
            "how_often": "weekly (Fridays)",
            "safe_per_payment": 0,
            "now_per_payment": 690,
        },
    }
    text = templates.answer_from_tool("safe_to_spend", data)
    assert "For your own pay (weekly (Fridays))" in text and "Your own pay," not in text


def test_small_weekly_payees_are_not_offered():
    hardware = import_business("ferreteria-don-perno", with_one_offs=True)
    assert [p["label"] for p in hardware.weekly_payees()] == ["Pago pse distribuidora ferretera del oriente"]


def test_two_small_payments_six_months_apart_are_chance():
    """ClimaSam's customers who paid by Yappy twice in a year filled Behind the forecast."""
    found = recurring.Recurring(
        "yappy de juan", "Yappy de juan", "in", "sales", "twice a year", [], [date(2027, 2, 26)], 50.0,
        False, 2, date(2026, 8, 26),
    )  # fmt: skip
    flows = {"money_in": 100_000.0, "money_out": 95_000.0}
    assert _chance_pair(found, flows)
    found.amount = 2884.0  # the bakery's payroll bonus, twice a year: kept
    assert not _chance_pair(found, flows)
