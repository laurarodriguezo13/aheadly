"""Polish before the handover (2026-12-01, DECISIONS #68).

- The café's alert, written by Gemini on the live site, said payments "could bounce or put you into
  overdraft" while its lowest balance stayed at $365: words about going below zero now need a balance
  below zero, or the app's own wording is used.
- Issue 43: answering a payee question let the next payee move up into the list, so the number of
  questions left went up after an answer.
"""

import json

from aheadly.ai.insight_translator import InsightTranslator
from aheadly.ai.llm_client import LLMReply
from aheadly.core import onboarding

ABOVE_ZERO = {
    "type": "shortfall",
    "current_balance": 3568,
    "low_cash_line": 1500,
    "lowest_balance": 365,
    "lowest_date": "2027-01-05",
    "first_below_line_date": "2026-12-15",
    "weeks_ahead": 8,
    "chance_below_line_pct": 98,
    "top_outflows": [{"label": "Rent", "amount": 1290, "date": "2027-01-04"}],
    "expected_inflows_before": 0,
}


class _Model:
    name = "fake"

    def __init__(self, body: str):
        self.body = body

    def chat(self, messages, tools=None):
        return LLMReply(content=json.dumps({"body": self.body}))


def _body(model_body: str, facts: dict) -> str:
    return InsightTranslator(_Model(model_body), tools=None).write_alert(facts).body


def test_no_overdraft_words_while_the_balance_stays_above_zero():
    said = (
        "Payments due the week of Dec 15 could bounce or put you into overdraft; your balance dips to $365."
    )
    body = _body(said, ABOVE_ZERO)
    assert body != said
    assert "overdraft" not in body.lower() and "bounce" not in body.lower()


def test_overdraft_words_are_fine_below_zero():
    facts = {**ABOVE_ZERO, "lowest_balance": -748}
    said = "Payments due that week could bounce or put you into overdraft; your balance dips to -$748."
    assert _body(said, facts) == said


def test_plain_words_above_zero_are_kept():
    said = "Rent of $1,290 lands close to payroll, so your balance dips to $365 by Jan 5."
    assert _body(said, ABOVE_ZERO) == said


def _payees(names):
    return [{"description": n, "count": 3, "total": -500.0 - i} for i, n in enumerate(names)]


def _mystery_ids(questions):
    return [q.id for q in questions if q.kind == "mystery"]


def test_answering_a_payee_question_does_not_bring_in_a_new_one():
    names = [f"PAGO PROVEEDOR {c}" for c in "ABCDEFG"]
    first = onboarding.build({}, _payees(names), {}, {})
    asked = _mystery_ids(first)
    assert len(asked) == onboarding.MAX_MYSTERIES
    # the owner names the first payee: it leaves "other", so it's no longer in the payee list
    profile = {"onboarding_done": [asked[0]]}
    again = onboarding.build(profile, _payees(names[1:]), {}, {})
    left = [q for q in _mystery_ids(again) if q not in profile["onboarding_done"]]
    assert left == asked[1:]


def test_a_skipped_payee_keeps_its_place():
    names = [f"PAGO PROVEEDOR {c}" for c in "ABCDEFG"]
    asked = _mystery_ids(onboarding.build({}, _payees(names), {}, {}))
    # skipped: still in "other", so still in the list, and it uses no extra place
    again = onboarding.build({"onboarding_done": [asked[0]]}, _payees(names), {}, {})
    assert _mystery_ids(again) == asked
