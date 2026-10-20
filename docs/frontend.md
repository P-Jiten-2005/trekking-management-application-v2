# frontend.md — Vue Frontend Breakdown (Trekking Management App V2)

## Built so far
Nothing yet. The frontend starts in M2 (login and register).

The draft below is outdated and is replaced milestone by milestone. It was written for Vue CLI, `.vue` files and Vue Router, which D-006, D-021 and D-024 rule out (CDN with local copies, no router, hash view switcher). Charts are dropped (D-017). The CSV button goes on the user dashboard (D-020). Auth is a stdlib HS256 token (D-013, D-042).

---

Status: DRAFT. Items marked (?) depend on open questions at the bottom.

## Rules
- Vue + Bootstrap only. No other CSS framework or UI library.
- One component = one file, one responsibility.
- Views (pages) fetch data and compose components. Components display data and emit events. Components never call the API directly.
- All API calls live in `api/`. All role checks live in `router/`.
- Backend base URL and endpoints come from `api-spec.md` only.

## Folder structure

```
frontend/
  index.html
  src/
    main.js
    App.vue
    router/
      index.js
    api/
      http.js
      authApi.js
      trekApi.js
      bookingApi.js
      adminApi.js
      staffApi.js
      userApi.js
      jobApi.js
    services/
      auth.js
    layouts/
      AuthLayout.vue
      AdminLayout.vue
      StaffLayout.vue
      UserLayout.vue
    views/
      auth/
        LoginView.vue
        RegisterView.vue
      admin/
        AdminDashboardView.vue
        AdminTreksView.vue
        AdminTrekFormView.vue
        AdminStaffView.vue
        AdminStaffFormView.vue
        AdminUsersView.vue
        AdminBookingsView.vue
        AdminReportsView.vue
      staff/
        StaffDashboardView.vue
        StaffTrekDetailView.vue
      user/
        UserDashboardView.vue
        TrekListView.vue
        TrekDetailView.vue
        MyBookingsView.vue
        TrekHistoryView.vue
        ProfileView.vue
      shared/
        NotFoundView.vue
        ForbiddenView.vue
    components/
      common/
        AppNavbar.vue
        SidebarMenu.vue
        PageHeader.vue
        StatCard.vue
        DataTable.vue
        SearchBar.vue
        PaginationBar.vue
        StatusBadge.vue
        ConfirmModal.vue
        AlertMessage.vue
        LoadingSpinner.vue
        EmptyState.vue
        FormField.vue
      trek/
        TrekCard.vue
        TrekForm.vue
        TrekFilters.vue
        TrekDetailsPanel.vue
        SlotIndicator.vue
        TrekStatusSelect.vue
      booking/
        BookButton.vue
        BookingTable.vue
        ExportCsvButton.vue
      people/
        UserTable.vue
        StaffTable.vue
        StaffForm.vue
        ProfileForm.vue
        BlacklistToggle.vue
        ParticipantTable.vue
      charts/
        PopularTreksChart.vue   (optional, needs ChartJS)
        ParticipationChart.vue  (optional, needs ChartJS)
    utils/
      validators.js
      formatters.js
      constants.js
```

## Core files

| File | Purpose |
|---|---|
| `main.js` | Creates the app, mounts it, loads Bootstrap |
| `App.vue` | Root component, renders `<router-view>` |
| `router/index.js` | Route table and role guards (see Routes) |
| `api/http.js` | Single fetch/axios-style wrapper: base URL, auth header, error handling, 401/403 redirect |
| `api/*.js` | One file per resource. Plain functions that return data, no UI logic |
| `services/auth.js` | Stores token/session info, current user and role, login/logout helpers |
| `utils/validators.js` | Form validation helpers (email, phone, dates, slots >= 0) |
| `utils/formatters.js` | Date and status text formatting |
| `utils/constants.js` | Roles, trek statuses, booking statuses, difficulty levels |

