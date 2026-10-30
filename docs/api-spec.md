# api-spec.md

Every endpoint, who may call it, and where it is used. All bodies are JSON. Errors always come back as `{"error": "message"}`. Protected routes need the header `Authorization: Bearer <token>`.

| Method and path | Role | Request | Success | Errors | Frontend caller | Backend |
|---|---|---|---|---|---|---|
| `GET /` | public | none | the `index.html` page (loads Vue) | none | browser | `app.py` `index()` |
| `POST /api/register` | public | `{name, email, password, phone?}` | 201 `{message}` | 400 missing field, 409 email taken | `static/views/register.js` | `auth.py` `register()` |
| `POST /api/login` | public | `{email, password}` | 200 `{token, user: {id, name, role}}` | 401 wrong email or password, 403 account deactivated or blacklisted | `static/views/login.js` | `auth.py` `login()` |
| `GET /api/me` | any logged-in role | none | 200 `{user: {id, name, email, phone, role, status}}` | 401 no or bad token, 403 not active | `static/views/home.js` | `auth.py` `me()` |

Logout has no endpoint (D-050, 47A): the browser deletes the token. A deactivated or blacklisted user is still blocked at once, because `login_required` checks `users.status` on every request.

## Approved for M3, not built yet (D-053)

Frontend caller for all five: `static/views/admin_treks.js`. Backend: `backend/admin.py`. Exact function names and response shapes are filled in when M3 is built.

| Method and path | Role | Request | Success | Errors |
|---|---|---|---|---|
| `GET /api/admin/treks` | admin | none | 200 list of treks with derived `available_slots` (D-022) and `duration_days` (D-028) | 401, 403 |
| `POST /api/admin/treks` | admin | `{name, location, difficulty, total_slots, start_date, end_date, description?, instructions?}` | 201, trek created with status Pending | 400 bad or missing field, 401, 403 |
| `PUT /api/admin/treks/<id>` | admin | same fields as create | 200 | 400 bad field, 404 no such trek, 401, 403 |
| `DELETE /api/admin/treks/<id>` | admin | none | 200 | 404, 409 trek has bookings (D-030), 401, 403 |
| `POST /api/admin/treks/<id>/approve` | admin | none | 200, Pending to Approved | 400 not Pending, 404, 401, 403 |
