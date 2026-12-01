"""Write the three UML diagrams in docs/ (component, use case, activity) as built on 2026-12-01.

Same look as the Milestone 1 diagrams (Inter, purple #7B4DFF on navy #13134A, dashed layer boxes).
Run:  uv run python -m scripts.make_diagrams            # SVGs only
      uv run python -m scripts.make_diagrams --png      # also PNGs at 2x (needs playwright + chromium)
"""

from __future__ import annotations

import sys
from pathlib import Path

DOCS = Path(__file__).resolve().parents[1] / "docs"

STYLE = (
    "<style>text{font-family:Inter,'Helvetica Neue',Arial,sans-serif}</style>\n<defs>\n"
    ' <marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
    'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#5a5e8c"/></marker>\n'
    ' <linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7b4dff"/>'
    '<stop offset="1" stop-color="#1e9bff"/></linearGradient>\n'
    ' <filter id="sh" x="-20%" y="-30%" width="140%" height="170%"><feDropShadow dx="0" dy="6" '
    'stdDeviation="8" flood-color="#5a3fd0" flood-opacity=".13"/></filter>\n</defs>\n'
)
NAVY, GREY, PURPLE = "#13134a", "#3b3f6b", "#7b4dff"


def svg(width: int, height: int, body: str) -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
        f'xmlns="http://www.w3.org/2000/svg">{STYLE}{body}</svg>\n'
    )


def esc(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def zone(x, y, w, h, title, fill, stroke, title_y=52) -> str:
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="26" fill="{fill}" stroke="{stroke}" '
        f'stroke-width="2" stroke-dasharray="9 8"/><text x="{x + w / 2}" y="{y + title_y}" '
        f'text-anchor="middle" font-size="30" font-weight="800" fill="{NAVY}" letter-spacing="-.5">'
        f"{esc(title)}</text>\n"
    )


def card(x, y, w, h, title, lines, title_size=29, line_size=20) -> str:
    out = (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" fill="#fff" stroke="#e1d9fc" '
        f'stroke-width="2" filter="url(#sh)"/><rect x="{x}" y="{y + 22}" width="6" height="{h - 44}" '
        f'rx="3" fill="url(#g)"/>'
    )
    out += (
        f'<text x="{x + 30}" y="{y + 48}" font-size="{title_size}" font-weight="700" fill="{NAVY}">'
        f"{esc(title)}</text>"
    )
    for i, line in enumerate(lines):
        out += (
            f'<text x="{x + 30}" y="{y + 84 + i * (line_size + 8)}" font-size="{line_size}" '
            f'fill="{GREY}">{esc(line)}</text>'
        )
    return out + "\n"


def arrow(points, label="", lx=None, ly=None, both=False, anchor="middle", dashed=False) -> str:
    d = "M" + " L".join(f"{x} {y}" for x, y in points)
    extra = ' marker-start="url(#ar)"' if both else ""
    dash = ' stroke-dasharray="8 7"' if dashed else ""
    out = (
        f'<path d="{d}" fill="none" stroke="#5a5e8c" stroke-width="2.6" stroke-linejoin="round" '
        f'marker-end="url(#ar)"{extra}{dash}/>'
    )
    if label:
        out += (
            f'<text x="{lx}" y="{ly}" text-anchor="{anchor}" font-size="21" font-weight="600" '
            f'fill="{PURPLE}">{esc(label)}</text>'
        )
    return out + "\n"


