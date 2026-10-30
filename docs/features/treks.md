# features/treks.md (M3)

## Scope
The Admin manages treks: creates them, edits them, deletes them (only when no booking exists) and approves them (Pending to Approved). Treks are created as Pending with no staff assigned; staff assignment comes in M4. The Admin sees a table of all treks with status badges, a create and edit form, and success and error alerts. Covers AD2 and AD6 (treks part). Users and staff management come later (M4 and after).

## Decisions used
D-016 (Admin does Pending to Approved only), D-022 (available slots computed on read), D-028 (duration derived from dates), D-030 (delete only without bookings), D-021 (hash view switcher), D-025 and D-049 (small code), D-050 (flat file shape), D-053 (endpoints and editable fields), D-054 (admin sidebar, Bootstrap only), D-055 to D-057 (Auto details, see decisions.md).

Not built in M3: the check that lowering `total_slots` below active bookings (D-053). Raise it again if you want it.

## Backend, in plain words

**`admin.py`** (all routes need `login_required("admin")`, so a trekker or staff token gets 403 and no token gets 401)
- `check_trek(form)`: validates the input for create and edit. It checks that the required fields are present, difficulty is Easy, Moderate or Hard, total slots is a whole number 0 or more (`type(...) is int` also rejects `true`), both dates are real `YYYY-MM-DD` dates, and the end date is not before the start date. On a problem it raises `ValueError` with a message, and the route turns that into a 400 `{"error": ...}`. This is the only input validation in M3 (validate request input only, as asked).
- `list_treks()`: one SQL query. `available_slots` is `total_slots` minus the count of `Booked` bookings for that trek (D-022). `duration_days` is `julianday(end) - julianday(start)`, cast to an integer, plus 1 (D-028). Both are computed in SQL, never stored. Returns `{treks: [...]}` sorted by start date.
- `create_trek()`: validates, then inserts the trek. The status is not sent, so the table default `Pending` applies. `assigned_staff_id` stays NULL. Returns 201.
- `update_trek(trek_id)`: validates, then updates the editable fields (name, location, difficulty, total slots, dates, description, instructions). The status is not changed by edit. If no row was updated, the trek does not exist and the answer is 404.
- `delete_trek(trek_id)`: counts every booking row for the trek, including cancelled ones (they are history, R4). If there is any, it answers 409 with a clear message and deletes nothing. Otherwise it deletes the trek. Returns 404 if the trek does not exist.
- `approve_trek(trek_id)`: reads the status. 404 if the trek does not exist, 400 if it is not Pending (so approving twice fails the second time), otherwise sets `Approved`.

Every route opens the database with `get_db()`, runs plain SQL and closes the connection. No service or model layer (D-050).

**`app.py`**: imports `admin_bp` and registers it next to the auth blueprint.

## Frontend, in plain words
- **`static/views/admin_treks.js`**: one plain object, `AdminTreksView`, with a template string.
  - `load()`: fetches `GET /api/admin/treks` into `treks`. Sets `loaded` so the empty state only shows after the first answer.
  - `run(path, method, body, message)`: the one helper for create, update, approve and delete. It disables the buttons while the call runs, makes the API call, shows the success message, closes the form and reloads the list. A server error (for example 409 on delete) goes into the red alert.
  - `openCreate()` and `openEdit(trek)`: fill the form with blank values or with a copy of the trek. `editingId` decides whether Save calls PUT or POST.
  - `save()`, `approve(trek)`, `remove(trek)`: call `run` with the right path. `remove` asks with the browser `confirm()` first.
  - `badges`: maps each status to its badge colour class.
  - Template: a sidebar with one link (Treks, D-054) and the content column. The form uses HTML5 `required` checks and the server checks too. The table sits in `table-responsive` so it scrolls sideways on a phone. The Approve button only shows for Pending treks.
