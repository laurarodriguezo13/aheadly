# Aheadly: Milestone III (final project)

Team: Laura Rodriguez, Fernando Siman, Mauricio Hasbun, Miguel Royo · AI-Driven App Development (OIM3641, Babson) · December 2026

Live site: https://aheadly.streamlit.app · Repository: https://github.com/laurarodriguezo13/aheadly · Demo script: README, "Demo script (storyboard frames 1 to 6)"

## 1. Problem, user and business model

Owners of small businesses can't see what's next. Payroll, suppliers and loans fall on fixed dates while customers pay late and sales swing; the bank app shows today's balance and the accountant reports last month. Aheadly turns the bank statement the owner already has into a forecast weeks ahead, early warnings with fixes it has tested, and plain-language answers to "what if I…?".

The persona still holds: Maria, who runs a bakery and decides alone. Six example businesses in the app stand for the range (a bakery with a Christmas rush, a café losing money every month, a hardware store with a late-paying customer, a seasonal costume shop, an auto shop with messy files, a healthy design studio).

Who pays: the owner, as a monthly subscription, Core at $39 a month (Lite $19, Pro $79), plus bank and POS partner channels. The price comes from 72 customer interviews and a competitive analysis of eight alternatives: `docs/BUSINESS_MODEL.md`.

## 2. Working solution

The main use case runs end to end on the live site with the example bakery (frames 1–6): upload or try an example → questions the statement can't answer → dashboard with the forecast, the chance of dipping below the line and safe to spend → an early-warning alert with fixes already tested → "What if I move the new oven payment to next month?" → *Save as my plan*, the alert resolves → *Download my data*.

What the app anticipates beyond the single feature:

