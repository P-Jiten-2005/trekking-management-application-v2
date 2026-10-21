# open-questions.md

Only unresolved questions. Once answered, the answer moves to decisions.md and the question is removed here.

| ID | Question | Options | Recommended | Blocks |
|---|---|---|---|---|
| Q-042 | Does Docker or WSL Redis still work on your Windows 11 machine? (OS answered: D-048) | A. yes, Docker Desktop with WSL2, B. WSL Ubuntu with redis-server, C. not set up / not sure | A or B; if C, set-up steps come with M10 (Friday) | M10 to M13 local checks |
| Q-043 | How do you mark a milestone reviewed (D-037)? | A. say "reviewed Mn" in any chat in this Project; that chat sets the Reviewed column in docs/plan.md and pushes, B. edit docs/plan.md yourself on GitHub | A: no git work for you | M2 (the gate) |
| Q-044 | Your existing repos `trekking-management-23f3001887` and `Trekking-23f3001887` are public. Are they course projects? | A. they are old/MAD1, leave them, B. make them private | Check the course rules: public repos of graded projects can be copied by others | none |
| Q-045 | Use Supabase instead of SQLite? | A. no, keep SQLite (D-015), B. switch to Supabase | A: the spec says "SQLite for database (no other database is permitted)", demos must run locally, and no other library is allowed. Supabase is hosted PostgreSQL with its own client library, so it breaks all three | none (asked 2026-10-21) |
| Q-046 | Which extra docs do you want? Your message mentioned an "additions dot" file, a database file and a backend file | A. `README.md` at the repo root: how to install and run everything (Flask now, Redis and Celery later), B. `docs/how-it-works.md`: plain-language tour of how the backend pieces connect and why, C. both, D. something else (say the name) | C: README is what the examiner opens first; how-it-works.md is your viva crib sheet. The database is already explained in db-schema.md | none |
| Q-047 | M2 login token: expiry and logout | A. token valid 24 h; logout = the frontend deletes the token (the server keeps no session), B. also keep a server-side list of logged-out tokens | A: smallest code; deactivated/blacklisted users are still blocked at once because every request checks users.status (D-013) | M2 |
| Q-048 | Approve the planned file shape in backend.md and frontend.md ("Planned shape" sections)? Backend: flat, 5 more files total (auth, admin, user, staff, tasks). Frontend: index.html, app.js, style.css, one JS file per screen | A. approve, B. change (say what) | A: smallest structure that still keeps each role's code in one place you can find in the viva | M2 |
