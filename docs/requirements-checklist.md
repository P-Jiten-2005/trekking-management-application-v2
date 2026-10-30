# requirements-checklist.md

Every requirement from `problem-statement.md`. Mandatory unless the spec marks it optional or recommended. Status values: not started, in progress, done, tested, dropped. If this file conflicts with problem-statement.md, the problem statement wins.

## Stack and rules
| ID | Requirement | Type | Status | Notes |
|---|---|---|---|---|
| S1 | Flask for the API | Mandatory | in progress | M2: first API routes |
| S2 | VueJS for the UI (CLI only if required) | Mandatory | in progress | D-006: CDN, no router, no .vue files; D-021: hash view switcher |
| S3 | Jinja2 only for the entry point, not for UI | Mandatory | in progress | Check monthly_report.html (email body) against this |
| S4 | Bootstrap only, no other CSS framework | Mandatory | in progress | |
| S5 | SQLite only | Mandatory | tested | D-015: plain sqlite3; M1 |
| S6 | Redis for caching | Mandatory | not started | |
| S7 | Redis and Celery for batch jobs | Mandatory | not started | |
| S8 | Everything runs on the local machine | Mandatory | not started | SMTP needed for email demo (D-007); local Vue and Bootstrap copies (D-024) |
| S9 | No library beyond the listed stack | Mandatory | in progress | D-019; D-042: stdlib token, no PyJWT. M1 uses Flask and werkzeug only |
| S10 | Database created in code, no manual tools | Mandatory | tested | M1: init_db() on startup (D-035) |

## Authentication
| ID | Requirement | Type | Status | Notes |
|---|---|---|---|---|
| A1 | Users can register and log in | Mandatory | tested | M2: register and login |
| A2 | Admin and staff log in only, no registration | Mandatory | tested | M2: register always creates role 'user'; admin/staff only log in |
| A3 | Exactly one Admin, created in code | Mandatory | tested | M1: one_admin index plus INSERT OR IGNORE (D-047) |
| A4 | Role-based access control (session, token or JWT) | Mandatory | tested | M2: stdlib HS256 JWT, login_required(role), status checked every request |
| A5 | Unified user model for all roles | Mandatory | tested | M2: one users table, role column read by login_required |

## Admin
| ID | Requirement | Type | Status | Notes |
|---|---|---|---|---|
| AD1 | Dashboard: total treks, total users and staff, total bookings | Mandatory | not started | |
| AD2 | Create, update, remove trek routes | Mandatory | tested | M3: create, update, delete (only if no bookings, D-030), approve |
| AD3 | Add a new trek staff | Mandatory | tested | M4: create with Admin-typed password (D-060), staff_profile in the same transaction; D-026, D-032 |
| AD4 | Manage staff | Mandatory | tested | M4: list and edit (D-061); deactivate and blacklist in M8 (AD8) |
| AD5 | Assign staff to treks | Mandatory | tested | M4: assign endpoint, reassign replaces, trek table shows the name (D-062) |
| AD6 | View and manage all users, staff, treks | Mandatory | in progress | M3: treks done; M4: staff done; trekker users in M8 and M9 |
| AD7 | Search users, staff, treks | Mandatory | not started | |
| AD8 | Deactivate or blacklist users and staff | Mandatory | not started | |
| AD9 | View all bookings | Mandatory | not started | |
| AD10 | View reports and trekking statistics | Mandatory | not started | D-017: numbers and tables, no charts |
| AD11 | View all historical trekking data | Mandatory | not started | |

## Trek staff
| ID | Requirement | Type | Status | Notes |
|---|---|---|---|---|
| ST1 | Log in only after Admin creates them | Mandatory | tested | M4: Admin creates the account (role staff); registration can only make role user |
| ST2 | Dashboard: assigned treks and registered users per trek | Mandatory | not started | |
| ST3 | Update trek slots | Mandatory | not started | D-010, D-022 |
| ST4 | Update trek status (Open / Closed) | Mandatory | not started | D-011, D-016 |
| ST5 | View and manage participant list | Mandatory | not started | |
| ST6 | Mark trek as started / completed | Mandatory | not started | D-009, D-016, D-033 |
| ST7 | Only the assigned staff can manage a trek | Mandatory | not started | |

