# frontend.md — Vue Frontend Breakdown (Trekking Management App V2)

## Built so far
| File | Milestone | Purpose |
|---|---|---|
| `backend/templates/index.html` | M2 | The only Jinja2 page: loads Bootstrap, Vue, style.css and the view files |
| `backend/static/vendor/` | M2 | Local copies: Vue 3.5.13 (`vue.global.prod.js`), Bootstrap 5.3.3 (`bootstrap.min.css`, `bootstrap.bundle.min.js`) (D-024) |
| `backend/static/style.css` | M2, M3 | Theme: forest green and sunrise orange, mountain banner drawn with inline SVG, auth card; M3 adds the green active sidebar item and the blue-grey `.badge-approved` (D-057) |
| `backend/static/app.js` | M2, M3, M4, M5, M6, M7 | `api()` fetch helper (adds the token), the root Vue app, the hash view switcher `route()` (D-021; M3 and M4: non-admins sent away from `#/admin-*` pages; M5: non-trekkers sent away from `#/user-*` pages; M6: non-staff sent away from `#/staff-*` pages; M7: a trekker's home is `#/user-dashboard`, and `userUpdated()` saves a changed user so the navbar name updates), navbar with logout |
| `backend/static/views/login.js` | M2 | Login form, emits `logged-in` with the token |
| `backend/static/views/register.js` | M2 | Trekker sign-up form |
| `backend/static/views/home.js` | M2, M3, M4, M5, M6, M7 | Welcome banner per role; checks the token with `/api/me` and logs out if it is rejected. M3: admins get a "Manage treks" button; M4: and a "Manage staff" button. M5 added trekker buttons, removed in M7 because trekkers land on the dashboard. M6: staff get a "My treks" button. Placeholder until the role dashboards |
| `backend/static/views/admin_treks.js` | M3, M4 | `AdminTreksView`: trek table with status badges, staff column, create and edit form, approve, assign staff and delete buttons, empty state, alerts. M4: uses the shared sidebar. See features/treks.md and features/staff.md |
| `backend/static/views/admin_sidebar.js` | M4 | `AdminSidebar`: the shared admin sidebar with Treks and Staff links, highlighting the current page (D-063) |
| `backend/static/views/admin_staff.js` | M4 | `AdminStaffView`: staff table with status badges, create form (with password), edit form (no email or password), empty state, alerts. See features/staff.md |
| `backend/static/views/user_treks.js` | M5, M7 | `UserTreksView`: "Available treks" cards for Open treks, with a Book button (disabled when full; M7: Book only on Open treks, Approved treks show a "Not open yet" badge), empty state, alerts. See features/booking.md |
| `backend/static/views/user_bookings.js` | M5, M7 | `UserBookingsView`: "My bookings" page with Active (Cancel buttons) and History sections (M7: a Trek status column), empty states, alerts. See features/booking.md |
| `backend/static/views/staff_treks.js` | M6 | `StaffTreksView` (`#/staff-treks`): table of assigned treks with status badge, dates, registered count, slots (total and free), Edit slots (number box and Save), Open or Close, Mark started, Mark completed and Participants buttons shown only where the move is allowed; participant panel below with a Remove button per Booked row; empty state, alerts, confirm() before Mark completed and Remove. See features/staff-treks.md |
| `backend/static/views/user_dashboard.js` | M7 | `UserDashboardView` (`#/user-dashboard`): three count cards (Open treks, Active bookings, Completed treks), "Your active treks" table with trek status badge and an empty state, buttons to Available treks, My bookings and Profile. See features/user-dashboard.md |
| `backend/static/views/user_profile.js` | M7 | `UserProfileView` (`#/user-profile`): loads `/api/me`, edits name and phone, email read-only, success and error alerts, emits `user-updated` |

The old draft (Vue CLI, Vue Router, about 50 components) was removed on 2026-10-21 (D-049): it broke D-006/D-021 and was over-engineered.

## Planned shape (approved, D-050)
Served by Flask from `backend/templates/` and `backend/static/`. No build step.

| File | Holds |
|---|---|
| `static/views/*.js` | One file per screen (login, register, admin, staff, user dashboards and their pages), each a plain object with a template string |

No shared component library up front. A piece of UI becomes its own component only once two screens need it.

## UI rules (D-049)
- Clean and appealing, built with Bootstrap only: one accent colour, cards with soft shadows, a hero banner on the trekker dashboard, status shown as coloured badges (Open green, Closed grey, Pending yellow, Completed blue).
- Responsive by default (Bootstrap grid), works on phone and desktop (O3, O7).
- Clear empty states and success/error alerts, no raw JSON or blank pages.

