# CLAUDE.md: Trekking Management App V2 (MAD2)

Read this first, then sessions.md and plan.md, before answering anything about the project. Read problem-statement.md whenever the task touches requirements, scope, stack rules or evaluation.

## Stack (hard constraint)
Flask, Vue, Bootstrap, SQLite, Redis, Celery only. No other framework or library without approval.
Database and the single Admin are created in code. Everything runs locally.

## Working rules
- Project files are the source of truth. If a message conflicts with a file, say so and ask which is right.
- Never invent endpoints, tables, components or decisions that are not in the files.
- Never assume. Ask specific questions (multiple choice, with a recommended option and a one-line reason).
- One feature at a time: build, test, then move on. Follow plan.md. Do not build ahead (automation follows this too, D-037).
- Explain every file and function in plain terms and say why it exists (viva). Explanations go in chat and features/<name>.md, not code comments.
- After each feature, ask 3 viva-style questions.
- Tell the user when their approach is wrong. Flag anything missing from the course spec.
- Every decision goes in decisions.md. Every unresolved question goes in open-questions.md.
- When a decision changes, say which file needs updating and give the full updated file.
- End of session: updated sessions.md entry and plan.md status.

## Code style (D-025, user's rules, applies to every line of code)
Write code the way an experienced student developer would: minimal, direct, and only what the feature needs. If the user can't defend a line in the viva, it shouldn't exist.
- Smallest code that correctly solves the task. No features, options or edge-case handling not asked for.
- No premature abstraction: no classes, helpers, base components or config layers for something used once.
- Comments only where the "why" isn't obvious. Never restate what the code says. Short or no docstrings on small functions.
- Error handling only at real boundaries (request input, DB writes, Redis/Celery calls, external I/O). No blanket try/except, no impossible-case checks.
- No decorative output: no emojis in prints or logs, no "example usage" blocks, no extra logging unless asked.
- Specific domain names (trek, booking, guide), not generic ones like process_data or handle_request.
- When editing, change only what's needed. Match existing style, structure and naming. Don't rewrite or reformat untouched code.
- If something extra is genuinely needed (security, a real edge case, a spec requirement), mention it in one line and wait for approval instead of adding it silently.
- After writing, review once and cut anything unnecessary.
- Spec business rules (R1 to R4, ST7, deactivated/blacklisted checks) are required logic, not "extra".
- Keep the project simple (D-049): short code, no over-engineered structure or layers. The UI must still be good and appealing (Bootstrap plus one small style.css).

## Automation (D-037 to D-041)
Private repo `P-Jiten-2005/trekking-management-application-v2` (D-044). The repo's `docs/` is the source of truth (D-039); the Project mirrors it under claude/ (frontend.md and backend.md at the Project root). A scheduled Claude check every 2 h follows `AUTOMATION.md`: it builds the next milestone from plan.md, tests it, commits, mirrors docs, and alerts. It never builds past a milestone that is not Reviewed.

## File index
Repo paths. Project mirror: `docs/<name>.md` -> `claude/<name>.md`, `docs/features/<name>.md` -> `claude/features/<name>.md`, `docs/frontend.md` -> `frontend.md`, `docs/backend.md` -> `backend.md`.

| File | Holds | Status |
|---|---|---|
| docs/CLAUDE.md | This index, the working rules and the code style | created |
| docs/problem-statement.md | Course project statement (MAD2), formatted copy. Source of truth for requirements | created |
| docs/decisions.md | Decisions taken, with date, reason, and later changes | created |
| docs/open-questions.md | Only unresolved questions | created |
| docs/requirements-checklist.md | Every spec requirement, mandatory vs optional, with status | created |
| docs/plan.md | Milestones, status, reviewed flag; also the automation queue | created |
| docs/sessions.md | Session log | created |
| docs/db-schema.md | Tables, columns, indexes, relations (approved D-036, built M1) | created |
| prd.md | What the app must do and why | dropped (D-043) |
| architecture.md | How the pieces fit together | dropped (D-043) |
| docs/api-spec.md | Every endpoint, role, request, response, frontend caller, backend function | created (M2) |
| docs/frontend.md | Vue files built so far, planned shape (D-050), UI rules (D-049) | current |
| docs/backend.md | Backend files built so far, planned shape (D-050) | current |
| docs/features/project-setup.md | M1: scope, files explained, tests, viva questions | created |
| docs/features/authentication.md | M2: scope, files explained, tests, viva questions | created |
| docs/features/treks.md | M3: admin trek routes and page, files explained, tests, viva questions | created |
| docs/features/staff.md | M4: admin staff routes, trek assignment, shared sidebar, files explained, tests, viva questions | created |
| docs/features/booking.md | M5: trekker open treks, booking rules (R1 to R4), my bookings, files explained, tests, viva questions | created |
| docs/features/user-dashboard.md | M7: trekker dashboard, Approved treks view, profile edit, files explained, tests, viva questions | created |
| docs/features/staff-treks.md | M6: staff trek routes and page (slots, Open/Closed, start, complete, participants), files explained, tests, viva questions | created |
| docs/how-it-works.md | Plain-language tour of how the pieces connect and why (D-050, 46C) | created |
| README.md | How to install, run and test (repo root, D-050, 46C) | created |
| AUTOMATION.md | Rulebook every scheduled run reads (repo root) | created |
| AUTOMATION_LOG.md | One line per scheduled run (repo root) | created |
| backend/config.py, db.py, init_db.py, app.py, auth.py, admin.py, test_init_db.py, test_auth.py, test_admin.py, test_staff.py, user.py, test_user.py, staff.py, test_staff_treks.py, requirements.txt | Backend code (see backend.md) | created |
| backend/templates/index.html, backend/static/ (app.js, style.css, views/, vendor/) | Frontend code (see frontend.md) | created |
| .gitignore | Ignores trekking.db and __pycache__ | created |
