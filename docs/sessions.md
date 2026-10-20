# sessions.md

One entry per session, newest first. Each entry: what was done, files changed, decisions, open questions, next step.

## Session 2: 2026-10-20 to 2026-10-21
**Done**
- Answered all schema questions; db-schema.md written and approved (D-026 to D-036).
- Recorded the full CODE STYLE rules (D-025) in CLAUDE.md.
- Audited this session against the instructions: Project files had been rewritten without a fresh read (checked against Session 1 originals, nothing lost), raised questions had not been logged, and the automation proposal conflicted with "build, test, then stop". All fixed or decided (D-037).
- Set up automation on the capstone pattern without Kaggle (D-037 to D-041): private repo created by the user, docs moved into `docs/`, AUTOMATION.md and AUTOMATION_LOG.md written, 2-hourly scheduled check.
- Built and tested M1 (project setup): config.py, db.py, init_db.py, app.py, 6 unittest tests passing.
- Replaced PyJWT with a stdlib token (D-042). Dropped prd.md and architecture.md (D-043).

**Files changed:** all docs (moved into the repo's docs/), new AUTOMATION.md, AUTOMATION_LOG.md, features/project-setup.md, backend/ M1 files, .gitignore.

**Open questions:** Q-042 (your OS and Redis), Q-043 (how to mark reviewed), Q-044 (two public trekking repos).

**Next step:** You review M1 (features/project-setup.md, then the code) and answer the 3 viva questions. Once M1 is marked reviewed, the next scheduled run builds M2 (authentication).

## Session 1: 2026-10-14
**Done**
- Added `problem-statement.md` (formatted copy of the course spec) to the Project and the CLAUDE.md index.
- Compared the frontend.md and backend.md drafts against the spec and found conflicts (CSV button location, status transitions, "started", slots, CDN vs CLI, Jinja2, webhook behaviour).
- Took decisions D-006 to D-024: CDN with no router and no .vue files, email reminders, HTML-only monthly report (PDF dropped), `started_at`, derived slots computed on read, Admin approves, JWT with PyJWT, plain sqlite3, full trek status transitions, no ChartJS, allowed libraries, CSV button on the user dashboard, hash view switcher, local copies of Vue and Bootstrap.
- Re-read the spec file: it never requires `.vue` files, and it allows JWT as one of three auth options.
- Created `requirements-checklist.md`, `plan.md` and this file.
- Raised five schema questions (Q-024 to Q-028) needed before db-schema.md. Found a bug in the backend.md draft: the unique constraint on (user_id, trek_id) blocks rebooking after a cancellation (Q-027).

**Files changed:** problem-statement.md, CLAUDE.md, decisions.md, open-questions.md, requirements-checklist.md, plan.md, sessions.md.

**Not yet updated:** backend.md and frontend.md. They are waiting on db-schema.md and api-spec.md, so each can be rewritten once.

**Open questions:** Q-024, Q-025, Q-026, Q-027, Q-028. Pending user action: confirm PyJWT on the course forum (D-023).

**Next step:** Answer Q-024 to Q-028, then write db-schema.md, then api-spec.md, then prd.md, architecture.md and the rewritten backend.md and frontend.md. No code yet.
