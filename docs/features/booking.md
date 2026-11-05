# features/booking.md (M5)

## Scope
A trekker sees the treks that are Open, books one (one slot), sees their own bookings split into Active and History, and cancels an active booking. A cancelled booking stays in the table with status Cancelled; the same trek can be booked again later as a new row. Covers U7, U8, U9, R1, R2, R3 and R4. The "Available treks" and "My bookings" pages are basic: the trekker dashboard, profile, search and filters come in M7 and M8.

**Note on trek status:** a trek only becomes Open when staff set it, and staff do that in M6. Until then, the booking routes and pages work only on treks that are set to Open directly in the database (the tests and the browser check do this with a SQL UPDATE). Nothing in M5 sets Open.

## Decisions used
D-022 (available slots computed on read), D-028 (duration derived from dates), D-029 (partial unique index, one active booking per user per trek, cancelled rows kept), D-030 and D-033 (history kept), D-054 (Bootstrap, current colours), D-058 (silent JSON read), D-064 (batch 1), D-066 (M5 routes, check order, BEGIN IMMEDIATE, cancel rules), D-067 (Auto details, see decisions.md).

## Backend, in plain words

All four routes are in `backend/user.py` behind `login_required("user")`: no token gives 401, an admin or staff token gives 403.

- `list_open_treks()`: one SQL query. Only treks with status `'Open'`, sorted by start date. `available_slots` is `total_slots` minus the Booked bookings for that trek (D-022). `duration_days` is computed from the dates (D-028). The fields a trekker needs are returned: id, name, location, difficulty, dates, duration, slots, description and instructions.
- `book_trek(trek_id)`: the booking rule. The order matters:
  1. `BEGIN IMMEDIATE` takes the database write lock before any check, so two bookings at the same time cannot both read "one slot left". This is what makes R1 safe.
  2. The trek must exist (404).
  3. Its status must be `'Open'` (400, R2).
  4. The user must not already have a Booked row for it (409, R3).
  5. A slot must be free (409 "full", R1).
  6. The INSERT adds a Booked row, then `commit()`.
  
  If the partial unique index (D-029) still refuses a duplicate, the `IntegrityError` is turned into the same 409 as step 4. `finally` always closes the connection; closing without a commit rolls back, so an early return changes nothing. Returns 201.
- `cancel_booking(booking_id)`: finds the booking only if it belongs to the caller (`WHERE id = ? AND user_id = ?`). Not found or someone else's gives 404 (the same answer, so nobody can probe other ids). A booking that is not Booked gives 400, so cancelling twice fails the second time. Otherwise it sets status `'Cancelled'`. The row is never deleted (R4). There is no date limit.
- `list_my_bookings()`: the caller's bookings joined with the trek name, location and dates, newest first (booking date, then id as the tie-break for bookings made in the same second).

`app.py` imports `user_bp` and registers it next to the admin and auth blueprints.

## Frontend, in plain words
- **`static/views/user_treks.js`** (`UserTreksView`): cards for the open treks, each with dates, duration, slots left, description, instructions and a Book button. The button is disabled when no slot is left. `book(trek)` posts to the book route, shows "Booked <name>. See My bookings." and reloads the list. An empty state appears when no trek is open.
- **`static/views/user_bookings.js`** (`UserBookingsView`): two sections. `active` is the Booked rows and `history` is everything else (Cancelled and Completed). Active rows have a Cancel button; history rows do not. `cancel(booking)` posts to the cancel route, shows the message and reloads. Each section has an empty state.
- **`static/app.js`**: the two pages are in the `views` map as `user-treks` and `user-bookings`. `route()` now also sends any non-trekker away from `#/user-*` pages (the same kind of guard as the admin pages).
- **`static/views/home.js`**: the trekker's home has "Available treks" and "My bookings" buttons.
- **`templates/index.html`**: loads the two new view files before `app.js`.

## Tests (47 pass: 6 M1, 11 M2, 8 M3, 10 M4, 12 M5; `python -m unittest` in backend/)
`backend/test_user.py`, same temp-database pattern as `test_staff.py`. Treks are created through the admin API and then opened with a direct SQL UPDATE, because staff cannot set Open until M6.
1. An admin token and a staff token get 403 on every user route; no token gets 401.
2. The list shows only Open treks, with `available_slots` and `duration_days`.
3. Booking works and reduces `available_slots` by one.
4. Booking a trek that is not Open gives 400.
5. Booking the same trek twice gives 409.
6. A full trek (1 slot) gives 409 to the second trekker.
7. Booking a missing trek gives 404.
8. Cancelling frees the slot again.
9. Cancelling someone else's booking gives 404, and the owner's booking stays Booked.
10. Cancelling twice gives 400.
11. Booking again after a cancel creates a second row (201).
12. The bookings list shows the Booked row first and the Cancelled row after it.

Browser check (headless Chrome driven over DevTools, 2026-10-30): a new trekker registers, logs in, opens Available treks, books the trek (slots drop from 6 to 5), sees it under My bookings as Booked, cancels it, and sees it under History as Cancelled. Desktop (1280 px) and phone (390 px). No console errors. The phone run used a second trekker. Delete was not clicked anywhere.

## How to check it on your machine (Windows 11, PowerShell)
```
cd backend
python -m unittest
python app.py
```
Open http://127.0.0.1:5000 and register a trekker. Trek status Open is still set only in the database until M6, so to see a trek in Available treks, set one to Open with a SQL UPDATE on `trekking.db` (for example with the sqlite3 command line). Then book it, check My bookings, cancel it, and check History.

## Changes
- 2026-10-30: built.
- 2026-11-05 (M7): `GET /api/user/treks` also lists Approved treks and returns `status`; `GET /api/user/bookings` returns `trek_status`. `book_trek` is unchanged, so an Approved trek still gives 400. The trekker home is now the dashboard (features/user-dashboard.md).

## Open questions
None. The "Available treks" page still shows Book for a trek the user already booked; the server answers 409 "You have already booked this trek" and the alert shows it (recorded as D-067).

## Viva questions (with answers)
1. **Why does `book_trek` start with `BEGIN IMMEDIATE` instead of checking the slots first?** A check and an insert are two steps. If two requests both read "one slot left" before either inserts, both would book the last slot. `BEGIN IMMEDIATE` takes the write lock before the check, so the second request waits until the first commits, then reads the new count and gets "full" (R1). A plain `SELECT` followed by `INSERT` would allow the race.
2. **Where are the duplicate rules enforced, and why check in code when the database already has a unique index?** The code checks in the order the spec needs: 404 trek missing, 400 not Open, 409 already booked, 409 full. The partial unique index on `(user_id, trek_id) WHERE status = 'Booked'` (D-029) is the backup: if a duplicate ever got past the check, the insert fails and the `IntegrityError` is turned into the same 409. The index only applies to Booked rows, so a cancelled booking does not block a new one.
3. **Why does cancel give 404 for someone else's booking instead of 403?** The query looks for the booking with the caller's own user id. Someone else's booking is not found for that user, so the answer is the same as for a missing id. This stops a trekker from finding out which booking ids exist. The rule "only your own booking" is enforced in SQL, not by the role check, which only says the caller is a trekker.
4. **Why are cancelled bookings kept instead of deleted?** The spec wants the complete history (R4), and the history page shows Cancelled rows. Keeping the row also means the partial index lets the user book the same trek again as a new row (D-029), while the old row stays as history.
