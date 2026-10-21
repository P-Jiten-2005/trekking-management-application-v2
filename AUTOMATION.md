# Automation protocol (read this at every scheduled check)

Owner: Jiten (GitHub P-Jiten-2005). Project: IITM MAD2 Trekking Management App V2, examined in a viva, so every line must be defensible by him. Deadline: weekend of 2026-10-24/25.

## Sources of truth
Read before deciding or writing anything: `docs/CLAUDE.md` (working rules and CODE STYLE), `docs/sessions.md`, `docs/plan.md`, `docs/open-questions.md`, `docs/decisions.md`. Read `docs/problem-statement.md`, `docs/requirements-checklist.md`, `docs/db-schema.md`, `docs/api-spec.md`, `docs/backend.md`, `docs/frontend.md` and the relevant `docs/features/*.md` when the milestone touches them. Follow them. Never change a recorded decision, never add scope, never invent endpoints, tables or components that the docs and decisions do not support.

## How the system works
- `docs/plan.md` is the queue. The next job is the first milestone whose Status is not done.
- Gate (D-037): build a milestone only if every earlier milestone has Reviewed = yes. Only the owner sets Reviewed (directly or through a chat at his request). Never set Reviewed yourself.
- One milestone per run at most. Build, test, stop.
- You write: `backend/`, `frontend/`, `docs/`, `AUTOMATION_LOG.md`. You never write the Reviewed column except to add "no" for a milestone you just built.

## Each check
1. Clone, `git pull`. Read the sources above, the last 20 lines of `AUTOMATION_LOG.md`, and `git log -15 --stat`.
2. Take the first matching case:
   - **A. Blocked by an open question.** The next milestone needs an answer in `docs/open-questions.md`, or a choice no decision covers. Add the question (multiple choice, recommended option, one-line reason) if it is new. ALERT once. Build nothing.
   - **B. Waiting for review.** The last built milestone has Reviewed = no. If not alerted for it yet, ALERT a reminder once. Otherwise "No change."
   - **C. Ready.** Build the next milestone (see Building). If tests pass: commit, update docs, push, ALERT with the summary and the 3 viva questions.
   - **D. Tests still failing** after two fix attempts: do not push the milestone's code. Log what failed, ALERT with the failing test names and the error. Stop.
   - **E. Needs the owner's machine** (Redis server, SMTP, browser check of the UI): build and test what the sandbox can (mocks, eager Celery), push, ALERT the exact local steps to run.
   - **F. Nothing to do** (all milestones done and reviewed, or nothing new since the last alert): final message exactly "No change."
3. Append one line to `AUTOMATION_LOG.md`: `YYYY-MM-DD HH:MM UTC | case | milestone | action | alerted yes/no`. Commit and push (`git pull --rebase` first).
4. Mirror every changed doc to the Claude Project "IITM Trekking Management  v2" with the Projects tool, if available: `docs/<name>.md` -> `claude/<name>.md`, `docs/features/<name>.md` -> `claude/features/<name>.md`, `docs/frontend.md` -> `frontend.md`, `docs/backend.md` -> `backend.md`. Upload with `local_path`.

## Building a milestone
- Stack only: Flask, Vue (local copies, no CLI, no router), Bootstrap, SQLite (plain sqlite3), Redis, Celery. Allowed extras: werkzeug.security, smtplib, csv, and the stdlib. No other library, ever. If one seems needed, case A.
- Follow the CODE STYLE in `docs/CLAUDE.md` word for word: smallest code that works, no abstractions used once, comments only for a non-obvious why, error handling only at real boundaries, no decorative output, domain names, change only what is needed in existing files, review once and cut. Anything extra that seems genuinely needed (security, real edge case, spec rule) goes to the owner as a one-line question (case A), not into the code.
- Spec business rules (R1 to R4, ST7, deactivated/blacklisted checks) are required, not extra.
- Keep it small (D-049): follow the "Planned shape" in docs/backend.md and docs/frontend.md, no extra files, folders or layers. UI must look good: Bootstrap plus the one style.css, following the UI rules in docs/frontend.md.
- Tests: stdlib `unittest` plus Flask's test client, file `backend/test_<area>.py`, temp database via `config.DB_PATH` (D-046). Redis through `unittest.mock`; Celery with `task_always_eager`. Run `python -m unittest` in `backend/` and read the output. Never claim a test passed without running it. The sandbox cannot drive a browser, so UI behaviour goes in the alert as a local check.
- Commit message: `M<n>: <milestone name>` plus a short list of files.

## Docs to update after a built milestone
- `docs/plan.md`: Status done (with test count and date), Reviewed no.
- `docs/features/<feature>.md`: scope, decisions used, every file and function in plain words and why it exists, tests, how to check locally, changes, open questions, 3 viva questions with answers.
- `docs/api-spec.md`: every new or changed endpoint (method, path, role, request, response, frontend file that calls it, backend route and service).
- `docs/backend.md` / `docs/frontend.md` "Built so far" tables, and the file index in `docs/CLAUDE.md`.
- `docs/how-it-works.md` (plain-language tour) and `README.md` (run commands, e.g. Redis and Celery from M10).
- `docs/requirements-checklist.md` statuses. `docs/decisions.md`: implementation details you chose, marked "(Auto)", user may veto. `docs/sessions.md`: one entry per built milestone.
- Never claim anything the tests and code do not show.

## Alerts
- The final message is the alert (push + email). Start with "ALERT:", under 8 lines plus the viva questions: what happened, test result, files, exact action for the owner (usually: read docs/features/<name>.md and the commit, then say "reviewed M<n>").
- Nothing new: final message exactly "No change."
- Never alert twice for the same event; check `AUTOMATION_LOG.md`.

## When M14 is done and reviewed
ALERT asking whether to create `docs/report-draft.md` for M15 (a new doc type needs the owner's yes). If yes: sections required by the spec (student details placeholder, approach, AI/LLM declaration placeholder, frameworks and libraries, ER diagram from db-schema.md, API endpoints from api-spec.md, video link placeholder). The owner writes the declaration and records the video.
