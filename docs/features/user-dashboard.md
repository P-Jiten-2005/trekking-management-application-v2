# features/user-dashboard.md (M7)

## Scope
A trekker lands on a dashboard after login: three count cards (Open treks, Active bookings, Completed treks), their active treks with the trek status, and buttons to Available treks, My bookings and Profile. "Available treks" now also lists Approved treks (view only). A profile page edits name and phone. Covers U3, U4 and U5. Not built: CSV export (M11, D-020), search and filters (M8), password change, email change.

## Decisions used
D-022 (slots computed on read), D-028 (duration derived), D-031 (phone column, trekkers edit name and phone), D-054 (Bootstrap, no sidebar), D-058 (silent JSON read), D-066 and D-067 (booking rules, unchanged), D-070 (the three answers and the routes), D-071 (Auto details, see decisions.md).

## Backend, in plain words
All in `backend/user.py` behind `login_required("user")`: no token gives 401, admin or staff gives 403.

- `list_open_treks()` (changed): the query now reads `status IN ('Open', 'Approved')` and also returns `status`. Pending, Closed and Completed treks stay out. The function keeps its name.
- `book_trek()` is not changed. It still answers 400 "This trek is not open for booking" for an Approved trek, so the page hiding the Book button is a convenience and the server is still the rule (R2).
- `list_my_bookings()` (changed): each booking also carries `trek_status`, the status of its trek (`treks.status AS trek_status`).
- `update_profile()` (new): `PUT /api/user/profile`, body `{name, phone}`. Name must be non-empty text (400 "Name is required"), phone is optional but must be text if given (400 "Phone must be text"); an empty phone is stored as NULL. It updates only the caller's own `users` row (`WHERE id = g.user["id"]`), so email and password cannot change and no id is taken from the request. There is no "get profile" route: the form loads from the existing `GET /api/me`.

## Frontend, in plain words
- **`static/views/user_dashboard.js`** (`UserDashboardView`, `#/user-dashboard`): calls the two existing list routes and counts in the browser: Open treks (status Open), Active bookings (Booked), Completed treks (bookings Completed). Below, a table "Your active treks" (name, location, dates, trek status badge) with an empty state. Three buttons.
- **`static/views/user_profile.js`** (`UserProfileView`, `#/user-profile`): loads `GET /api/me`, shows name and phone to edit and the email read-only. Save calls the profile route, shows the message or error, and emits `user-updated` with the user object carrying the new name.
- **`static/app.js`**: the two views are in the `views` map. `route()` sends a trekker who asks for `home` to `user-dashboard` (one line), so login lands there. `userUpdated(user)` stores the user in `localStorage` and in the root app's `user`, so the navbar greeting changes without a login. This is the smallest way because the root app already owns `user` and the token check reads it from there.
- **`static/views/user_treks.js`**: each card has a badge (Open green, or "Not open yet" for Approved) and the Book button only on Open treks.
- **`static/views/user_bookings.js`**: a "Trek status" column with the trek's badge in both tables.
- **`static/views/home.js`**: the trekker buttons were removed; trekkers never see the home placeholder now.
- **`templates/index.html`**: loads the two new files before `app.js`.

## Tests (67 pass: 60 earlier plus 7 new in `backend/test_user.py`)
The old list test now also checks `status`. `create_open_trek` takes a `status` argument (set by SQL) and finds the new trek by the highest id.
1. The list includes Open and Approved treks with `status`, and leaves out Pending, Closed and Completed.
2. Booking an Approved trek gives 400 "This trek is not open for booking".
3. Bookings carry `trek_status`.
4. Profile update works, persists (read back through `/api/me`) and the email is unchanged.
5. A blank, spaces-only, missing, null or non-text name gives 400 and the name stays.
6. A non-text phone gives 400; an empty or missing phone becomes null.
7. No token gives 401, admin and staff give 403 on the profile route.

Browser check (headless Chrome over DevTools, throwaway database, not trekking.db, 2026-11-05, 1280 px and 390 px, each on a fresh database): the admin setup (staff, two treks, approvals, assignment) and the staff Open used the page's own `api()` calls. Then the trekker registered through the register page, logged in and landed on the dashboard (counts 1, 0, 0, empty state). Available treks showed one Open card with Book and one Approved card with "Not open yet" and no Book. After booking, the dashboard showed 1, 1, 0 and the trek with an Open badge. In Profile the email was read-only; after saving a new name and phone the navbar showed the new name, and after a reload both values were still there. A spaces-only name showed "Name is required". My bookings showed the Trek status column. No console errors, no page overflow. Delete was not clicked. At 390 px the navbar greeting is hidden by the existing `d-none d-sm-inline` class, so that part was checked in the page text, not by sight.

## How to check it on Windows (PowerShell)
```
cd backend
python -m unittest
python app.py
```
Open http://127.0.0.1:5000. As admin create two treks and approve both, assign them to a staff member, and as that staff member Open one. Register a trekker, log in (you land on the dashboard), open Available treks, book the Open one, go back to the dashboard, open Profile, change the name and check the navbar.

## Changes
- 2026-11-05: built.

## Open questions
None. For the owner (D-071): a trekker's home no longer calls `/api/me`, so an expired token shows the error text on the dashboard instead of logging out straight away (the profile page and any later request still show it).

## Viva questions (with answers)
1. **Why does the Available treks page hide Book on Approved treks if the server already refuses the booking?** The server is the rule (R2): `book_trek` still returns 400 for anything not Open, so a hand-made request cannot book an Approved trek. Hiding the button only saves the user a pointless click and an error.
2. **Why is there no endpoint for the dashboard counts?** The counts come from data the two existing routes already return (treks with status, bookings with status), and counting a few rows in the browser is simpler than a third route to keep in step. If the lists grew large, a count query would be the next step.
3. **How can the profile route not change someone else's account or the email?** It takes no id from the request. The UPDATE uses `WHERE id = g.user["id"]`, the id from the token, and it sets only `name` and `phone`. Email, password and role are not in the statement.
4. **How does the navbar name change without logging in again?** The profile view emits `user-updated`; the root app saves the new user object in `localStorage` and in its own `user` data. The navbar template reads `user.name`, so Vue redraws it, and the saved copy survives a reload.