- **`static/app.js`**: `AdminTreksView` is in the `views` map as `admin-treks`. `route()` sends anyone who is not an admin to home for that hash (D-056). The page is only a UI guard; the server still checks the role on every call.
- **`templates/index.html`**: loads `views/admin_treks.js` before `app.js`.
- **`static/views/home.js`**: an admin sees a "Manage treks" button that goes to `#/admin-treks`.
- **`static/style.css`**: the active sidebar item uses the brand green, and `.badge-approved` gives the blue-grey colour Bootstrap does not have (D-057).

## Tests (25 pass: 6 M1, 11 M2, 8 M3; `python -m unittest` in backend/)
`backend/test_admin.py`, same temp-database pattern as `test_auth.py`:
1. A trekker token gets 403 on the list and on create.
2. Create returns 201, the trek is Pending, `available_slots` equals `total_slots`, `duration_days` is 5 for 1 to 5 December.
3. Edit changes the name and slots; editing a missing trek gives 404.
4. Approve works once; approving again gives 400.
5. Delete a trek without bookings works and the list is empty.
6. A trek with a Booked booking shows one slot less, and delete gives 409 and keeps the trek.
7. Bad input gives 400: end before start, a date that is not YYYY-MM-DD (including `20261201`), an unknown difficulty, negative slots, and a missing name.
8. An empty body on create gives 400 (D-058). The matching empty-body test for register and login is in `test_auth.py`.

Browser check (headless Chrome driven over DevTools, 2026-10-30): admin login, Manage treks, New trek form, create (Pending badge), Approve (Approved badge), Edit (location changed, "Trek updated"). No console errors. Checked at 1280 px (sidebar left, table full width) and 390 px (sidebar stacks above, form full width, table scrolls sideways). Delete was not clicked in the browser check because it opens a confirm dialog; it is covered by test 5 and 6.

## How to check it on your machine (Windows 11, PowerShell)
```
cd backend
python -m unittest
python app.py
```
Open http://127.0.0.1:5000, log in as admin@trek.local / admin123, click Manage treks, create a trek, approve it, edit it. Log in as a trekker and open http://127.0.0.1:5000/#/admin-treks: you are sent to the home page.

## Changes
- 2026-10-30: built.
- 2026-10-30: fix (D-058): an empty or non-JSON body gives 400 JSON (create, edit, register, login); trek dates must be exactly `YYYY-MM-DD`, so `20261201` is rejected. Tests now 25 pass.
- 2026-10-30: reviewed by the owner.

## Open questions
None. The "lowering total_slots below active bookings" check is deliberately not built (D-053).

## Viva questions (with answers)
1. **Why is `available_slots` calculated in the query instead of stored in the treks table?** Storing it would mean updating it on every booking, cancellation and slot change, and one missed update would give the wrong number. Computing it from the bookings table each time (D-022) means the bookings are the only source of truth. The cost is one subquery per row, which is fine at this size.
2. **How does the app stop an Admin deleting a trek that has bookings, and why does it count cancelled bookings too?** `delete_trek` counts every row in `bookings` for that trek before deleting. If there is any, it returns 409 and deletes nothing. Cancelled rows count too because they are the booking history (R4): the foreign key would refuse the delete anyway, so the check gives a clear message instead of a database error (D-030).
3. **Why does approve give 400 the second time, and why is that not the same as "trek not found"?** The route reads the current status first. Only a Pending trek can move to Approved, so a second approve finds `Approved` and returns 400 "Only a Pending trek can be approved". A missing id returns 404 before the status check. The two answers mean different things to the frontend.
4. **What happens if a client sends an empty or non-JSON body to create or edit a trek, and how is it handled?** Plain `request.get_json()` does not return an empty result for a bad body: with no JSON header Flask answers 415 and with an empty body it answers 400, both as an HTML page, not the `{"error": ...}` JSON every other route returns. So the routes read the body with `request.get_json(silent=True) or {}`. That gives an empty dict, `check_trek` then reports the missing required fields, and the route returns a clean 400 JSON error. This is a real input boundary, so it is the one place where this check belongs (D-025, D-058). Register and login read their body the same way.
