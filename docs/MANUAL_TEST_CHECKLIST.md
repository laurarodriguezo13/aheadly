# Manual test checklist (before a demo or after a merge)

Run on https://aheadly.streamlit.app in a fresh private window (every visit starts empty). Tick each line; anything that fails goes into `docs/ROADMAP.md` as a known issue. Rehearse at most twice a day on the Gemini key (free-tier quota).

Checked by: Fernando Siman  Date: 2026-12-01  Commit: ______

## The demo script (README frames 1 to 6, example bakery)

- [x] First visit: the app opens on the dashboard with the "nothing yet" message and a button to Connect accounts.
- [x] Your business → Connect accounts: the upload card and the six example businesses are listed, the bakery first.
- [x] *Try this business* on Panadería La Esquina loads within about 15 s and opens Questions with the owner's answers filled in; "6 of 6" after confirming them; the last one, "Anything else?", is read into a limit ("I can't lower my pay" under What you told us → Never suggest).
- [x] Dashboard: current cash $8,200 (Nov 10, 2026), lowest projected below the $2,000 line around Dec 15, a chance of dipping below the line, safe to spend, next big payment "New oven · Nov 14", the forecast chart with a summary under it, the trust box.
- [x] Early-warning alerts: one URGENT alert with a title from the app and a body from the AI (numbers match the dashboard), "Why it matters", top outflows, and tested fixes with before → after ("Move New oven to Dec 16" first).
- [x] *Open* on the first fix → Suggestions: how to do it, a message to copy, change it and test it again, *Not for me*.
- [x] *How could you cover it?* → Financing: "a timing gap", options compared by cost, *Test a loan*.
- [x] Ask Aheadly: "What if I move the new oven payment to next month?" → an answer that names Dec 16, the best / base / worst card, the chart and *Save as my plan*. Also: "How can I fix my alert?", "How much can I safely spend?", "How can I cover this?".
- [x] Bad surprises: four surprises from the bakery's own numbers, each with what would help.
- [x] *Save as my plan*: the forecast reruns, the alert resolves (badge goes to 0), Behind the forecast shows the oven on its new date.
- [x] Settings → *Download my data* gives an `.aheadly` file; *Start over* then *Load my data* brings everything back (plan, answers, chat).

## Edge cases

- [x] Upload a real bank CSV with Spanish headers, day-first dates and `1.250,00` amounts: lines read, unreadable ones counted, balance taken from the Balance column.
- [x] Upload a statement with no Balance column: the app asks for the balance instead of refusing.
- [x] Upload the wrong kind of file (a PDF or a picture): a clear message, nothing crashes, the app stays usable.
- [x] Two statements of the same account with overlapping dates: lines are not counted twice.
- [X] Settings shows the AI provider in plain words; with the provider down (or `LLM_PROVIDER=stub` locally) the alert and the chat still answer, with the small "offline" note.
- [X] Privacy → *Delete my data now* (with the tick) wipes the visit and lands on Connect accounts.
- [X] Open the app in a second private window at the same time: it starts empty; nothing from the first window shows.
- [X] Try another example (the café: structural gap, "borrowing would only delay the problem"; the hardware store: one late-paying customer named in the alert).
- [X] Phone width (or a narrow window): the sidebar collapses, pages remain readable.

## After a merge to `main`

- [ ] CI green on the pull request (black, ruff, secret scan, tests).
- [ ] The live site shows the new version without a reboot (if it shows an error, Laura reboots it from share.streamlit.io).
- [ ] The first five lines of the demo script pass on the live site with Gemini.
