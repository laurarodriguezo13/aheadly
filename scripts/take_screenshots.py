"""Screenshots of every page with the example bakery loaded, at 2x, into docs/screenshots/.

Needs a running app and Playwright (not a project dependency):
    uv run streamlit run app.py --server.port 8599 --server.headless true
    uv run --with playwright python -m scripts.take_screenshots [http://localhost:8599]

The app keeps each visitor's data in memory for one browser session, so the script navigates with
the sidebar and sub-tab links (a new URL would be a new, empty visit).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

from aheadly.ui import copy
from aheadly.ui.bootstrap import GROUPS

OUT = Path(__file__).resolve().parents[1] / "docs" / "screenshots"
QUESTION = "What if I move the new oven payment to next month?"


def label(text: str) -> re.Pattern:
    """A sidebar or sub-tab link, with or without its count badge."""
    return re.compile(rf"^{re.escape(text)}( \(\d+\))?$")


def open_page(page, group: str, key: str) -> None:
    page.get_by_role("link", name=label(copy.NAV_GROUPS[group])).first.click()
    page.wait_for_timeout(1200)
    if len(GROUPS[group]) > 1:
        page.get_by_role("link", name=label(copy.NAV[key])).first.click()
        page.wait_for_timeout(1500)


def settle(page, ms: int = 2500) -> None:
    """Wait for Streamlit to finish running the page (no 'Running' status)."""
    page.wait_for_timeout(ms)
    for _ in range(40):
        if page.locator('[data-testid="stStatusWidget"]').count() == 0:
            break
        page.wait_for_timeout(500)


def shoot(page, name: str) -> None:
    page.screenshot(path=str(OUT / f"{name}.png"), full_page=True)
    print("wrote", name)


def main() -> None:
    base = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8599"
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 1500}, device_scale_factor=2)
        page.goto(base)
        settle(page, 4000)
        shoot(page, "00_first_visit")

        # frame 1 and 2: Connect accounts → Try this business (the example bakery is the default pick)
        open_page(page, "business", "accounts")
        settle(page)
        shoot(page, "01_connect_accounts_empty")
        page.get_by_role("button", name=copy.EXAMPLE_BUTTON).click()
        settle(page, 15000)  # statements, categories, recurring payments, Prophet, alerts, insights
        shoot(page, "02_questions_after_upload")
        for _ in range(14):  # the owner's answers are pre-filled: confirm each one (frame 2)
            primary = page.locator(
                '[data-testid="stBaseButton-primary"]'
            )  # Save / Yes, that's my pay / Read it
            if primary.count() == 0:
                page.wait_for_timeout(2500)  # the page may still be rerunning after the last answer
                if primary.count() == 0:
                    break
            primary.first.click()
            settle(page, 3500)
        read_it = page.get_by_role("button", name=re.compile(r"^Read it$"))
        if read_it.count():  # the last question: what only the owner knows, read by the AI
            page.locator("textarea").last.fill("I can't lower my pay. Molinos never moves a delivery date.")
            read_it.first.click()
            settle(page, 10000)
            for _ in range(3):  # confirm what it understood
                primary = page.locator('[data-testid="stBaseButton-primary"]')
                if primary.count() == 0:
                    break
                primary.first.click()
                settle(page, 3500)
        shoot(page, "02b_questions_answered")

        order = [
            ("home", "dashboard", "03_dashboard"),
            ("home", "alerts", "04_early_warning_alerts"),
            ("home", "insights", "05_insights"),
            ("ask", "ask", "06_ask_about_my_numbers"),
            ("ask", "whatif", "07_test_a_what_if"),
            ("ask", "suggestion", "08_suggestions"),
            ("ask", "surprises", "09_bad_surprises"),
            ("ask", "financing", "10_financing"),
            ("business", "accounts", "11_connect_accounts"),
            ("business", "questions", "12_questions"),
            ("business", "basis", "13_behind_the_forecast"),
            ("business", "told", "14_what_you_told_us"),
            ("settings", "settings", "15_settings"),
            ("settings", "privacy", "16_privacy"),
        ]
        for group, key, name in order:
            open_page(page, group, key)
            settle(page, 4000 if key in ("insights", "suggestion", "surprises", "financing") else 2500)
            if key == "ask":
                box = page.locator("textarea").last
                box.fill(QUESTION)
                box.press("Enter")
                settle(page, 12000)
            shoot(page, name)
        browser.close()


if __name__ == "__main__":
    main()
