# Japan-US investment map: agent rules

- The site is bilingual (English / 日本語). Every user-interface change must apply to both languages. Layout, color, and behavior live in shared code (`js/app.js`, `css/styles.css`); every user-facing string goes in `js/i18n.js` with both an `en` and a `ja` entry. Never hard-code display text in `app.js` or `index.html`.
- After a UI change, check both `?lang=en` and `?lang=ja` before committing.
- When `js/` or `css/` files change, bump the `?v=` cache-bust value in `index.html`.
- The page loads `js/app.bundle.js` and `vendor/d3-lite.min.js`, built from the readable sources by `scripts/build_js.mjs`. Edit `js/i18n.js`, `js/model.js`, `js/cards.js`, `js/app.js` or `js/downloads.js`, then rebuild the bundle before committing; never edit the bundle by hand.
- A push to `main` deploys publicly through GitHub Pages; push only with Edgar's approval.
- `index.html` inlines a static snapshot of the default map for a fast first paint. After any change to the data, the default view, or map styling, regenerate it with `scripts/prerender.py` (Playwright) before committing. `js/atlas.js` is simplified by `scripts/simplify_atlas.mjs`; rerun it only when the source geography changes.
