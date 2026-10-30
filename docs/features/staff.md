# features/staff.md (M4)

## Scope
The Admin manages trek staff. The Admin creates a staff account (typing the password), lists all staff with the number of treks each one has, edits a staff member's name, phone, experience and specialization, and assigns a staff member to a trek. A trek shows its staff name in the trek table, or "Unassigned". Staff log in with the account the Admin created (ST1). Covers AD3, AD4, AD5 and ST1, and the staff part of AD6.

Not built in M4: deactivate and blacklist (M8, AD8), password reset, unassigning a staff member, the staff dashboard (M6).

## Decisions used
D-026 (staff_profile table), D-032 (experience and specialization optional), D-060 (Admin types the password), D-061 (manage = list, create, edit), D-062 (separate assign endpoint), D-063 (endpoints, bodies, rules), D-053 and D-058 (route file, input rules), D-054 and D-056 (admin pages), D-065 (Auto details, see decisions.md).

## Backend, in plain words

All five routes are in `backend/admin.py` behind `login_required("admin")`: no token gives 401, a trekker or staff token gives 403.

- `list_staff()`: one SQL query joining `users` with `staff_profile`. Returns `{staff: [...]}` sorted by name, with `trek_count` computed in SQL: the number of treks whose `assigned_staff_id` is that user.
- `create_staff()`: needs name, email and password (400 otherwise). `experience_years`, if given, must be a whole number 0 or more. The email is lower-cased and the password is hashed with werkzeug, as in `register()`. It inserts the `users` row (role `'staff'`) and the `staff_profile` row in one transaction: if the second insert fails, the first is not kept. A taken email hits the UNIQUE constraint and gives 409. Returns 201.
- `update_staff(user_id)`: needs a name. Changes name, phone, experience and specialization. The email and password are never touched, because the UPDATE does not name them. The first UPDATE only matches a row with role `'staff'`; if it changes nothing, the id is not a staff member and the answer is 404.
- `assign_trek(trek_id)`: looks up the trek and the user. If either is missing, 404. If the user's role is not `'staff'`, 400. Otherwise it sets `treks.assigned_staff_id`. A second assign simply overwrites the first, so a reassignment replaces the earlier staff member. There is no unassign.
- `list_treks()` (M3 route, changed): also returns `staff_name`, a subquery on the assigned user's name, NULL when nobody is assigned.
- `check_trek()` (M3) is unchanged and is still the only trek input check.

`app.py` does not change: `admin_bp` already carries these routes.

## Frontend, in plain words
- **`static/views/admin_sidebar.js`** (`AdminSidebar`): the admin sidebar with the Treks and Staff links. It takes an `active` prop so the current page is highlighted. Both admin pages use it, so the sidebar is written once (D-063).
- **`static/views/admin_staff.js`** (`AdminStaffView`): the staff table (name, email, phone, experience, specialization, trek count, status badge), a create form that includes the password and email, and an edit form that has no email or password fields.
  - `load()`: fetches the staff list.
  - `run(path, method, body, message)`: one API call, then success message and reload. The same small helper as the trek page.
  - `openCreate()`, `openEdit(member)`: fill the form. `save()` picks PUT or POST from `editingId`.
  - `save()` sends an empty experience box as `null`, not as `""`, so the server reads it as "not given".
- **`static/views/admin_treks.js`** (M3, changed): uses `AdminSidebar`, has a Staff column (`staff_name` or "Unassigned"), an "Assign staff" button per trek, and an assign card above the table with a staff dropdown and Assign and Cancel buttons.
  - `openAssign(trek)`: loads the staff list for the dropdown.
  - `assign()`: calls the assign route through `run`.
  - The action buttons wrap on a narrow table instead of forcing it wider, so Delete stays visible on desktop.
- **`static/app.js`**: `AdminStaffView` is in the `views` map as `admin-staff`. The role check in `route()` now uses `name.startsWith("admin-")`, so both admin pages are closed to non-admins.
- **`templates/index.html`**: loads `admin_sidebar.js` before the two admin views, because the views use the sidebar when they are defined.
- **`static/views/home.js`**: the admin home has a "Manage staff" button next to "Manage treks".

## Tests (35 pass: 6 M1, 11 M2, 8 M3, 10 M4; `python -m unittest` in backend/)
`backend/test_staff.py`, same temp-database pattern as `test_admin.py`:
1. A trekker token gets 403 on list, create and assign.
2. A created staff member logs in with the typed password and has role staff (the email typed in capitals still works, because it is lower-cased).
3. A second account with the same email in other case gives 409.
4. A missing password and a negative experience each give 400.
5. An empty body gives 400 on create and on edit.
6. The list shows the staff member with `trek_count` 1 after one assignment.
7. Edit changes name, phone, experience and specialization; the email stays the same and the old password still works; editing the Admin's id gives 404.
8. Assign, then assign a second staff member: the trek's `staff_name` changes to the second one.
9. Assigning a trekker gives 400; a missing staff id gives 404; a missing trek gives 404.

`test_admin.py` (M3) gained one assertion: an unassigned trek has `staff_name` None.

Browser check (headless Chrome driven over DevTools, 2026-10-30, at 1280 px and 390 px): admin opens Manage staff, creates a staff member, edits them (no email field), creates a trek, assigns the staff member, and sees the name in the trek table. Then the staff member logs in and sets the URL to `#/admin-staff`: the page does not open, and their home has no "Manage staff" button. No console errors. Delete was not clicked.

## How to check it on your machine (Windows 11, PowerShell)
```
cd backend
python -m unittest
python app.py
```
Open http://127.0.0.1:5000, log in as admin@trek.local / admin123, click Manage staff, create a staff member with a password, then go to Treks, click Assign staff on a trek and pick them. Log out and log in as the new staff member: you see the welcome page, and http://127.0.0.1:5000/#/admin-staff sends you back home.

## Changes
- 2026-10-30: built.

## Open questions
None.

## Viva questions (with answers)
1. **Why does creating a staff member write two tables in one transaction?** A staff member is a `users` row with role `'staff'` and a `staff_profile` row that holds the experience and specialization (D-026). If only the first insert succeeded, there would be a staff user with no profile. The one `commit()` at the end keeps both or neither. If the email is taken, the first insert fails, nothing is written, and the route returns 409.
2. **How does the app stop someone editing the email or password through the edit route?** `update_staff` only sends name, phone, experience and specialization in its SQL. The email and password columns are not named, so a value sent for them in the body is ignored. Changing an email or password would need its own route with its own checks (D-061 keeps that out of M4).
3. **How does the assign route handle a trekker's id, and why does reassigning not need a separate route?** `assign_trek` reads the user's role and refuses anything that is not `'staff'` with 400, so a trekker cannot be assigned even by calling the API directly. Reassigning is the same UPDATE: `treks.assigned_staff_id` holds one value, so the new one replaces the old. There is no unassign, as agreed (D-063).
4. **Why can't a staff member open the staff admin page, even though the page is in the same app?** Two checks, on purpose. `route()` in `app.js` sends a non-admin to home (the UI guard), but that only hides the page. The real guard is `login_required("admin")` on every staff route, so a staff token gets 403 from the API even if the page were opened directly.