## Layouts

| Layout | Used by | Contains |
|---|---|---|
| `AuthLayout` | Login, Register | Centered card, no navbar |
| `AdminLayout` | All admin views | `AppNavbar` + `SidebarMenu` (Dashboard, Treks, Staff, Users, Bookings, Reports) |
| `StaffLayout` | All staff views | `AppNavbar` + simple menu (Dashboard) |
| `UserLayout` | All user views | `AppNavbar` (Dashboard, Browse Treks, My Bookings, History, Profile) |

## Routes and role guards

| Path | View | Role |
|---|---|---|
| `/login` | LoginView | public |
| `/register` | RegisterView | public (users only) |
| `/admin` | AdminDashboardView | admin |
| `/admin/treks` | AdminTreksView | admin |
| `/admin/treks/new`, `/admin/treks/:id/edit` | AdminTrekFormView | admin |
| `/admin/staff` | AdminStaffView | admin |
| `/admin/staff/new`, `/admin/staff/:id/edit` | AdminStaffFormView | admin |
| `/admin/users` | AdminUsersView | admin |
| `/admin/bookings` | AdminBookingsView | admin |
| `/admin/reports` | AdminReportsView | admin |
| `/staff` | StaffDashboardView | staff |
| `/staff/treks/:id` | StaffTrekDetailView | staff (assigned trek only, enforced by backend) |
| `/dashboard` | UserDashboardView | user |
| `/treks` | TrekListView | user |
| `/treks/:id` | TrekDetailView | user |
| `/bookings` | MyBookingsView | user |
| `/history` | TrekHistoryView | user |
| `/profile` | ProfileView | user |
| `/403`, `*` | ForbiddenView, NotFoundView | any |

Guard logic: no session redirects to `/login`. Wrong role redirects to `/403`. The backend still enforces roles. The frontend guard is only for UX.

## Views: what each one does

| View | Components used | API calls |
|---|---|---|
| LoginView | FormField, AlertMessage | `authApi.login` |
| RegisterView | FormField, AlertMessage | `authApi.register` |
| AdminDashboardView | StatCard x4 (treks, users, staff, bookings), PopularTreksChart (?) | `adminApi.getStats` |
| AdminTreksView | PageHeader, SearchBar, DataTable, StatusBadge, ConfirmModal | `trekApi.list/delete`, `adminApi.search` |
| AdminTrekFormView | TrekForm | `trekApi.get/create/update`, `adminApi.listStaff` |
| AdminStaffView | SearchBar, StaffTable, BlacklistToggle, ConfirmModal | `adminApi.listStaff/setStatus` |
| AdminStaffFormView | StaffForm | `adminApi.createStaff/updateStaff` |
| AdminUsersView | SearchBar, UserTable, BlacklistToggle, ConfirmModal | `adminApi.listUsers/setStatus` |
| AdminBookingsView | BookingTable, TrekFilters, PaginationBar | `adminApi.listBookings` |
| AdminReportsView | PopularTreksChart (?), ParticipationChart (?), StatCard | `adminApi.getReports` |
| StaffDashboardView | TrekCard or DataTable, StatCard, StatusBadge | `staffApi.getAssignedTreks` |
| StaffTrekDetailView | TrekDetailsPanel, SlotIndicator, TrekStatusSelect, ParticipantTable, ConfirmModal | `staffApi.getTrek/updateSlots/updateStatus/getParticipants` |
| UserDashboardView | StatCard, TrekCard, BookingTable | `trekApi.list`, `bookingApi.mine` |
| TrekListView | TrekFilters, SearchBar, TrekCard, PaginationBar, EmptyState | `trekApi.list` (search + filter) |
| TrekDetailView | TrekDetailsPanel, SlotIndicator, BookButton | `trekApi.get`, `bookingApi.create` |
| MyBookingsView | BookingTable, StatusBadge, ConfirmModal, AlertMessage | `bookingApi.mine/cancel` |
| TrekHistoryView | BookingTable, ExportCsvButton | `bookingApi.history`, `jobApi.exportCsv/status` |
| ProfileView | ProfileForm | `userApi.getProfile/updateProfile` |

