# Aheadly: handover (2026-12-01)

For whoever takes the app from here (Laura first). Everything below is true of `main` after the pull request that adds this file. The longer history is in `docs/ROADMAP.md` (the plan, every item and every issue), `DECISIONS.md` (why each choice was made, #1–#68) and `PROGRESS.md`.

## Where things stand

- **Live site:** https://aheadly.streamlit.app, deployed by Streamlit Community Cloud from `main` (Laura's account; only she can reboot it or change its secrets). A merge into `main` updates it within a minute or two, no reboot needed (`app.py` reloads changed code, issue 19). An update starts every open visit over (issue 34), so merge at quiet times.
- **Branches:** `main` (protected: a pull request needs one approving review from someone else) and `Migue` (Miguel's working branch). CI (`.github/workflows/ci.yml`) runs on every pull request and on pushes to both: black, ruff (unused or undefined names), a secret scan, and all tests.
- **Tests:** 700-odd, all offline (`LLM_PROVIDER=stub uv run pytest -q`, 5 to 15 minutes). 23 are expected failures with their reason: a to-do list, not breakage (8 test-business checks waiting for later items, 15 chat questions the offline chat can't answer; Gemini answers all 32 of the chat test set). Any new failure is real.
- **Done:** every Must item except the demo itself (5.5), and every Should item up to 5.6 (sections 3 and 4 of the roadmap), the two practice runs' fixes (3.7, 3.8), the App Core split and two full reviews.
- **The demo** uses the example bakery (decided 2026-12-01, DECISIONS #68), not a business made on the day. The script is the README's "Demo script" (frames 1–6). Backup: any of the other five examples (the café: losing money every month; the hardware store: a late-paying customer).

## Run, test, deploy

```bash
uv sync
cp .env.example .env              # LLM_PROVIDER=stub: offline, no keys
uv run streamlit run app.py
LLM_PROVIDER=stub uv run pytest -q
uv run black . && uv run ruff check --select F .
```

With Gemini locally: `LLM_PROVIDER=gemini` and `GEMINI_API_KEY=...` in `.env` (never committed). The live site's settings are in Streamlit Cloud's *Secrets* (same names as `.env.example`). The model is `gemini-3.5-flash-lite` on the free tier: per-minute and per-day limits, so rehearse at most twice a day on the same key.

## How the code is laid out (and the rules it keeps)

| Where | What |
|---|---|
| `app.py`, `aheadly/ui/` | Streamlit: the sidebar (four groups, `bootstrap.GROUPS`), `views/` (one page per sub-tab), `components.py`, `charts.py`, `theme.py`; **every word the owner reads is in `copy.py`** |
| `aheadly/core/app_core.py` + `core/areas/` | `AppCore`, the only thing pages call: the daily check, dashboard, alerts, chat and what-ifs in `app_core.py`; files, understanding the statement, questions, Behind the forecast, insights, suggestions, chat facts in `areas/` (one mixin each) |
| `aheadly/core/*.py` | rules: `alert_rules`, `pattern_rules`, `actions` (tested suggestions), `safe`, `stress`, `financing`, `onboarding`, `transfers`, `insight_charts`, `data_file` (the saved `.aheadly` file), `session` |
| `aheadly/ai/` | `forecast_engine` (Prophet, 500 paths), `recurring`, `categorizer`, `scenarios`, the only LLM code (`llm_client`, `insight_translator`, `prompts`, `tools`), `guardrails`, `templates` (the wording when there's no AI) |
| `aheadly/data/` | `repository.py` (**the only SQL**; migrations in `MIGRATIONS`), `connectors/` (bank files, the owner's own files) |
| `aheadly/examples/` | the six example businesses, made from `tests/businesses/` by `scripts/make_examples.py` |
| `tests/businesses/` | six test businesses with answer keys, made separately from the code: **never edit them** to make a test pass |

The rules: code works out every number; the AI only writes words, and every number it writes is checked against the facts (`guardrails.check_numbers`), with the app's own wording as the fallback; the app works with no AI at all (`LLM_PROVIDER=stub`); employee names and salaries never go to the AI.

## What's open

In the order it would be done (details in `docs/ROADMAP.md`, issues 40–49 and Phase 6):

1. **6.1 Payment names in plain words** (Should, small): "Pago pse molinos el trigal" → "Molinos El Trigal (flour supplier)". The bank's wording still shows in tables and alerts (issue 44).
2. **6.2 Suggestions proposed by the AI** (Should, medium), with issue 42 (a note about a weekly supplier pointing to *Plan it on its own*).
3. **Holidays by country** (issue 40): Prophet uses Colombia's for every business. Fine for the six examples (all Colombian); needed for a business from elsewhere.
4. **5.5 leftovers:** the manual test checklist (issue 15), new screenshots and diagrams (issues 24, 36), version 1.0.0 and a release tag for the final submission (issue 47).
5. **Team decisions:** done 2026-12-01 (Laura): the build kit is out of the repository (issue 16), the unused images are gone (issue 36); the About box and the PR #3 title are done (issue 25).
6. Nice to have and long term: sections 5 and 6 of the roadmap.

## Adding a login (so owners can come back)

> Evaluated on 2026-12-01 by Laura: `docs/PERSISTENCE_EVALUATION.md` (DECISIONS #70). Short version: do the "smallest change" below with Supabase Storage after the course, not the hosted database, and only with the AI key on a paid tier.

Today each visit starts empty and keeps nothing (`PER_VISITOR_DATA`, DECISIONS #17); *Download my data* / *Load my data* (5.1) is how an owner comes back. A login needs two things, and the second is the bigger one:

1. **Signing in.** Streamlit has its own: `st.login()`, `st.user` and `st.logout()` with an OpenID Connect provider (Google, Microsoft, Auth0…), configured in the app's secrets (`[auth]`: `redirect_uri`, `cookie_secret`, `client_id`, `client_secret`, `server_metadata_url`). See https://docs.streamlit.io/develop/concepts/connections/authentication.
2. **Somewhere to keep each owner's data between visits.** Streamlit Cloud's disk isn't kept between restarts, so it has to be outside the app. Two ways:
   - **Smallest change:** keep each signed-in owner's `.aheadly` file (5.1: `AppCore.export_data()` / `load_data()`, already checked and versioned) in a storage bucket or a database row keyed by the user's id from `st.user`; load it when they sign in, save it after each change (or on a *Save* button). Nothing else in the app changes.
   - **Fuller:** a hosted database (e.g. Postgres on Supabase, with row-level security) behind `Repository`, which already holds all the SQL; `session.new_repository` is where a visit gets its database.

Before real owners use it: the live site's AI is Gemini's **free tier**, where Google may keep and read what it receives (issue 38). Turn on billing for the key's Google Cloud project and set `LLM_PAID_TIER=true` in the secrets (the privacy page's wording follows it), and update the Privacy page (`views/privacy.py`, `copy.py`), which today says nothing is kept after a visit.