## User (trekker)
| ID | Requirement | Type | Status | Notes |
|---|---|---|---|---|
| U1 | Self-register | Mandatory | tested | M2 |
| U2 | Log in | Mandatory | tested | M2 |
| U3 | Edit profile | Mandatory | not started | D-031: name and phone |
| U4 | Dashboard: available treks, booked treks, trek status | Mandatory | not started | |
| U5 | View approved/open treks | Mandatory | not started | |
| U6 | Search and filter treks by difficulty, location, duration | Mandatory | not started | D-028: duration derived from dates |
| U7 | Book treks | Mandatory | tested | M5: book_trek with BEGIN IMMEDIATE, Open only (R2), one active booking (R3), slots (R1) |
| U8 | View booking status | Mandatory | tested | M5: My bookings page, Active section with status badges |
| U9 | View trekking history | Mandatory | tested | M5: My bookings page, History section (Cancelled rows kept) |

## Business rules
| ID | Requirement | Type | Status | Notes |
|---|---|---|---|---|
| R1 | Prevent overbooking beyond available slots | Mandatory | tested | M5: slot check and insert in one BEGIN IMMEDIATE transaction (D-022) |
| R2 | Allow booking only when trek status is Open | Mandatory | tested | M5: 400 for any other status. Staff set Open in M6; tests set it with SQL |
| R3 | Prevent duplicate booking of the same trek | Mandatory | tested | D-029: partial unique index (M1) plus the 409 check in book_trek (M5), with the index's IntegrityError also answered 409 |
| R4 | Keep complete trekking history per user | Mandatory | tested | M5: cancel sets Cancelled and never deletes; D-029, D-030, D-033 |
| R5 | Search and filter treks | Mandatory | not started | |

## Celery jobs
| ID | Requirement | Type | Status | Notes |
|---|---|---|---|---|
| J1 | Daily reminder to users about upcoming treks (start date, instructions), at a chosen time | Mandatory | not started | D-007: email per user; D-027: instructions column |
| J2 | Monthly report to Admin on the 1st: treks conducted, users participated, popular treks, sent by email | Mandatory | not started | D-014: HTML only; D-033: participants = Completed bookings |
| J3 | CSV export of booking history (User ID, Trek Name, Location, Booking Status, Dates), triggered from the user dashboard, async, alert when done | Mandatory | not started | D-020, D-019 (stdlib csv) |

## Caching
| ID | Requirement | Type | Status | Notes |
|---|---|---|---|---|
| C1 | Redis cache for frequently accessed treks | Mandatory | not started | |
| C2 | Cache expiry | Mandatory | not started | |
| C3 | Optimize API response times | Mandatory | not started | |

## Recommended / optional
| ID | Requirement | Type | Status | Notes |
|---|---|---|---|---|
| O1 | Well-designed PDF monthly report | Optional | dropped | D-014: HTML only |
| O2 | ChartJS charts (popular treks, participation) | Optional | dropped | D-017 |
| O3 | Single responsive UI for mobile and desktop | Optional | not started | |
| O4 | Add to desktop feature | Optional | not started | |
| O5 | Frontend validation on all form fields | Optional | not started | |
| O6 | Backend validation in the APIs | Optional | not started | |
| O7 | Responsive styling with Bootstrap | Optional | not started | |
| O8 | Notifications for booking confirmation / cancellation | Optional | not started | |
| O9 | Basic payment simulation | Optional | not started | No payment_status column yet (db-schema.md) |
| O10 | Any other relevant trekking feature | Optional | not started | |

## Evaluation deliverables
| ID | Requirement | Type | Status | Notes |
|---|---|---|---|---|
| E1 | Project report, at most 5 pages | Mandatory | not started | |
| E2 | Student details | Mandatory | not started | |
| E3 | Project details: question statement and approach | Mandatory | not started | |
| E4 | AI/LLM declaration, with extent of use | Mandatory | not started | Course doc link missing from the copy |
| E5 | Frameworks and libraries used | Mandatory | not started | |
| E6 | ER diagram with all tables and relations | Mandatory | not started | db-schema.md "Relations" section |
| E7 | API resource endpoints | Mandatory | not started | |
| E8 | Drive link of the presentation video | Mandatory | not started | |
| E9 | Show basic understanding of the submitted code (viva) | Mandatory | not started | |
