# api-spec.md

Every endpoint, who may call it, and where it is used. All bodies are JSON. Errors always come back as `{"error": "message"}`. Protected routes need the header `Authorization: Bearer <token>`.

| Method and path | Role | Request | Success | Errors | Frontend caller | Backend |
|---|---|---|---|---|---|---|
| `GET /` | public | none | the `index.html` page (loads Vue) | none | browser | `app.py` `index()` |
| `POST /api/register` | public | `{name, email, password, phone?}` | 201 `{message}` | 400 missing field, 409 email taken | `static/views/register.js` | `auth.py` `register()` |
| `POST /api/login` | public | `{email, password}` | 200 `{token, user: {id, name, role}}` | 400 missing email or password, 401 wrong email or password, 403 account deactivated or blacklisted | `static/views/login.js` | `auth.py` `login()` |
| `GET /api/me` | any logged-in role | none | 200 `{user: {id, name, email, phone, role, status}}` | 401 no or bad token, 403 not active | `static/views/home.js` | `auth.py` `me()` |

Logout has no endpoint (D-050, 47A): the browser deletes the token. A deactivated or blacklisted user is still blocked at once, because `login_required` checks `users.status` on every request.

## Trek admin routes (M3, D-053)

Built in `backend/admin.py`. All five need role admin: no token gives 401, another role gives 403. Frontend caller for all five: `static/views/admin_treks.js`.

| Method and path | Request | Success | Errors | Frontend caller | Backend |
|---|---|---|---|---|---|
| `GET /api/admin/treks` | none | 200 `{treks: [{id, name, location, difficulty, total_slots, status, start_date, end_date, description, instructions, available_slots, duration_days}]}`, sorted by start date | none | `AdminTreksView.load()` | `list_treks()` |
| `POST /api/admin/treks` | `{name, location, difficulty, total_slots, start_date, end_date, description?, instructions?}` | 201 `{message}`, status Pending, no staff assigned | 400 | `AdminTreksView.save()` | `create_trek()` |
| `PUT /api/admin/treks/<id>` | same fields as create | 200 `{message}` (status is not changed) | 400, 404 `Trek not found` | `AdminTreksView.save()` | `update_trek()` |
| `DELETE /api/admin/treks/<id>` | none | 200 `{message}` | 404, 409 `This trek has bookings, so it cannot be deleted` (D-030, D-055) | `AdminTreksView.remove()` | `delete_trek()` |
| `POST /api/admin/treks/<id>/approve` | none | 200 `{message}`, Pending to Approved | 400 `Only a Pending trek can be approved`, 404 | `AdminTreksView.approve()` | `approve_trek()` |

400 messages (from `check_trek()`): name, location, difficulty, total slots and dates are required; Difficulty must be Easy, Moderate or Hard; Total slots must be a whole number, 0 or more; Dates must be in YYYY-MM-DD form; End date cannot be before start date.

`check_trek()` is the shared input check for create and update.
