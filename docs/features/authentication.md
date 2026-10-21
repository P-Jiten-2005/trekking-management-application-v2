# features/authentication.md (M2)

## Scope
Trekkers register. Everyone (Admin, staff, trekkers) logs in with email and password and gets a token. Protected routes check the token, the role and that the account is still active. Login and register screens, a welcome page per role, logout. Covers A1, A2, A4, A5, U1, U2.

## Decisions used
D-013 (JWT, status checked every request), D-019 (werkzeug hashing), D-021 (hash view switcher), D-024 (local Vue and Bootstrap), D-042 (stdlib HS256), D-049 (keep it small, UI appealing), D-050 (24 h token, logout in browser, file shape), D-051 (Auto details).

## Backend, in plain words

**`config.py`** (2 new lines): `SECRET_KEY` signs tokens, so only this server can make a valid one. `TOKEN_HOURS = 24` is how long a token lasts.

**`auth.py`**
- `b64(data)`: URL-safe base64 without `=` padding, the encoding JWT uses so a token is safe inside a header.
- `sign(text)`: HMAC-SHA256 of the text with `SECRET_KEY`. Anyone can read a token, but nobody can change it without the secret, because the signature would no longer match.
- `make_token(user_id, role)`: builds `header.payload.signature`. The payload holds the user id, the role and `exp` (expiry time, now + 24 h).
- `read_token(token)`: splits the token, recomputes the signature and compares with `hmac.compare_digest` (constant-time, so an attacker learns nothing from how long the check takes). Returns the payload only if the signature matches and `exp` is still in the future, otherwise `None`.
- `login_required(role=None)`: a decorator put on a route. It reads the `Authorization: Bearer ...` header, rejects a missing or bad token (401), loads the user from the database, rejects an account that is not active (403), and, if a role is given, rejects other roles (403). The logged-in user is put in `g.user` for the route to use. Loading the user on every request is what makes blacklisting work instantly, even though the token itself is still valid.
- `register()`: needs name, email and password (400 otherwise). Always inserts role `'user'`, whatever the request says, so nobody can register as Admin or staff (A2). The password is stored as a werkzeug hash. A duplicate email hits the UNIQUE constraint and returns 409. Emails are lower-cased first.
- `login()`: finds the user by email, checks the password hash (401 if either is wrong, with the same message so nobody can probe which emails exist), refuses deactivated or blacklisted accounts (403), then returns the token and the user's id, name and role.
- `me()`: returns the logged-in user (without the password hash). The frontend calls it to check that a saved token is still accepted.

**`app.py`**: registers the auth routes and serves `templates/index.html` at `/`, the single Jinja2 entry page (S3).

## Frontend, in plain words
- **`templates/index.html`**: loads Bootstrap, Vue (local copies), `style.css`, the three view files and `app.js`. There is no other HTML page.
- **`static/app.js`**:
  - `api(path, method, body)`: one `fetch` wrapper; adds the saved token to every request and turns an error response into a JavaScript error carrying the server's message.
  - The root Vue app keeps `user` (from localStorage, so a page reload stays logged in) and `view`.
  - `route()`: the one place that decides which screen shows, from the URL hash (`#/login`, `#/register`, `#/home`). Logged-out users can only see login or register; logged-in users never see them.
  - `loggedIn()` saves the token and user; `logout()` clears them (D-050: no server call needed).
- **`static/views/login.js`, `register.js`**: forms with HTML5 `required`/`type="email"` checks, a busy state on the button, and the server's error shown in a red alert.
- **`static/views/home.js`**: a welcome banner showing the role. On load it calls `/api/me`; if the token is expired or the account was blocked, it logs out. Replaced by real dashboards from M3.
- **`static/style.css`**: forest green and sunrise orange theme, a mountain silhouette drawn with inline SVG (no image file), rounded auth card.

## Tests (16 pass with M1's 6, 2026-10-21, `python -m unittest` in backend/)
1. Register works and a sent `role: admin` is ignored (user is role 'user').
2. Missing fields give 400; the same email in different case gives 409.
3. Login returns a token; `/api/me` with it returns the user and no password hash.
4. Wrong password and unknown email both give 401.
5. Admin logs in with the config credentials.
6. A blacklisted user cannot log in (403).
7. A token stops working (403) as soon as the user is deactivated.
8. Missing, tampered and expired tokens give 401.
9. `login_required("admin")`: user token 403, admin token 200.
10. `/` serves the page that loads Vue.

Browser check (headless Chromium): register, wrong password shows the error, login shows the welcome page, reload stays logged in, logout returns to login, Admin login on a phone-sized screen. No JavaScript errors apart from the expected 401 from the wrong-password attempt.

## How to check it on your machine (Windows 11, PowerShell)
```
cd backend
pip install -r requirements.txt
python -m unittest
python app.py
```
Open http://127.0.0.1:5000, register a trekker, log in, log out. Admin: admin@trek.local / admin123.

## Changes
- 2026-10-21: built.

## Open questions
None.

## Viva questions (with answers)
1. **If a user is blacklisted while their token is still valid, how are they stopped?** `login_required` loads the user from the database on every request and refuses anyone whose status is not 'active'. The token only proves who they are; the database decides whether they may still act.
2. **Why can't someone edit their token to change role 'user' to 'admin'?** The signature is an HMAC of the header and payload using SECRET_KEY, which only the server knows. Changing the payload changes the expected signature, `read_token` finds a mismatch and returns None, so the request gets 401. On top of that, `login_required` checks the role stored in the database, not the one in the token.
3. **How does registration make sure only trekkers can sign up (A2)?** The INSERT hard-codes role 'user' and never reads a role from the request. Admin is created only by `init_db()`, and staff will only be created by the Admin (M4).