## Components: what each one does

### common/
| Component | Props | Emits |
|---|---|---|
| AppNavbar | `role`, `username` | `logout` |
| SidebarMenu | `items` (label, path) | none |
| PageHeader | `title`, slot for action buttons | none |
| StatCard | `label`, `value`, `icon` | none |
| DataTable | `columns`, `rows`, slot for row actions | `row-click` |
| SearchBar | `placeholder`, `modelValue` | `search` |
| PaginationBar | `page`, `totalPages` | `change-page` |
| StatusBadge | `status` (maps to Bootstrap color) | none |
| ConfirmModal | `title`, `message`, `show` | `confirm`, `cancel` |
| AlertMessage | `type`, `message` | `dismiss` |
| LoadingSpinner | `show` | none |
| EmptyState | `message` | none |
| FormField | `label`, `type`, `modelValue`, `error` | `update:modelValue` |

### trek/
| Component | Props | Emits |
|---|---|---|
| TrekCard | `trek` | `view` |
| TrekForm | `initialTrek`, `staffOptions` | `submit` |
| TrekFilters | `modelValue` (difficulty, location, duration) | `apply`, `reset` |
| TrekDetailsPanel | `trek` | none |
| SlotIndicator | `available`, `total` | none |
| TrekStatusSelect | `status`, `allowedStatuses` | `change` |

### booking/
| Component | Props | Emits |
|---|---|---|
| BookButton | `trek`, `alreadyBooked` (disabled if not Open, full, or duplicate) | `book` |
| BookingTable | `bookings`, `showUser` | `cancel` |
| ExportCsvButton | `status` (idle, running, done) | `export` |

### people/
| Component | Props | Emits |
|---|---|---|
| UserTable | `users` | `toggle-status` |
| StaffTable | `staff` | `edit`, `toggle-status` |
| StaffForm | `initialStaff` | `submit` |
| ProfileForm | `profile` | `submit` |
| BlacklistToggle | `active` | `toggle` |
| ParticipantTable | `participants` | none |

### charts/ (optional)
| Component | Props |
|---|---|
| PopularTreksChart | `data` (trek name and booking count) |
| ParticipationChart | `data` (month and participants) |

## UI rules tied to business rules
- BookButton is disabled unless trek status is Open, slots > 0, and the user has not already booked it. The backend still enforces this.
- Staff only see their assigned treks. Slot and status edits are shown only on those.
- Blacklisted or deactivated users see a clear message at login.
- CSV export: button shows "Preparing..." while the Celery job runs, then shows a download or alert when done.
- Every form uses `FormField` with frontend validation (required, formats, slots >= 0, end date after start date).

## Suggested build order
1. `http.js`, `services/auth.js`, `constants.js`, router with guards
2. AuthLayout, LoginView, RegisterView
3. Common components (Navbar, Sidebar, DataTable, FormField, StatusBadge, AlertMessage, ConfirmModal)
4. Admin: treks, staff, users, dashboard
5. Staff: dashboard and trek detail
6. User: browse, book, bookings, history, profile, CSV export
7. Charts and polish (optional)

## Open questions
1. CDN or Vue CLI? With CDN (no build step) `.vue` single-file components are not possible, so each component would be a JS file with a template string. The structure above assumes CLI.
2. Is Vue Router allowed? It is part of the Vue ecosystem, but the project says no other libraries. I used it for routing. Confirm with the course rules.
3. Is ChartJS acceptable for charts? The problem statement lists it as optional.
4. Session or JWT auth? This changes `http.js` and `services/auth.js`.

(All four answered: D-006, D-021, D-017, D-013/D-042.)
