"""Onboarding questions (roadmap 2.7): detect first, then ask.

After the upload the app already knows a lot (recurring payments, categories, transfers between the
owner's own accounts). It asks only what the statement can't show, at most about ten questions,
each saying why it matters, all skippable, and it remembers where the owner left off. Answers go
through the same App Core methods the rest of the app uses (payee rules, busy months, plan items).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from aheadly.ai.categorizer import plain

MAX_QUESTIONS = 10
MAX_MYSTERIES = 5
# money sent to a savings or personal account in someone's name: often the owner paying themselves
OWN_ACCOUNT = re.compile(r"\b(cta|cuenta)\b.*\bahorros?\b|\bsavings\b|\bpersonal\b|\bowner\b")
# words in a company's name that aren't a person's (DECISIONS #62: a transfer to someone who shares
# the account holder's surname is asked about as the owner's pay)
COMPANY_WORDS = {
    "serv", "servicios", "sociedad", "anonima", "comercial", "comercializadora", "inversiones", "grupo",
    "distribuidora", "distrib", "empresa", "compania", "corporacion", "corp", "ltda", "limitada", "industrias",
    "internacional", "panama", "colombia", "mexico", "centro", "taller", "tienda", "almacen", "store", "group",
    "company", "services", "holdings", "trading", "the", "and", "del", "los", "las",
}  # fmt: skip


TRANSFER_WORDS = re.compile(
    r"\b(ach|transf|transferencia|transfer|enviado|envio|wire|zelle|yappy a|pago a)\b"
)


def owner_name_words(*names: str) -> set[str]:
    """The words of the account holder's, owner's and business's names that may be a person's name
    (a family business is often named after the owner)."""
    words = set()
    for name in names:
        words |= {
            w for w in re.split(r"[^a-z]+", plain(name or "")) if len(w) >= 4 and w not in COMPANY_WORDS
        }
    return words


def may_be_owner_pay(description: str, owner_words: set[str]) -> bool:
    """Money sent to a savings account in a person's name, or to someone whose last name is the
    holder's or the owner's ("ACH ENVIADO BANISTMO EDWIN SAMANIEGO" for "SERV DE … SAMANIEGO S A")."""
    text = plain(description)
    if OWN_ACCOUNT.search(text):
        return True
    words = [w for w in re.split(r"[^a-z]+", text) if w]
    sent = TRANSFER_WORDS.search(text) is not None  # money sent to someone, not a card purchase
    return sent and bool(words) and words[-1] in owner_words


WHY = {
    "business": "So we know what's normal for your kind of business before we point anything out.",
    "seasons": (
        "The forecast learns from your last few months. If December or January is very different, "
        "it needs to know."
    ),
    "owner_pay": (
        "Your own pay is the one cost you can change yourself when cash is tight, so we treat it apart "
        "from the business's costs."
    ),
    "mystery": "So your spending by category adds up, and a payment we can't name doesn't hide a problem.",
    "coming_up": "Your statement only shows the past. Big payments you already know about change the forecast.",
    "anything_else": (
        "Things only you know: what can't change (your pay, your prices, a supplier who never moves a date) "
        "and anything else about the business. We use it for the suggestions and the chat."
    ),
}


@dataclass(frozen=True)
class Question:
    id: str
    kind: str  # business | seasons | owner_pay | mystery | coming_up | anything_else
    title: str
    why: str
    payee: str | None = None
    amount: float | None = None  # money out is negative
    detail: str = ""  # how often / how much, in plain words
    suggestion: str | None = None  # a category the model suggests (mystery questions)
    reason: str = ""
    extra: dict = field(default_factory=dict)


MONEY_IN_KINDS = {"sales", "other_income"}
EITHER_WAY = {"loan", "other", "transfer_internal", "card_payment"}


def fits_direction(category: str, amount: float) -> bool:
    """A guess for money going out can't be a kind of income, and the other way round."""
    if category in EITHER_WAY:
        return True
    return (category in MONEY_IN_KINDS) == (amount > 0)


def build(
    profile: dict,
    payees: list[dict],
    suggestions: dict[str, tuple[str, str]],
    how_often: dict[str, str],
    owner_words: set[str] | frozenset = frozenset(),
) -> list[Question]:
    """All questions for this business, in the order they're asked (answered ones included; the
    caller leaves out what's done). `payees`: lines still in "other" over the last three months
    ({description, count, total}), biggest first. `suggestions`: payee → (category, reason).
    `how_often`: payee key → "weekly (Fridays)" for payees found to repeat."""
    questions = [
        Question(
            "business",
            "business",
            "What does your business do, and how do your customers pay you?",
            WHY["business"],
        ),
        Question("seasons", "seasons", "Which months are usually busy or slow?", WHY["seasons"]),
    ]
    owner_pay = [p for p in payees if p["total"] < 0 and may_be_owner_pay(p["description"], owner_words)]
    for p in owner_pay[:2]:
        often = how_often.get(plain(p["description"]))
        questions.append(
            Question(
                f"owner_pay:{plain(p['description'])}",
                "owner_pay",
                f"Is {p['description']} your own pay?",
                WHY["owner_pay"],
                payee=p["description"],
                amount=p["total"],
                detail=_detail(p, often),
            )
        )
    shown = {q.payee for q in questions}
    mysteries = [p for p in payees if p["description"] not in shown]
    # answered payees leave the list and the next one moved up, so the count went up after an
    # answer (10 → 14 in practice run 2, issue 43): the ones already answered use up places
    still_listed = {f"mystery:{plain(p['description'])}" for p in mysteries}
    answered = {q for q in profile.get("onboarding_done", []) if q.startswith("mystery:")} - still_listed
    for p in mysteries[: max(0, MAX_MYSTERIES - len(answered))]:
        key = plain(p["description"])
        category, reason = suggestions.get(p["description"], (None, ""))
        if category and not fits_direction(category, p["total"]):
            category, reason = None, ""  # roadmap R.1: the AI called a payment going out "Other income"
        questions.append(
            Question(
                f"mystery:{key}",
                "mystery",
                f"What is {p['description']}?",
                WHY["mystery"],
                payee=p["description"],
                amount=p["total"],
                detail=_detail(p, how_often.get(key)),
                suggestion=category,
                reason=reason,
            )
        )
    questions.append(
        Question("coming_up", "coming_up", "Anything big coming up in the next two months?", WHY["coming_up"])
    )
    # roadmap R.3c: the free-text question planned in 2.7, always the last one
    anything_else = Question(
        "anything_else", "anything_else", "Is there anything else we should know?", WHY["anything_else"]
    )
    return questions[: MAX_QUESTIONS - 1] + [anything_else]


def _detail(payee: dict, how_often: str | None) -> str:
    total = abs(payee["total"])
    times = payee["count"]
    where = "out" if payee["total"] < 0 else "in"
    if how_often:
        each = total / times if times else total
        return f"About ${each:,.0f} {how_often}, money {where}."
    return f"{times} time{'s' if times != 1 else ''} in the last 3 months, ${total:,.0f} in total, money {where}."