# ----------------------------------------------------------------------------- component diagram
def component_diagram() -> str:
    b = ""
    b += zone(30, 30, 620, 830, "Application Layer", "#f2edff", "#c9b8ff")
    b += zone(700, 30, 520, 830, "AI Layer", "#e9f4ff", "#a9d3ff")
    b += zone(1270, 30, 700, 500, "Data Layer", "#e5f7f4", "#9be0d7")
    b += zone(1270, 560, 700, 300, "External Service", "#f6f2fb", "#d8cdf0")

    b += card(
        70,
        120,
        540,
        150,
        "Streamlit UI",
        ["4 sidebar groups, 14 pages (app.py, aheadly/ui)", "every word the owner reads is in copy.py"],
    )
    b += card(
        70,
        360,
        540,
        190,
        "App Core",
        [
            "the only thing the pages call",
            "daily check · dashboard · alerts · chat · what-ifs",
            "areas/: files, statement, questions, behind the forecast,",
            "insights, suggestions, chat facts (one mixin each)",
        ],
    )
    b += card(
        70,
        640,
        540,
        170,
        "Rules (plain code)",
        [
            "alert_rules · pattern_rules · actions (tested fixes)",
            "safe · stress · financing · onboarding · transfers",
            "every number comes from here, never from the AI",
        ],
    )
    b += arrow([(340, 270), (340, 360)], "asks for everything it shows", 356, 322, anchor="start")
    b += arrow([(340, 550), (340, 640)], "uses", 356, 602, anchor="start")

    b += card(
        740,
        120,
        440,
        190,
        "Forecast Engine",
        [
            "Prophet: weekly rhythm, holidays, flat trend",
            "500 sampled paths → worst / base / best case",
            "seasonal-naive fallback · recurring · scenarios",
            "categorizer (rules), confidence",
        ],
    )
    b += card(
        740,
        480,
        440,
        230,
        "Insight Translator",
        [
            "function calling over 11 tools",
            "guardrails: every number is checked against",
            "the facts; one retry, then a template answer",
            "templates answer when no AI (LLM_PROVIDER=stub)",
            "employee names and salaries never sent",
        ],
    )
    b += arrow([(610, 390), (670, 390), (670, 215), (740, 215)], "Run Forecast", 700, 120)
    b += arrow([(610, 500), (670, 500), (670, 595), (740, 595)], "Explain Results", 700, 740, both=True)
    b += f'<text x="700" y="766" text-anchor="middle" font-size="18" fill="{GREY}">(tools read App Core)</text>\n'

    b += card(
        1310,
        120,
        620,
        170,
        "Repository",
        [
            "the only module that speaks SQL · SQLite held in memory",
            "one database per visitor, nothing written to disk",
            "schema.sql + numbered MIGRATIONS (upgrades itself)",
        ],
    )
    b += card(
        1310,
        330,
        620,
        180,
        "File connectors · examples · .aheadly file",
        [
            "bank statements (CSV / Excel, Latin American formats)",
            "the owner's own files · 6 example businesses",
            ".aheadly file: download / load my data (checked before it is loaded)",
        ],
        title_size=26,
    )
    b += arrow([(610, 440), (1240, 440), (1240, 205), (1310, 205)], "Read / Write data", 960, 430)
    b += arrow([(1620, 330), (1620, 290)], "rows", 1636, 318, anchor="start")

    b += card(
        1310,
        640,
        620,
        180,
        "LLM API «external»",
        [
            "Gemini through Google's OpenAI-compatible endpoint (default;",
            "free tier for the class demo) · Claude via the Anthropic SDK (optional)",
            "receives the question and the tools' numbers, never the files",
        ],
    )
    b += arrow([(1180, 595), (1240, 595), (1240, 730), (1310, 730)], "Generate Text", 1298, 768, anchor="end")
    b += f'<text x="1298" y="792" text-anchor="end" font-size="18" fill="{GREY}">(words only)</text>\n'

    # changes since Milestone I
    b += (
        '<rect x="30" y="890" width="1940" height="240" rx="22" fill="#fff" stroke="#c9b8ff" stroke-width="2"/>'
        f'<text x="60" y="934" font-size="26" font-weight="800" fill="{NAVY}">Changes since the Milestone 1 diagram (Nov 10 → Dec 1, 2026)</text>'
    )
    changes = [
        "• Bank feeds (Plaid, QuickBooks) are gone: owners upload statements and their own files; the scaffolds were removed (DECISIONS #17, #69).",
        "• The database lives in memory, one per visitor, nothing kept after the visit; Download / Load my data is the way back (DECISIONS #17, #53).",
        '• App Core grew from "alert logic" into the daily check plus rules for tested fixes, safe to spend, stress tests, financing and insights, split into areas/ (DECISIONS #66).',
        "• The Insight Translator went from 6 tools to 11, with a number guardrail and templates that answer when no AI is connected (DECISIONS #7, #8).",
        "• The UI went from 6 pages to 4 sidebar groups with 14 pages (DECISIONS #48); Gemini is called through Google's OpenAI-compatible endpoint, Claude is optional.",
    ]
    for i, line in enumerate(changes):
        b += f'<text x="60" y="{972 + i * 32}" font-size="20" fill="{GREY}">{esc(line)}</text>'
    return svg(2000, 1150, b)


