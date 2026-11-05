# features/staff-treks.md (M6)

## Scope
A staff member sees the treks assigned to them (any status) with dates, registered count and slots. For each trek they can change total slots, Open or Close it, mark it started, mark it completed, and see the participants and remove one. Covers ST2 to ST7. Not built: the staff profile, notifications, date rules on start or complete, unassigning.

## Decisions used
D-009 (`started_at`), D-010 and D-022 (slots, available computed on read), D-016 (status moves), D-029 and R4 (cancelled rows kept), D-033 (complete turns Booked into Completed), D-058 (silent JSON read), D-068 (the four answers and the routes), D-069 (Auto details, see decisions.md).

## Backend, in plain words
All seven routes are in `backend/staff.py` behind `login_required("staff")`: no token gives 401, other roles 403.

- `find_trek(conn, trek_id)`: one query, `WHERE id = ? AND assigned_staff_id = ?` with the caller's id. It is the whole of ST7: a trek that is missing and a trek that belongs to someone else both return no row, so every route answers 404 "Trek not found" and nobody can probe ids. It is a helper because six routes use it.
- `list_my_treks()`: the caller's treks sorted by start date, with `available_slots` (D-022), `duration_days` and `registered` (bookings that are not Cancelled).
- `set_slots(trek_id)`: `total_slots` must be a whole number 0 or more, and not below the number of Booked bookings, so the trek can never have more bookings than slots (R1).
- `set_status(trek_id)`: only "Open" or "Closed". Open is allowed from Approved or Closed and never after the trek has started; Closed only from Open.
- `start_trek(trek_id)`: allowed for Open or Closed treks with no `started_at`. Sets `started_at` and status Closed in one update, so an Open trek stops accepting bookings (R2).
- `complete_trek(trek_id)`: needs `started_at` and a status other than Completed. Two updates, one commit: the trek becomes Completed and every Booked booking becomes Completed. Cancelled bookings stay Cancelled.
- `list_participants(trek_id)`: bookings of the trek that are not Cancelled, joined to the user's name, email and phone.
- `remove_participant(trek_id, booking_id)`: the booking must belong to that trek (404) and be Booked (400); it becomes Cancelled and the slot is free again.

`app.py` imports `staff_bp` and registers it.

## Frontend, in plain words
- **`static/views/staff_treks.js`** (`StaffTreksView`): a table of the trek list: name and place, dates, status badge (same classes as the admin page), registered count, slots as "free of total" with a small number box and Save, and the action buttons. Buttons appear only where the move is allowed: Open (Approved or Closed, not started), Close (Open), Mark started (Open or Closed, not started), Mark completed (started, not Completed). Participants opens a panel under the table with name, email, phone, booked date, status and a Remove button on Booked rows. `act()` runs any action, shows the server message or error, then reloads the list and the open panel. `confirm()` guards Mark completed and Remove. Empty state: "No treks assigned to you yet".
- **`static/app.js`**: `staff-treks` in the `views` map and one more line in `route()` that sends non-staff away from `#/staff-*`.
- **`static/views/home.js`**: staff home has a "My treks" button.
- **`templates/index.html`**: loads the new file before `app.js`.

## Tests (60 pass: 47 earlier plus 13 in `backend/test_staff_treks.py`)
1. 403 for trekker and admin tokens and 401 without a token on all seven routes.
2. The list shows only the caller's treks, with registered, available slots and duration.
3. Another staff member's trek gives 404 "Trek not found" on every route, and stays untouched.
4. Slots below the Booked count give 400; negative, decimal, text, null and missing values give 400; a valid change works.
5. Open, Close and illegal moves.
6. A Pending trek cannot be opened or started.
7. Open after start is refused.
8. Start closes an Open trek, cannot run twice, and booking is then refused.
9. Start keeps a Closed trek Closed.
10. Complete needs start; Booked becomes Completed, Cancelled stays; a second complete gives 400.
11. The participant list excludes Cancelled.
12. Remove frees a slot; a second remove gives 400.
13. Remove with a booking of another trek, or a missing booking, gives 404.

Browser check (headless Chrome over DevTools, throwaway database, not trekking.db, 2026-11-05, 1280 px and 390 px): the admin logs in; the staff member, trek, approval and assignment were then made with the page's own `api()` calls using the admin token (not by clicking the admin forms, which M3 and M4 already checked). Staff logs in, opens My treks, sees the Approved trek with no Start or Complete button, clicks Open, saves slots 3 to 4. A trekker books through the Available treks page. Staff sees the participant, slots below the booked count show the error alert, Remove frees the slot. Two trekkers book, staff marks started (badge turns Closed, buttons switch) and completed. The trekker's History shows Completed. Staff opening `#/admin-treks` and a trekker opening `#/staff-treks` are sent home. No console errors, no page overflow. Delete was not clicked. confirm() was auto-accepted by the script.
Note: at 390 px the tables scroll sideways inside their card, so the action buttons sit to the right until the user scrolls (same as the admin pages).

## How to check it on Windows (PowerShell)
```
cd backend
python -m unittest
python app.py
```
Open http://127.0.0.1:5000. Log in as admin@trek.local / admin123, create a staff member, create and approve a trek, assign it. Register a trekker in a private window. Log in as the staff member, click My treks, Open the trek, then book as the trekker, and try Participants, Remove, Mark started and Mark completed.

## Changes
- 2026-11-05: built.
- 2026-11-05: `set_slots` takes the write lock (`BEGIN IMMEDIATE`) before counting Booked bookings, so a booking cannot land between the count and the UPDATE (R1).

## Open questions
None. For the owner: "Edit slots" is shown for every status including Completed (no spec rule stops it).

## Viva questions (with answers)
1. **How does the app make sure a staff member can only manage their own trek (ST7)?** Every route looks the trek up with `WHERE id = ? AND assigned_staff_id = ?` using the id from the token. If it is not theirs there is no row, and the route returns 404, the same as for a missing trek, so ids of other treks are not revealed. The role check only says "this is staff"; the SQL decides "this staff member".
2. **Why does Mark started also close an Open trek?** Booking only works on Open treks (R2). If a started trek stayed Open, trekkers could still book a trek that is already underway. Doing both changes in one UPDATE means there is no moment where it is started but still open.
3. **Why can staff not lower total slots below the Booked count?** Available slots are computed as total minus Booked (D-022). A lower total would give a negative number and break R1. The route counts Booked bookings and returns 400 if the new total is smaller.
4. **What makes Mark completed safe if something fails halfway?** The trek update and the booking update are two statements on one connection with one `commit()`. Nothing is saved until the commit, so either the trek and all its Booked bookings become Completed together, or neither changes (D-033).
