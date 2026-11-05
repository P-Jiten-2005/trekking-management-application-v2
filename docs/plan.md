# plan.md

One milestone at a time: build, test, then stop. Each milestone is a vertical slice (backend plus the matching frontend), so each one can be demoed and defended on its own. plan.md is the automation queue (D-038): the first milestone not done is the next job, and a run builds it only when every earlier milestone has Reviewed = yes (D-037).

Status values: not started, in progress, done, blocked. Reviewed: yes / no (set when the user confirms, Q-043).

| # | Milestone | Covers (requirements-checklist IDs) | Blocked by | Status | Reviewed |
|---|---|---|---|---|---|
| M0 | Docs: problem-statement, db-schema.md (approved, D-036). api-spec.md, backend.md and frontend.md are written per milestone. prd.md and architecture.md dropped (D-043) | all | none | done | yes |
| M1 | Project setup: config, database connection, table creation on startup (plain sqlite3, D-035), the single Admin. Flat backend/ (D-034) | S1, S5, S10, A3 | none | done (6 tests pass, 2026-10-21) | yes (D-050) |
| M2 | Authentication: register, login, logout, stdlib HS256 token (D-042), roles, deactivated/blacklisted checks, frontend login and register | A1, A2, A4, A5, U1, U2 | none | done (10 tests + browser check, 2026-10-21; 16 tests pass on the user's machine, 2026-10-30) | yes (2026-10-30) |
| M3 | Treks (Admin): create, update, remove, status approval, frontend admin trek pages. Endpoints D-053, sidebar UI D-054 | AD2, AD6 | none (endpoints and UI decided 2026-10-30) | done (25 tests pass, browser check desktop and phone, 2026-10-30) | yes (2026-10-30) |
| M4 | Staff management: create staff (Admin sets the password, D-060), list and edit staff (D-061), assign staff to treks through a separate assign endpoint (D-062) | AD3, AD4, AD5, ST1 | none (details confirmed, D-063) | done (35 tests pass, browser check desktop and phone, 2026-10-30; 35 tests pass on the user's machine) | yes (2026-10-30) |
| M5 | Booking: book, cancel, history, all booking rules | U7, U8, U9, R1, R2, R3, R4 | none (details confirmed, D-066) | done (47 tests pass, browser check desktop and phone, 2026-10-30) | yes (2026-11-05) |
| M6 | Staff features: dashboard, slots, Open/Closed, participants, started/completed | ST2 to ST7 | none (details confirmed, D-068) | done (60 tests pass, browser check desktop and phone, 2026-11-05) | yes (2026-11-05) |
| M7 | User dashboard and profile | U3, U4, U5 | none (details confirmed, D-070) | done (67 tests pass, browser check desktop and phone, 2026-11-05) | yes (2026-11-05) |
| M8 | Search and filter, admin search | U6, R5, AD7, AD8 | none | not started | no |
| M9 | Admin dashboard, stats (numbers and tables), all bookings, history | AD1, AD9, AD10, AD11 | none | not started | no |
| M10 | Redis caching | C1, C2, C3 | local Redis check (Q-042) | not started | no |
| M11 | Celery: CSV export | J3 | none | not started | no |
| M12 | Celery: daily email reminder | J1 | SMTP setup (Gmail app password) | not started | no |
| M13 | Celery: monthly report (HTML only, D-014) | J2 | SMTP setup | not started | no |
| M14 | Validation pass and responsive polish | O3 to O8 | none | not started | no |
| M15 | Project report, ER diagram, video | E1 to E9 | all above | not started | no |

## Notes
- Milestones are ordered so every later one only uses things already built.
- Deadline confirmed 2026-10-30: this weekend, 31 Oct to 1 Nov (D-059). The old day-by-day target (set 2026-10-21) no longer applies. Batches approved the same day (D-064), see below.
- Payment simulation (O9) stays optional. It is built only if time allows.
- PDF report (O1) is dropped (D-014). ChartJS charts (O2) are dropped (D-017).

## Batches (D-064)
| Batch | Milestones | Needs before it starts |
|---|---|---|
| 1 | M4 staff, M5 booking | nothing extra |
| 2 | M6 staff features, M7 user dashboard and profile | nothing extra |
| 3 | M8 search and deactivate, M9 admin dashboard and stats | nothing extra |
| 4 | M10 Redis cache, M11 CSV export | local Redis via Docker or WSL (Q-042) |
| 5 | M12 daily reminder, M13 monthly report | SMTP (Gmail app password) |
| 6 | M14 polish, M15 report and video | everything above |

Inside a batch each milestone is still built, tested and reviewed in order (D-037). Optional features are cut first; mandatory requirements are never cut.