# ----------------------------------------------------------------------------- use case diagram
def ellipse(cx, cy, w, h, lines) -> str:
    out = (
        f'<ellipse cx="{cx}" cy="{cy}" rx="{w / 2}" ry="{h / 2}" fill="#fff" stroke="{PURPLE}" '
        f'stroke-width="2.6" filter="url(#sh)"/>'
    )
    n = len(lines)
    for i, line in enumerate(lines):
        y = cy + 8 + (i - (n - 1) / 2) * 26
        out += (
            f'<text x="{cx}" y="{y}" text-anchor="middle" font-size="{22 if i == 0 else 18}" '
            f'font-weight="{700 if i == 0 else 400}" fill="{NAVY if i == 0 else GREY}">{esc(line)}</text>'
        )
    return out + "\n"


def actor(x, y, label, sub="") -> str:
    out = (
        f'<circle cx="{x}" cy="{y - 70}" r="26" fill="#fff" stroke="{PURPLE}" stroke-width="3.2"/>'
        f'<path d="M{x} {y - 44} L{x} {y + 30} M{x - 40} {y - 10} L{x + 40} {y - 10} '
        f'M{x} {y + 30} L{x - 34} {y + 90} M{x} {y + 30} L{x + 34} {y + 90}" fill="none" '
        f'stroke="{PURPLE}" stroke-width="3.2" stroke-linecap="round"/>'
        f'<text x="{x}" y="{y + 130}" text-anchor="middle" font-size="26" font-weight="700" fill="{NAVY}">{esc(label)}</text>'
    )
    if sub:
        out += (
            f'<text x="{x}" y="{y + 160}" text-anchor="middle" font-size="19" fill="{GREY}">{esc(sub)}</text>'
        )
    return out + "\n"


