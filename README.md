# Aheadly

*Clarity today. A brighter tomorrow.*

Aheadly is an AI financial co-pilot for owners of small, local businesses. It checks the owner's cash every day, warns weeks before cash runs low, explains why in plain words, and lets the owner test a decision ("What if I buy the oven next month instead?") before making it.

Built for **AI-Driven App Development** (Babson, Prof. Matthew Macarty) by Laura Rodriguez, Fernando Siman, Mauricio Hasbun and Miguel Royo. Python 3.11 + Streamlit, SQLite, Prophet, Gemini or Claude.

**Who pays.** The owner, as a monthly subscription: Core at $39 a month for the forecast, alerts, tested fixes and what-ifs (the app as built), Lite at $19 and Pro at $79 around it, plus bank and POS partner channels. The price comes from 72 customer interviews across Latin America (median willingness to pay about $41; $100 was tested and rejected) and a competitive analysis where no alternative scores above 3 of 5 on forecasting or advice. Details in [`docs/BUSINESS_MODEL.md`](docs/BUSINESS_MODEL.md).

**Live site:** https://aheadly.streamlit.app (deployed from `main` by Streamlit Community Cloud; every visitor starts with an empty app, so pick an example business or upload your own statements).

Taking the app over? Start with [`docs/HANDOVER.md`](docs/HANDOVER.md). The final-project write-up is [`docs/MILESTONE3_FINAL.md`](docs/MILESTONE3_FINAL.md); the business model is [`docs/BUSINESS_MODEL.md`](docs/BUSINESS_MODEL.md).

## Run it in 5 steps (no keys needed)

```bash
git clone https://github.com/laurarodriguezo13/aheadly.git
cd aheadly
uv sync                      # or: python3.11 -m venv .venv && pip install -r requirements.txt
cp .env.example .env         # defaults: LLM_PROVIDER=stub (offline, no keys)
uv run streamlit run app.py
# Your business → Connect accounts → upload your bank statements (+ any files you keep),
#            or pick an example business and click "Try this business" (no files of your own)
```

Optional, a real language model: set `LLM_PROVIDER=gemini` and `GEMINI_API_KEY=...` in `.env` (or `anthropic` + `ANTHROPIC_API_KEY`). Keys never go anywhere else.

Other commands:

```bash
uv run pytest -q                      # 718 tests, all offline (695 pass, 23 expected failures that are to-do lists), 2 to 15 minutes; ends with the test-business scorecard
uv run black .                        # formatting
uv run python -m aheadly.jobs.daily_run   # the daily check from the command line (cron-able)
uv run python -m scripts.eval_live      # the chat test set on the connected model (uses quota; see tests/eval_questions.json)
```

## Demo script (storyboard frames 1 to 6)