- **Saved state:** *Download my data* writes everything about the business to one checked, versioned `.aheadly` file; *Load my data* brings the visit back exactly (DECISIONS #53).
- **Follow-ups:** suggestions can be opened, changed and re-tested, saved, or marked *Not for me* with a reason the app remembers; a customer who now pays later is named in the alert; "What can I do?" in the chat returns the tested fixes.
- **Edge cases:** Latin American bank formats (day-first dates, `1.250,00`, semicolons, bank lines above the header, newest-first, a missing balance), several accounts and credit cards, transfers between the owner's own accounts, unreadable lines reported instead of becoming $0, a statement that ends before yesterday, a provider that answers 429 or 503 (retry, then the offline wording), a visit with no AI at all.

Tests: 718 (695 pass, 23 expected failures that are to-do lists with their reason), all offline, run by CI on every pull request with black, ruff and a secret scan. Six test businesses with answer keys made separately from the code check the forecast, the alerts and the fixes.

## 3. AI integration and judgment

**Where the AI is used, and where it is not.** Code works out every number: the forecast (Prophet, 500 sampled paths; a seasonal-naive fallback), the recurring payments and categories (rules), the alert rules and risk levels, every tested fix, safe to spend, the stress tests and the financing comparison. The language model writes words from those numbers: alert bodies, insights, chart summaries, chat answers, drafted messages, and it reads the owner's own words ("I'm buying a new oven for $7,500 on Nov 14") into proposed items the owner confirms.

**Shaped, not raw.** The chat uses function calling over eleven tools; the model never sees the files, only the question, the business name and the numbers the tools return. Prompts set the voice and the rules (never arithmetic, never employee names or salaries). A guardrail checks every number in an answer against the facts of that turn: one retry, then the app's own template answer (DECISIONS #7). A 32-question evaluation set runs offline on every push and by hand on Gemini (32 of 32 on the last run).

**Failures handled.** No key, a retired model, a rate limit or a daily quota all degrade to the offline wording with a small note; the demo and the tests run with `LLM_PROVIDER=stub`. Gemini's free tier may keep what it receives, so the Privacy page says so and the class uses only made-up businesses (issue 38).

## 4. UI and user experience

Four sidebar groups with fourteen pages, each with a row of sub-tabs: Dashboard (Overview, Early-warning alerts, Insights), Ask Aheadly (Ask about my numbers, Test a what-if, Suggestions, Bad surprises, Financing), Your business (Connect accounts, Questions, Behind the forecast, What you told us), Settings (Settings, Privacy). A glossary (ⓘ next to every money word) and a trust box ("how much to trust this forecast") are on the dashboard.

Storyboard to final (the Milestone 1 frames are in `docs/storyboard/`, the screenshots in `docs/screenshots/`):

| Frame | Milestone 1 promise | Final app |
|---|---|---|
| 1 Guessing | the owner has no idea what's coming | `00_first_visit`, `01_connect_accounts_empty`: an empty app, upload or try an example |
| 2 Connect once | connect the bank in one step | `02_questions_after_upload`: files in, then only the questions the statement can't answer |
| 3 Always watching | a dashboard that watches cash | `03_dashboard`: today, lowest point, chance below the line, safe to spend, trust |
| 4 Early warning | a warning weeks ahead | `04_early_warning_alerts`: why, and fixes already tested with their effect |
| 5 Ask in plain words | a chat about the numbers | `06_ask_about_my_numbers`: the answer plus the best / base / worst card |
| 6 Act with confidence | a decision saved | *Save as my plan*, the alert resolves, `15_settings`: *Download my data* |

What changed from the storyboard: no bank connection (owners upload files; trust gate), the questions page and "Behind the forecast" (so the owner sees and can change every payment the forecast counts on), suggestions, bad surprises and financing (the app solves, not just warns), and four groups instead of one page per use case.

## 5. Architecture and codebase

Three layers with one job each (component diagram, use case and activity diagrams in `docs/`, redrawn as built; the data flow in `docs/data_flow_diagram.svg`): Streamlit pages that only call App Core; App Core with its rules, split into areas; the Forecast Engine and the Insight Translator; a Repository that is the only SQL, in memory, one per visitor. Changes since Milestone 1 are written on the component diagram and in the README's Architecture section. Secrets live in `.env` locally and in Streamlit Cloud's secrets; CI scans for keys. The course material (34 MB) was moved out of the repository for the submission (DECISIONS #69).

Commits: Miguel Royo built most of the application through pull requests reviewed and merged by Laura Rodriguez, who owns the repository, the deployment and the final audit (this document, the diagrams, screenshots, the business model and the persistence evaluation). `main` is protected: a pull request needs a teammate's approval and green CI.

## 6. Progress since Milestone II

The Milestone II check-in (2026-11-11) listed five phases of remaining tasks. Status (details in `docs/ROADMAP.md` §3 and the DECISIONS numbers):

| Milestone II task | Priority | Status |
|---|---|---|
| Finish reading real bank files (start from the statement's last date, balance adds up, no duplicates) | Must | Done, 1.3–1.4 (DECISIONS #26) |
| Test businesses with answer keys and automatic checks | Must | Done, 1.1–1.2: six businesses, scorecard in every test run (#25) |
| "Try an example business" | Must | Done, 1.5 and 5.6: all six examples (#60) |
| Several accounts and credit cards | Should | Done, 2.1 |
| Automatic categories; recurring payments on their real dates | Must | Done, 2.2–2.3 (#29, #30) |
| "Just say it"; upload any Excel file the owner keeps | Must / Nice | Done, 2.4–2.5 (#31, #32) |
| "How we built your forecast" page; onboarding questions; forecast confidence | Must | Done, 2.6–2.8 (#33–#35) |
| Chance below the line; actions with computed effect, *Test this*, how-to, drafted message; tested fixes | Must | Done, 3.1–3.3 (#36–#38) |
| Safe to spend / owner's pay; stress tests; financing helper | Must / Should | Done, 3.4–3.6 (#39–#41), plus 3.7 split a payment and 3.8 plan a varying weekly payment from the practice runs (#63, #64) |
| Insights: things we noticed, chart summaries, Insights page | Must (small) | Done in full, 4.1–4.3 (#43–#45) |
| Download / Load my data; privacy and delete my data; glossary; chat test set | Must / Should | Done, 5.1–5.4 (#53–#55, #58) |
| Final demo with two test businesses | Must | Changed: the demo uses the example bakery, the other five as backup (#68) |
| Nice to have (cash calendar, mobile layout, PDF statements, Spanish) and long term (subscription, notifications, accountant access) | Nice | Not done; roadmap §5–§6 |

Added after Milestone II that wasn't on the list: Phase R from Miguel's review of the app (polish, the four-group sidebar, suggestions you can work with, "what you told us"; #46–#52), the App Core split (#66), two full reviews with fixes (#42, #52, #67), and the final audit (#69, #70).

**What changed and why.**
1. *Upload-only onboarding* (Milestone II week): the trust gate from the customer research ("nobody connects to my bank") and no bank sandbox for Colombian banks; the Plaid and QuickBooks scaffolds were finally removed.
2. *Every visit starts empty, with a file as the way back* (#17, #53): no owner data on a shared server and no privacy promise we couldn't keep on Gemini's free tier.
3. *Solve, not just warn* (Phase 3): the Milestone II alert said what would happen; owners asked what to do, so every fix is now tested on the forecast before it is shown.
4. *The demo uses the example bakery, not a business made on the day* (#68): two practice runs with an AI-made business found real bugs (fixed), but a live-made business made the demo depend on a generator outside the repo.
5. *The App Core split and two reviews*: `app_core.py` had grown to 2,540 lines; it is 590 now with one mixin per area.

**Honest limitations.**
- Nothing is kept between visits; a deploy restarts every open visit (issue 34). The saved file is the only way back; login and saved accounts are evaluated but not built (`docs/PERSISTENCE_EVALUATION.md`).
- The live AI runs on Gemini's free tier (Google may keep what it receives; daily quota), so only made-up businesses are used (issue 38).
- English only; Prophet uses Colombia's holidays for every business (issue 40), while the target is all of Latin America.
- Bank files only: no PDF statements, no live bank or POS connection, no WhatsApp alerts (all in the pitch, all roadmap).
- Very seasonal businesses get forecast bands that are too wide (the costume shop, issue 35); unreadable amounts are dropped rather than recovered from the balance column (issue 12); tables still show the bank's wording (issue 44).
- The offline chat answers 17 of the 32 test questions; the rest need a connected model.

## 7. Next steps

In order, with sizes (details in `docs/ROADMAP.md`):
1. **6.1 Payment names in plain words** (Should, small): "Pago PSE Molinos El Trigal" → "Molinos El Trigal (flour supplier)" everywhere.
2. **6.2 Suggestions proposed by the AI** (Should, medium): the model proposes 3–5 changes for a tight week, code tests each, only the ones that help are shown.
3. **Holidays by country** (issue 40, small): a country in the business profile, passed to Prophet.
4. **Version 1.0.0 and a release tag** for the submission (issue 47).
5. **Login with one saved file per owner** on Supabase Storage via Streamlit's `st.login`, after moving the AI key to a paid tier and rewriting the privacy promises (`docs/PERSISTENCE_EVALUATION.md`, 12–20 hours).
6. Then the pitch's longer road: Spanish, WhatsApp check-ins, live bank and POS connections through partners, the accountant view (Pro tier), and the seasonal-business model (6.3).