def use_case_diagram() -> str:
    b = ""
    b += (
        '<rect x="420" y="60" width="1180" height="1150" rx="40" fill="#faf8ff" stroke="#cdbfff" '
        'stroke-width="3" stroke-dasharray="12 10"/>'
        f'<text x="1010" y="130" text-anchor="middle" font-size="46" font-weight="800" fill="{PURPLE}" letter-spacing="-1">Aheadly</text>\n'
    )
    groups = [
        (
            "Dashboard",
            170,
            [["Overview"], ["Early-warning alerts", "with tested fixes"], ["Insights", "things we noticed"]],
        ),
        (
            "Ask Aheadly",
            400,
            [
                ["Ask about my numbers", "chat, 11 tools"],
                ["Test a what-if"],
                ["Suggestions", "open · change · not for me"],
                ["Bad surprises", "stress tests"],
                ["Financing", "cover a gap · test a loan"],
            ],
        ),
        (
            "Your business",
            700,
            [
                ["Connect accounts", "upload or try an example"],
                ["Questions", "what the statement can't show"],
                ["Behind the forecast", "every payment it counts on"],
                ["What you told us"],
            ],
        ),
        ("Settings", 1000, [["Settings", "download / load my data"], ["Privacy", "delete my data now"]]),
    ]
    actor_x, actor_y = 200, 640
    ai_x, ai_y = 1810, 420
    for title, y, cases in groups:
        rows = [cases[i : i + 3] for i in range(0, len(cases), 3)]
        h = 70 + len(rows) * 110
        b += (
            f'<rect x="470" y="{y}" width="1080" height="{h}" rx="24" fill="#f2edff" stroke="#c9b8ff" stroke-width="2"/>'
            f'<text x="500" y="{y + 40}" font-size="24" font-weight="800" fill="{NAVY}">{esc(title)}</text>\n'
        )
        for r, row in enumerate(rows):
            for c, lines in enumerate(row):
                b += ellipse(680 + c * 340, y + 110 + r * 110, 320, 86, lines)
        b += f'<line x1="{actor_x + 70}" y1="{actor_y - 10}" x2="470" y2="{y + h / 2}" stroke="#5a5e8c" stroke-width="3"/>\n'
    b += actor(actor_x, actor_y, "Business owner", "decides alone")
    # the AI provider: a secondary, optional actor
    for y in (255, 510):
        b += f'<line x1="1550" y1="{y}" x2="{ai_x - 50}" y2="{ai_y}" stroke="#5a5e8c" stroke-width="3" stroke-dasharray="10 8"/>\n'
    b += actor(ai_x, ai_y, "AI provider", "«external, optional»")
    b += (
        f'<text x="{ai_x}" y="{ai_y + 190}" text-anchor="middle" font-size="18" fill="{GREY}">writes the words of alerts,</text>'
        f'<text x="{ai_x}" y="{ai_y + 214}" text-anchor="middle" font-size="18" fill="{GREY}">insights and chat answers;</text>'
        f'<text x="{ai_x}" y="{ai_y + 238}" text-anchor="middle" font-size="18" fill="{GREY}">every number is the app\'s</text>\n'
    )
    b += (
        f'<text x="1010" y="1250" text-anchor="middle" font-size="20" fill="{GREY}">'
        "Every visitor starts with an empty app; the Milestone 1 use cases (connect, early warning, ask, what-if) are now sub-tabs of the four groups.</text>\n"
    )
    return svg(2000, 1280, b)


