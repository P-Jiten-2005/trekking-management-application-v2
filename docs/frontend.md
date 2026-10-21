# frontend.md — Vue Frontend Breakdown (Trekking Management App V2)

## Built so far
Nothing yet. The frontend starts in M2 (login and register).

The old draft (Vue CLI, Vue Router, about 50 components) was removed on 2026-10-21 (D-049): it broke D-006/D-021 and was over-engineered.

## Planned shape (proposed, Q-048)
Served by Flask from `backend/templates/` and `backend/static/`. No build step.

| File | Holds |
|---|---|
| `templates/index.html` | The only Jinja2 page (entry point): loads local Bootstrap and Vue, `style.css`, `app.js` |
| `static/vendor/` | Local copies of Vue and Bootstrap (D-024) |
| `static/style.css` | A small theme on top of Bootstrap: colours, fonts, card look (D-049) |
| `static/app.js` | Root Vue app: login state, the `fetch` call with the token, the hash view switcher (D-021), navbar |
| `static/views/*.js` | One file per screen (login, register, admin, staff, user dashboards and their pages), each a plain object with a template string |

No shared component library up front. A piece of UI becomes its own component only once two screens need it.

## UI rules (D-049)
- Clean and appealing, built with Bootstrap only: one accent colour, cards with soft shadows, a hero banner on the trekker dashboard, status shown as coloured badges (Open green, Closed grey, Pending yellow, Completed blue).
- Responsive by default (Bootstrap grid), works on phone and desktop (O3, O7).
- Clear empty states and success/error alerts, no raw JSON or blank pages.

