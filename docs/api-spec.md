# api-spec.md

Every endpoint, who may call it, and where it is used. All bodies are JSON. Errors always come back as `{"error": "message"}`. Protected routes need the header `Authorization: Bearer <token>`.

| Method and path | Role | Request | Success | Errors | Frontend caller | Backend |
|---|---|---|---|---|---|---|
| `GET /` | public | none | the `index.html` page (loads Vue) | none | browser | `app.py` `index()` |
| `POST /api/register` | public | `{name, email, password, phone?}` | 201 `{message}` | 400 missing field, 409 email taken | `static/views/register.js` | `auth.py` `register()` |
| `POST /api/login` | public | `{email, password}` | 200 `{token, user: {id, name, role}}` | 401 wrong email or password, 403 account deactivated or blacklisted | `static/views/login.js` | `auth.py` `login()` |
| `GET /api/me` | any logged-in role | none | 200 `{user: {id, name, email, phone, role, status}}` | 401 no or bad token, 403 not active | `static/views/home.js` | `auth.py` `me()` |

Logout has no endpoint (D-050, 47A): the browser deletes the token. A deactivated or blacklisted user is still blocked at once, because `login_required` checks `users.status` on every request.
