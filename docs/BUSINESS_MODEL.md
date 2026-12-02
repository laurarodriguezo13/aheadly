# Business model: who pays, how much, and why

Aheadly is a monthly software subscription paid by the owner of a small business anywhere in Latin America. The market is the region, not one city: Bogotá is where most of the interviews happened, not the limit of who we sell to. The numbers below come from the customer research the Aheadly team ran in EPS 3501 (New Venture Creation, Babson, October 2026): 72 interviews (67 owners and 5 channel partners) across nine countries, with Bogotá as the main interview base, and a competitive analysis of eight alternatives rated by five owners on nine weighted criteria. Interviewees are quoted anonymously here.

## Who the customer is

Owner-run small businesses across Latin America (bakeries, cafés, restaurants, pharmacies, hardware stores, workshops, clinics) with three things in common. Every high-interest owner in the research had all three; none of the owners with one or none wanted the product.

| | The owner… | Without it |
|---|---|---|
| A | has money that already moves digitally (POS, e-invoicing, cards, QR, transfers), so the data exists | "Here everything is cash" |
| B | has fixed commitments that squeeze cash timing: payroll, bonuses, supplier terms, loans, late-paying clients | "This is like an ATM" |
| C | faces a big decision in the next year (equipment, a location, a big stock buy) with nobody to model it; the accountant only looks back | "My numbers are the same every month" |

Micro, small and medium businesses are 99.5% of all businesses in Latin America and the Caribbean and about 60% of its jobs (Inter-American Development Bank, 2026). The owner decides alone, which makes the sale simple: no procurement, no finance team.

Who would not pay: cash-only businesses with no records, flat and predictable businesses (a laundromat, a salon), businesses whose finance is already covered, franchises that don't control their data, owners with no plans to grow, and the smallest shops ("that's for big businesses"). One gate applies even to good fits: trust. "Nobody connects to my bank" is why the app reads files the owner uploads and never connects to a bank.

## What they pay

Tiered monthly subscription (software as a service), in US dollars. The owner pays; the price is set by what interested owners said they would pay, not by our costs.

| Tier | Price / month | Per year | What it includes | For whom |
|---|---|---|---|---|
| Lite | $19 | $228 | manual input, alerts | owners with two of the three characteristics |
| **Core** | **$39** | **$468** | statements in, forecast, early-warning alerts, tested fixes, what-ifs, suggestions | **the target owner (what the app does today)** |
| Pro | $79 | $948 | several locations, accountant view, saved scenarios | multi-location owners and wholesalers |

Why $39:

- **It sits just under what owners said.** The median an interested owner would pay was about $41 a month (up to $95). $100 a month was tested and only 3 of 67 came close, all with several locations or wholesale clients, which is who Pro is for.
- **It is small next to the problem it prevents.** A year of Core is $468, less than one month's payroll for a business with two employees on the minimum wage. A single missed or late payroll (or a supplier paid late, or an emergency loan at a bad rate) costs more than the subscription.
- **It stays inside the range owners already pay for software.** Siigo charges about $3–60 a month and Alegra up to $50, so $39 is a familiar number, well below an accountant ($95–205).

Plus partner revenue, with the channels that offered to distribute it: a bank's co-branded offer paid per small-business seat (a bank SME manager: "if the client arrives with a projection, the loan gets approved in half the time"), a POS or e-invoicing marketplace add-on on revenue share, and an accountant referral programme. A free trial runs on the owner's own data; the example businesses let anyone try it with nothing uploaded. Banks have a reason to pay: one owner told us their bank "always says yes when I don't need it and asks for projections when I do", and Aheadly is that projection.

## Why owners would choose it

The research weighted nine decision criteria: ease of use and price are the must-haves (40% of the weight), auto data capture, plain language, proactive advice and forecasting are the value drivers (40%), and tax compliance, trust and industry fit are the credibility (20%). Today's alternatives, rated by owners:

| Alternative | Weighted score (1–5) | What it is for |
|---|---|---|
| Treinta (free bookkeeping app) | 3.22 | simple and free, looks back |
| Bank app | 3.18 | balances and credit |
| POS (e.g. Loggro) | 3.15 | operations and sales reports |
| Accountant (contador) | 3.05 | compliance, trusted, looks back |
| AI chat (ChatGPT) | 3.02 | general assistant, not connected to the data; "I had to type everything and I wasn't sure it was right" |
| Alegra, Siigo (accounting, e-invoicing) | 2.78, 2.45 | tax compliance; both added AI features in 2026 |
| Sheets / Excel | 2.22 | "I built my own Excel model because nothing I use tells me what's coming" |

Nobody scores above 3 of 5 on forecasting or proactive advice. The easy-and-cheap corner is crowded by free tools, so Aheadly matches them on ease and price and wins on foresight: warnings and tested fixes about what is coming, in plain words, from data the owner already has. Aheadly's target: 5 on ease, 4 on price, 5 on the four value drivers, "good enough" on compliance and trust (it complements the accountant and the accounting software rather than replacing them). Prices for comparison: Siigo about $3–60 a month, Alegra free to $50, an accountant $95–205.

Risks the model must manage: Siigo, Alegra or a POS vendor adding forecasting (they hold the data and the relationship: integrate early, partner, move faster); free tools adding simple alerts (stay ahead on the quality of the advice); trust (read-only, manual upload, show the assumptions behind every number).

## Cost side

The marginal cost per owner is small. The forecast runs on our own server; the only metered cost is the language model, which writes words from numbers the code has already worked out. Gemini's flash-lite model is free on the tier the demo uses; with Claude a chat question costs about one cent (README, "Providers, rate limits and cost"), so even a very active owner costs well under a dollar a month in AI, under 3% of the Core price. The real costs are hosting, support and the sales channels, which is why partner channels matter more than ads.

## What the pitch promises and what the app does today

| The pitch says | The app today | Note |
|---|---|---|
| Connects to POS, e-invoicing and the bank (read-only) | Reads bank statements (CSV / Excel) and the owner's own files | Trust-gate friendly; live connections are long-term roadmap |
| Warns early, by WhatsApp | Alerts inside the app during a visit | WhatsApp check-in is long term (Milestone III report, next steps) |
| Plain Spanish | English only (`copy.py` has the hook for es-CO) | Known limitation |
| Core: forecast, alerts, what-if | Built, plus suggestions, stress tests and the financing helper | Core is what the demo shows |
| Pro: several locations, accountant view | Not built | Roadmap |
| Monthly subscription with saved accounts | One-time visit plus *Download / Load my data* | Login evaluated in `docs/PERSISTENCE_EVALUATION.md` |
| Latin America | Forecast holidays are Colombia's for every business | Roadmap issue 40 |
| Three paid tiers | No payments or plan limits; everything is free in the demo | Billing comes with saved accounts |

Two more owner quotes from the research deck, anonymised, that sum up why they would pay: "My accountant tells me in March what happened in January; I need to know in January what will happen in March" (bakery-café); "Everything is already in the system; nobody tells me what it means for next month" (pharmacy).