# ----------------------------------------------------------------------------- activity diagram
def activity_diagram() -> str:
    lanes = [
        ("Business owner", "#f2edff", "#7b4dff"),
        ("App (code)", "#e9f4ff", "#1e9bff"),
        ("AI (words)", "#e5f7f4", "#2cc4b8"),
    ]
    lane_h, top, left, gap = 180, 27, 15, 16
    b = ""
    for i, (name, fill, tint) in enumerate(lanes):
        y = top + i * (lane_h + gap)
        b += (
            f'<rect x="{left}" y="{y}" width="1970" height="{lane_h}" rx="22" fill="{fill}"/>'
            f'<rect x="{left}" y="{y}" width="160" height="{lane_h}" rx="22" fill="{tint}" opacity=".13"/>'
            f'<text x="96" y="{y + lane_h / 2 + 8}" text-anchor="middle" font-size="23" font-weight="700" fill="{NAVY}">{esc(name)}</text>\n'
        )
    cols = [330 + i * 214 for i in range(8)]  # node centre x
    w, h = 196, 92

    def lane_y(l):
        return top + l * (lane_h + gap) + lane_h / 2

    nodes = {
        1: (0, 0, ["Upload statements", "or try an example"]),
        2: (0, 1, ["Read the files:", "categories, recurring"]),
        3: (1, 0, ["Answer the", "questions"]),
        4: (1, 1, ["Forecast: Prophet,", "500 paths"]),
        5: (2, 1, ["Alert rules +", "tested fixes"]),
        6: (2, 2, ["Write the words", "(alert, insights)"]),
        7: (3, 1, ["Guardrail: every", "number checked"]),
        8: (3, 0, ["See dashboard", "and alert"]),
        9: (4, 0, ["Ask: what if I", "move the oven?"]),
        10: (4, 2, ["Pick a tool", "(11 available)"]),
        11: (5, 1, ["Run the what-if", "(code)"]),
        12: (5, 2, ["Write the", "answer"]),
        13: (6, 1, ["Guardrail; template", "if a number is off"]),
        14: (6, 0, ["Save as my plan"]),
        15: (7, 1, ["Re-forecast;", "alert resolves"]),
        16: (7, 0, ["Download", "my data"]),
    }
    box = {}
    for k, (c, l, lines) in nodes.items():
        cx, cy = cols[c], lane_y(l)
        box[k] = (cx, cy)
        b += (
            f'<rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="16" fill="#fff" '
            f'stroke="#e1d9fc" stroke-width="2" filter="url(#sh)"/>'
        )
        for i, line in enumerate(lines):
            y = cy + 7 + (i - (len(lines) - 1) / 2) * 24
            b += f'<text x="{cx}" y="{y}" text-anchor="middle" font-size="19" font-weight="{700 if i == 0 else 500}" fill="{NAVY}">{esc(line)}</text>'
        b += "\n"
    edges = [
        (1, 2),
        (2, 3),
        (3, 4),
        (4, 5),
        (5, 6),
        (6, 7),
        (7, 8),
        (8, 9),
        (9, 10),
        (10, 11),
        (11, 12),
        (12, 13),
        (13, 14),
        (14, 15),
        (15, 16),
    ]
    for a, c in edges:
        (ax, ay), (cx, cy) = box[a], box[c]
        if ax == cx:  # same column: vertical
            sy, ey = (ay + h / 2, cy - h / 2) if cy > ay else (ay - h / 2, cy + h / 2)
            b += arrow([(ax, sy), (cx, ey)])
        elif ay == cy:  # same lane: horizontal
            b += arrow([(ax + w / 2, ay), (cx - w / 2, cy)])
        else:  # different lane and column: out of the source, along the lane boundary, into the target
            down = cy > ay
            sy = ay + h / 2 if down else ay - h / 2
            ey = cy - h / 2 if down else cy + h / 2
            boundary = (sy + lane_h / 2 - h / 2 + gap / 2) if down else (sy - lane_h / 2 + h / 2 - gap / 2)
            b += arrow([(ax, sy), (ax, boundary), (cx, boundary), (cx, ey)])
    # start and end markers
    sx, sy = box[1]
    b += f'<circle cx="{sx - w / 2 - 34}" cy="{sy}" r="12" fill="{PURPLE}"/>'
    b += arrow([(sx - w / 2 - 22, sy), (sx - w / 2, sy)])
    ex, ey = box[16]
    b += (
        f'<circle cx="{ex + w / 2 + 40}" cy="{ey}" r="15" fill="#fff" stroke="{PURPLE}" stroke-width="3"/>'
        f'<circle cx="{ex + w / 2 + 40}" cy="{ey}" r="8" fill="{PURPLE}"/>'
    )
    b += arrow([(ex + w / 2, ey), (ex + w / 2 + 24, ey)])
    b += (
        f'<text x="1000" y="615" text-anchor="middle" font-size="19" fill="{GREY}">'
        "The AI lane is optional: with no provider connected, templates write the words. Nothing is sent to a bank, and nothing is kept after the visit.</text>\n"
    )
    return svg(2000, 640, b)


def main() -> None:
    out = {
        "component_diagram.svg": component_diagram(),
        "use_case_diagram.svg": use_case_diagram(),
        "activity_diagram.svg": activity_diagram(),
    }
    for name, text in out.items():
        (DOCS / name).write_text(text)
        print("wrote", DOCS / name)
    if "--png" in sys.argv:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            browser = p.chromium.launch()
            for name in out:
                svg_path = DOCS / name
                width, height = [
                    int(v) for v in svg_path.read_text().split('viewBox="0 0 ')[1].split('"')[0].split()
                ]
                page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=2)
                page.goto(svg_path.as_uri())
                page.wait_for_timeout(400)
                page.screenshot(path=str(svg_path.with_suffix(".png")))
                print("wrote", svg_path.with_suffix(".png"))
            browser.close()


if __name__ == "__main__":
    main()