With the example bakery (Panadería La Esquina, statement up to Nov 10, 2026; the numbers below are the example's):

1. **Guessing.** Fresh start: every visitor gets an empty app; Your business → Connect accounts shows the upload card and the six example businesses to try.
2. **Connect once.** Pick Panadería La Esquina and click *Try this business*: a year of statements comes in and the app opens **Questions** (what the business does, busy months, whether the weekly transfer to M Gómez is the owner's pay…), pre-filled with the owner's answers; the last one, "Is there anything else we should know?", is read by the AI into limits for the suggestions and notes for the chat (all listed under *What you told us*).
3. **Always watching.** Dashboard: $8,200 today, the forecast dips below the $2,000 line in mid-December (the $7,500 oven on Nov 14, then the Christmas ingredients, the quarterly flour order and rent), the chance of dipping below the line, safe to spend today, how much to trust the forecast. *Behind the forecast* shows every payment the forecast counts on.
4. **Early warning.** Early-warning alerts: why it happens, and fixes the app has already tested on the forecast ("Move New oven to Dec 16": lowest balance from below zero to above the line). *Open* one (Ask Aheadly → Suggestions): how to do it, a message to copy, change it and test it again, or *Not for me*. *How could you cover it?* opens Financing: it's a timing gap, the owner's own options compared by cost, and *Test a loan*.
5. **Ask in plain words.** Ask Aheadly: "What if I move the new oven payment to next month?" → the answer plus the best / base / worst card; "How can I fix my alert?", "How much can I safely spend?" and "How can I cover this?" work too. Bad surprises: four built from the business's own numbers (sales down 20%, the biggest payment a month late, the main supplier 10% dearer, a surprise bill), each with what would help.
6. **Act with confidence.** *Save as my plan*: the oven moves, the forecast reruns, the alert resolves. *Download my data* keeps it all for next time.

To show the app on a business that isn't a bakery, pick another example on Connect accounts (the café's problem is structural, the hardware store depends on one late-paying customer).

## Architecture (as built; diagrams in `docs/`)

```
Streamlit UI (app.py, aheadly/ui): 4 sidebar groups, 14 pages           Application layer
   │  everything it shows comes from App Core
App Core (aheadly/core/app_core.py + areas/, one mixin per area)
   + rules: alert_rules, pattern_rules, actions, safe, stress, financing, onboarding, transfers…
   │  Run Forecast                        │  Explain Results
Forecast Engine (aheadly/ai)             Insight Translator (aheadly/ai)          AI layer
  Prophet, 500 paths; naive fallback       11 tools, guardrail, templates (stub)
   │  Read / Write                          │  words only, numbers checked
Repository (aheadly/data, the only SQL)  LLM API (Gemini via OpenAI-compatible     Data + external
  SQLite in memory, one per visitor          endpoint; Claude optional; stub offline)
   │
File connectors (bank statements, the owner's own files) · examples/ · .aheadly download/load file
```

Rules we keep: the UI only calls `AppCore`; only the Insight Translator talks to the LLM; only the Repository talks SQL; code works out every number and the AI only writes words.

**What changed since the Milestone 1 diagrams** (`docs/component_diagram.svg`, `use_case_diagram.svg`, `activity_diagram.svg`, all redrawn 2026-12-01; the data flow is in `docs/data_flow_diagram.svg`):

* Bank feeds (Plaid, QuickBooks) are gone. Owners upload statements and their own files (DECISIONS #17); the scaffolds were removed in #69.
* The database is in memory, one per visitor, and nothing is kept after the visit; *Download / Load my data* is the way back (DECISIONS #17, #53).
* App Core grew from "alert logic" into the daily check plus rules for tested fixes, safe to spend, stress tests, financing and insights, and was split into `areas/` mixins (DECISIONS #66).
* The Insight Translator went from six tools to eleven, with a number guardrail and templates that answer when no AI is connected.
* The UI went from six pages to four sidebar groups with fourteen pages (R.2, DECISIONS #48).

| Folder | What lives there |
|---|---|
| `app.py` | Streamlit entry: page config, sidebar logo, `st.navigation`; four sidebar entries, each with a row of sub-tabs (`GROUPS` in `aheadly/ui/bootstrap.py`) |
| `aheadly/ui/views/` | the fourteen page scripts, one per sub-tab: Dashboard (Overview, Early-warning alerts, Insights), Ask Aheadly (Ask about my numbers, Test a what-if, Suggestions, Bad surprises, Financing), Your business (Connect accounts, Questions, Behind the forecast, What you told us), Settings (Settings, Privacy) |
| `aheadly/ui/` | brand CSS on top of `.streamlit/config.toml`, all copy strings, cards, charts (weekly lows), cached bootstrap |
| `aheadly/core/` | `AppCore` (`app_core.py`: shared state, the daily check, the dashboard, the chat, what-ifs; `areas/`: the rest by area, one mixin each: files, understanding the statement, questions, Behind the forecast, things we noticed, suggestions, what the chat's tools read), and the rules it uses: `alert_rules`, `pattern_rules` (things we noticed), `insight_charts`, `actions` (tested fixes), `safe` (safe to spend / pay), `stress` (bad surprises), `financing`, `onboarding` (questions), `transfers`, `examples`, `session` |
| `aheadly/ai/` | `ForecastEngine` + models, `scenarios`, `categorizer`, `recurring`, `seasons`, `confidence`, `plan_text`, `owner_notes`, `InsightTranslator`, `llm_client`, `tools`, `guardrails`, `prompts`, `templates` |
| `aheadly/data/` | `schema.sql` + the numbered `MIGRATIONS` list in `repository.py` (the database upgrades itself), `Repository` (the only SQL), `seed_demo`, `connectors/` (bank statements, the owner's own files) |
| `aheadly/jobs/` | `daily_run` (cron-able) |
| `tests/` | pytest: unit tests per component, the demo script as a functional test, and `test_businesses.py`, which runs the six test businesses in `tests/businesses/` against their answer keys |
| `docs/` | `HANDOVER.md`, `ROADMAP.md` (the plan to the final version, kept current), `MILESTONE3_FINAL.md` (progress, limitations, next steps), `BUSINESS_MODEL.md`, `PERSISTENCE_EVALUATION.md` (login and Supabase, evaluated), `MANUAL_TEST_CHECKLIST.md`, the UML diagrams (redrawn as built), `data_flow_diagram` (where the owner's data goes), `storyboard/` (the Milestone 1 frames), `screenshots/`, the Milestone 2 check-in |

## How the AI works

* **Forecast Engine.** Regular payments and income found in the statement (rent on the 15th, payroll on Fridays, taxes every two months…) and the one-offs the owner knows go on their real dates; the rest of the history is fitted with Prophet (weekly seasonality, Colombian holidays, flat trend). 500 sampled future paths are cumulated from today's balance; worst / base / best case are the 10th / 50th / 90th percentiles, and the chance of dipping below the line is the share of paths that do. A seasonal-naive baseline is always available; Settings → *Compare forecast models* runs the backtest (MAE on the last 4 weeks).
* **Alert rules** are deterministic code: shortfall when the base case drops below the low cash line, watch when only a bad month would, a doubled or unusual charge, idle cash when even the worst case stays above three months of outflows. Rules build a *facts* object; the LLM only writes the words.
* **Things we noticed** (`aheadly/core/pattern_rules.py`): twelve patterns worth knowing even when cash is fine (thin cushion, a cost creeping up, the owner's pay taking most of what's left, one big customer, a customer paying later, doubled or unusual charges…), found by rules that skip the months the owner calls busy or slow. Each gets a title from code, 1–3 sentences from the LLM and what could help (tested as a what-if when it can be), on the Insights page and the dashboard; every chart gets a short summary the same way. Both are checked by the guardrail, fall back to templates and are written once per set of numbers.
* **Solving, not just warning.** Every fix the app suggests (move a payment, split it in two (DECISIONS #63), ask for money earlier, pay yourself less, raise prices, pairs of these) is run as a what-if first and shown with its effect; the same machinery gives safe to spend, the stress tests and the financing comparison (only the owner's own options, with their own rates; not financial advice).
* **Insight Translator** answers chat questions with function calling over eleven tools (`get_cash_summary`, `get_forecast`, `get_upcoming_outflows`, `get_transactions`, `run_scenario`, `get_alerts`, `safe_to_spend`, `compare_financing`, `get_insights`, `get_suggestions`, `propose_plan_items`).
* **Guardrail.** Every number in an answer must appear in the facts or tool outputs of that turn. Otherwise: one retry, then a deterministic template answer. The LLM never invents figures.
* **Providers.** `LLM_PROVIDER=gemini` (course default, via Google's OpenAI-compatible endpoint), `anthropic` (official SDK), or `stub` (offline rules + templates, used for the demo and the tests). All three expose the same `chat()`.

Vendor notes: Gemini free tier has per-minute request limits; Claude is pay-per-token. Prophet is MIT licensed; all other packages are MIT/BSD/Apache.

## Status

See `PROGRESS.md` for what is done and what is next, and `DECISIONS.md` for every deviation from the spec.

## Providers, rate limits and cost

| Provider | How it is called | Free-tier limit seen | Cost |
|---|---|---|---|
| Gemini (`gemini-3.5-flash-lite`, default) | `openai` package against Google's OpenAI-compatible endpoint | free tier is per model and per day (the non-lite 3.x models allowed only 20 requests a day in Nov 2026); one chat question uses 2 to 3 requests | free tier |
| Claude (`claude-sonnet-5-5`) | official `anthropic` SDK | pay as you go | about 1 cent per question |
| Stub | no network | none | free |

If Gemini answers 429 or 503 the client waits as long as Google asks and retries; if it still fails, the chat answers from the offline planner and templates and shows a small note. Switch models with `GEMINI_MODEL` in `.env`.

## Uploading your data

Your business → Connect accounts → upload one or more bank statements (CSV or Excel; several accounts and credit cards are combined, moves between your own accounts don't count). Headers may be the app's (`date, description, amount[, category]`) or a bank's (`Date, Description, Debit, Credit, Balance`, or Spanish: `Fecha, Descripción, Valor, Saldo`, `Fecha Movimiento`, `Monto`, `Saldo Disponible`…). Real bank exports are fine: comma, semicolon or tab separated, UTF-8 or Windows-1252, bank lines above the header, newest line first, dates like `10/11/2026` (day first), `11-nov-2026` or `2026-11-10`, amounts like `1.250,00`, `1,250.00`, `$ 2.000` or `(900,50)`. If the file has a Balance column, the current balance is read from its newest line and checked line by line; otherwise type it in. Lines that can't be read are left out and counted, never turned into $0. If the statement ends before yesterday, the forecast starts the day after it ends, and the app says so. Every line gets a category (sales, payroll, rent, utilities, suppliers, taxes, loan, bank fees...) from the bank's wording (DECISIONS #29); what the app can't tell, the owner answers once and it sticks. Other files you keep (upcoming payments, money customers owe you, an employee list, a ledger or your inventory, any layout) can be added with the statements or later; each is previewed and used only when you confirm (DECISIONS #32). Upcoming one-offs can also be typed in plain words on the "Behind the forecast" page or in the chat ("I'm buying a new oven for $7,500 on Nov 14"): the app shows what it understood and adds nothing until you press Add (DECISIONS #31). Repeating payments and income (payroll, rent, utilities, taxes, a customer's monthly transfer) are found with their calendar rule and put on their real dates in the forecast (DECISIONS #30); a weekly payee whose amount changes stays part of the normal week unless you plan it on its own on Behind the forecast (DECISIONS #64). The **Behind the forecast** page lists everything the forecast counts on (where it starts, your normal week, regular and one-off payments, what's left out, next month at a glance); change, pause, end or remove any payment and it shows what that does to your lowest balance (DECISIONS #33). After the upload, **Questions** asks only what the statement can't show (what the business does, busy and slow months, whether a regular transfer is your own pay, what a few unplaced payees are, anything big coming up), one at a time and all skippable; the connected AI suggests categories from payee names only, and nothing changes until you save (DECISIONS #34). The dashboard says how much to trust the forecast (high, medium or low, and why) and asks about big one-off payments when none are known (DECISIONS #35).

A list of upcoming **one-off** payments and expected income (`Date, Description, Amount`, minus = money going out) is one of the files you keep: a planned purchase, a big supplier order, a customer order. Regular payments (payroll, rent, suppliers) are learned from the statement; one you list anyway is recognised and counted once.

**Privacy.** Settings → Privacy says what Aheadly keeps (only the visit), what goes to the AI and what the AI provider's terms mean, and has *Delete my data now*. With Gemini, set `LLM_PAID_TIER=true` only once the key's Google Cloud project has billing on: on the free tier Google may keep and read what it receives (DECISIONS #54, roadmap issue 38).

**Coming back?** Nothing is kept after a visit ends, so *Download my data* (Connect accounts or Settings) saves everything in one `.aheadly` file, and *Load my data* brings it back as you left it; a newer statement uploaded afterwards adds only its new lines (DECISIONS #53).

No files at hand? On Connect accounts, pick one of the six example businesses (the bakery, a café losing money, a hardware store with a late customer, a seasonal costume shop, an auto shop with messy files, a very healthy design studio) and click **Try this business** (`aheadly/examples/`, made from the six test businesses by `scripts/make_examples.py`): a year of statements plus the one-off payments its owner knows about, with the owner's answers pre-filled in the questions. Each is always shown as of the day after its statement ends (Nov 11, 2026). Settings → Start over goes back to your own upload.

For realistic files, use the statements in `tests/businesses/<business>/statements/`: six test businesses made separately from the code, each with an answer key (DECISIONS #25).
