# Japan-US investment map: agent rules

- The site is bilingual (English / 日本語). Every user-interface change must apply to both languages. Layout, color, and behavior live in shared code (`js/app.js`, `css/styles.css`); every user-facing string goes in `js/i18n.js` with both an `en` and a `ja` entry. Never hard-code display text in `app.js` or `index.html`.
- After a UI change, check both `?lang=en` and `?lang=ja` before committing.
- When `js/` or `css/` files change, bump the `?v=` cache-bust value in `index.html`.
- A push to `main` deploys publicly through GitHub Pages; push only with Edgar's approval.
