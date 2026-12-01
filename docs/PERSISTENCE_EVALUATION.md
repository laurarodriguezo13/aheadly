# Login and saved data: evaluation (2026-12-01)

**Question.** Should the final version keep each owner's data between visits, with a login, and should that store be Supabase?

**Answer.** Not for the course submission. The app keeps its one-visit design with *Download / Load my data* as the way back (DECISIONS #17, #53). The smallest safe way to add a login later is one saved `.aheadly` file per signed-in owner; rewriting the database layer for a hosted Postgres is not worth its risk. Both need the AI key on a paid tier first. DECISIONS #70.

## What the app does today

- Every visitor gets an empty in-memory SQLite database (`aheadly/core/session.py::new_repository` returns `Repository(":memory:")`; `aheadly/ui/bootstrap.py::get_core` keeps it in `st.session_state`). Nothing is written to disk; closing the tab, *Delete my data now* or an update of the app wipes it.
- The owner comes back with a file: `Download my data` writes everything about the business (13 tables, versioned, checked before it is loaded) into one `.aheadly` file, about 100–300 KB (`aheadly/core/data_file.py`, `aheadly/core/areas/files.py`, `aheadly/ui/my_data.py`).
- There is no login code anywhere, and no Supabase, Postgres or SQLAlchemy dependency.
- The Privacy page promises that nothing is kept after the visit (`aheadly/ui/views/privacy.py`, `copy.py`), and `tests/test_privacy.py` pins that wording.
- The live site's Gemini key is on Google's **free tier**, whose terms let Google keep and read what it receives (roadmap issue 38). That is acceptable for made-up businesses only.

## The two ways to add a login

### A. One saved file per owner (recommended, after the course)

Sign in with Streamlit's own `st.login()` / `st.user` (an OpenID Connect provider such as Google, configured in the app's secrets under `[auth]`; needs the `Authlib` package). When a signed-in owner arrives, fetch their `.aheadly` file from a **private** Supabase Storage bucket (or a `bytea` row) keyed by `st.user.sub`, and load it with the existing `load_data()`; save it back with `export_data()` on a *Save* button or when a hash of the export changes.

| What changes | Where |
|---|---|
| Fetch on sign-in, delete on *Delete my data* | `aheadly/ui/bootstrap.py::get_core`, `reset_core` |
| Get / put / delete of one blob | new `aheadly/data/user_store.py` (`httpx` or the `supabase` client) |
| Save button or debounced autosave | `aheadly/ui/my_data.py` |
| Settings: Supabase URL and service key, auth on/off | `aheadly/config.py`, `.env.example`, Streamlit secrets |
| Privacy wording and tests | `aheadly/ui/views/privacy.py`, `copy.py`, `tests/test_privacy.py`, `tests/test_my_data.py` |

`Repository`, `AppCore` and the file format do not change. **Effort: about 12–20 hours.** Risks: last write wins if the owner has two tabs open; Supabase's row-level security keys off Supabase Auth, not Streamlit's login, so the scoping is enforced in app code with the service key (the bucket must be private and the path derived only from `st.user`); loading an example must never overwrite a signed-in owner's saved data (`FilesMixin.example()` tells them apart).

### B. A hosted Postgres behind `Repository` (not recommended now)

`aheadly/data/repository.py` is the only SQL (about 110 statements: 82 call sites, `schema.sql`, three migrations) and it is SQLite through and through: `?` placeholders, `INSERT OR IGNORE`, `PRAGMA user_version` and `PRAGMA table_info`, `instr()`, `cursor.lastrowid` in six places, `executescript`, `pandas.read_sql_query` on a raw connection, explicit ids in `import_tables`. All of it would change, plus a `user_id` column on every table.

The bigger problem is that the code assumes one business per database: `reset()` and `import_tables()` run `DELETE FROM` on every table, `get_business()` takes the first row, several methods look a row up by id alone, and `transactions.external_id` is unique across the whole table. On a shared database each of those would read or destroy another owner's data until it is scoped by owner. The 486 test functions build an in-memory SQLite; they would need a Postgres container or a dual backend. Each Streamlit rerun makes about 200 repository calls, so a network database would also slow every page.

**Effort: 40–80 hours, plus hosting cost and ongoing operations.** The one argument for it, several owners or an accountant sharing one database, is a long-term item (roadmap §6), and option A's files can be migrated into it later.

## What both need before any real owner's data is kept

1. **The AI key on a paid tier** (billing on for the key's Google Cloud project, `LLM_PAID_TIER=true` in the secrets), so the provider's terms no longer allow it to keep what it receives.
2. **New privacy promises**: who stores the data (Supabase, region), how long, encryption at rest, sign-in and sign-out, and *Delete my data now* deleting the stored copy too. Today's "nothing is kept after the visit" would be false.
3. A rehearsed recovery path: a saved file that fails its checks must leave the owner's last good copy untouched.

## Decision for the submission

Keep the one-visit design. In the demo, *Download my data* at the end of frame 6 is the saved-state story, and the login is the first item of the next-steps roadmap (`docs/MILESTONE3_FINAL.md`). The team's call on Supabase is "yes, as the store for option A", not "yes, as the database".
