# Japanese investment, by state

Live site: https://edg-r.github.io/japan-us-investment-map/

A static map of documented investment events by Japanese-parented firms in U.S. states, from 2014 to the research cutoff. The rules behind every record are in [data/METHODOLOGY.md](data/METHODOLOGY.md) (version 3).

The **heat map is the main view**. Each state's color is its documented subtotal: the sum of counted event values (METHODOLOGY section 6) on a fixed log scale, darker green in the light theme and brighter green in the dark theme. A hatched state has events but no counted value; a pale gray state has no events in the current view. It is not foreign-direct-investment stock. The header shows the rounded subtotal and its coverage (events, states, the kind of ledger and the date range).

Click a state for its records, or open **Companies** and pick a company. Flows (arcs from five Japanese regional ports to U.S. states) appear for the selected state or company; **Both** and **Flows** show all of them. Arcs combine events by Japanese region and state, their width follows the documented amount on a square-root scale, and dashed arcs have no counted amount. Moving dots show direction, not traced transfers, and at most 24 arcs animate.

## Open locally

```bash
python3 -I -m http.server 8731
```

Then open [http://127.0.0.1:8731](http://127.0.0.1:8731). The checked-in site runs directly. Rebuild the generated files after data or app changes.

## Code layout

- `js/i18n.js`: every display string, in English and Japanese, plus money, date and name helpers. Company, project and note text in Japanese comes from the data (`parent_ja`, `project_ja`, `notes_ja`); the tables in this file are the version 1 fallback.
- `js/model.js`: reads the compact `window.MAP_INDEX`, applies filters, aggregates by state and company, and loads project notes and sources when requested.
- `js/cards.js`: record cards and the state summary.
- `js/app.js`: map drawing, panels and interaction. SVG nodes persist across redraws, so keyboard focus survives the camera moving.
- `js/downloads.js`: the data dialog.

## Map controls

- **States** opens the state ranking. **Companies** opens a searchable, sortable company list; select a company for its total, its records and its amount in each state (the map labels show the company's own amounts). Clear the "Showing" chip or press Escape to return.
- **All investments / Greenfield only**: Greenfield only drops acquisitions and stakes, which are credited to the target's headquarters state.
- **Years** (2014 to 2026) and **Sector** (two-digit NAICS, shown only when nearly every record has a code) filter the heat map, totals, labels, lists and flows. A project revision contributes its increase in the revision year. Verified original amounts stay in their announcement year. Differences spanning unverified checkpoints appear only in the all-years total. The header reports both paid or reported spending and announced budgets.
- The filter state lives in the URL hash with the selection and language, for example `#NC&from=2020&scope=greenfield`, `#company=toyota&lang=ja`, `#AZ&sector=31-33`. `?lang=ja` and `?mode=both` also work.
- Arrow keys move to the nearest state in the arrow direction. Enter opens the records behind the focused state. Escape closes the detail and returns focus to the state.
- Motion: **Pause / Play** beside Replay; the choice is remembered. Motion respects the reduced-motion setting.
- On phones the details open as a bottom sheet, Japan is hidden unless flows show, and DC and the small Northeast states have enlarged tap targets.

## Data pipeline

```bash
python3 -I scripts/build_data.py           # research shards, or version 1 when no shard holds a valid record
python3 -I scripts/build_data.py --v1      # force the version 1 conversion
python3 -I scripts/build_data.py --check   # validate only, write nothing
python3 -I scripts/export_dataset.py       # CSV, Excel, Stata, GeoPackage, ZIP (see below)
```

`scripts/build_data.py` reads every `source/research/*.json` shard (`records`, `exclusions`, `handoffs`, `search_log`, `open_questions`), tolerates partial or invalid files, validates the schema and applies the methodology for field-level corroboration, verified voting power, value basis, geographic allocation and revision chains, and reports duplicate ids and likely duplicate events across shards (same parent, state and year, values within 10%). Records with errors are left out and listed in `source/validation.json`. It writes `source/ledger.csv`, `source/sources.csv` (one row per source link), `source/exclusions.csv`, `source/validation.json` and `js/data.js`, plus the compact `js/map-index.js` for startup. With no valid research record, or with `--v1`, it converts the frozen version 1 release in `source/v1/` into the version 3 shape (confidence `v1_unverified`, Japanese names from `js/i18n.js`). The build is deterministic; it uses only the standard library.

A plain build uses the research ledger. The frozen version 1 records remain available for reproducing the legacy format. Run `--check --strict` to validate the research inputs without replacing outputs.

## Data downloads

The site's **Download data** entry opens the download tab: CSV (records, states, sources, exclusions), Excel (README, records, states, sources, exclusions, codebook), Stata 118 (records, states, sources), a GeoPackage for QGIS, the codebook, the methodology and a ZIP of everything. Version 3 uses the **2026-11-27** research cutoff. The [validation report](data/validation_report.json) lists the gross total, both value classes, counted records, and annual state counts. See [CODEBOOK.md](data/CODEBOOK.md) for every variable.

`scripts/export_dataset.py` reconciles `source/ledger.csv` with `js/data.js` (ids, values, counted flags, source counts, national and state totals), writes every format, reads each one back and checks counts and totals; any mismatch aborts. It needs `openpyxl`; `pandas` adds Stata and `geopandas` adds the GeoPackage (GeoJSON otherwise). To reproduce the release export environment, use Python 3.9.6 and run `python -m pip install -r scripts/requirements-export.txt` inside a virtual environment. Run the export script with that interpreter. The ZIP contains the two scripts, research shards, evidence audits, search logs, and required inputs under `reproduction/`. From that directory, run the data build and export commands above. The states table uses `paid_spent_usd_million` and `announced_total_usd_million` for the two subtotals. For a year-specific calculation, sum the amounts keyed by that year in the counted records’ `year_allocations`.

The data compilation is licensed **CC BY 4.0**; source materials and trademarks retain their rights. Suggested citation: Agunias, E. (2026). *Japanese investment in U.S. states, 2014 to November 2026* [Data set]. https://edg-r.github.io/japan-us-investment-map/

## Credits

State shapes are the U.S. Census / Natural Earth composite from [us-atlas](https://github.com/topojson/us-atlas) (`states-10m`). The Japan outline is a simplified extract of Natural Earth via [world-atlas](https://github.com/topojson/world-atlas). The map is drawn with [D3](https://d3js.org/). Type is [Inter](https://rsms.me/inter/) and [Newsreader](https://github.com/productiontype/Newsreader), both under the SIL Open Font License.

## Deploying changes

GitHub Pages lets browsers cache CSS and JavaScript for 10 minutes. After editing `css/` or `js/`, bump the `?v=` value on those links in `index.html` so visitors never get new HTML with old styles.

### Rebuild the bundled map library

The site ships a subset of D3 7.9.0. To rebuild it, copy `scripts/d3-map.js` to a scratch directory, install `d3@7.9.0` and `esbuild@0.25.12` there, then run:

```sh
./node_modules/.bin/esbuild d3-map.js --bundle --minify --format=iife --global-name=d3 --target=es2020 --outfile=/path/to/repo/vendor/d3.min.js
```

Update `vendor/d3.LICENSE` if dependencies change. The site deploys these files directly and does not require a Node.js build.

## Load performance

- `index.html` carries an inline snapshot of the default map (`scripts/prerender.py`), so visitors see the colored map and headline figures as soon as the HTML and CSS arrive. `js/app.js` removes it after its first live draw. Regenerate the snapshot after data or default-view changes.
- `js/atlas.js` is a topology-preserving simplification of the 10m U.S. states plus a simplified Japan outline (`scripts/simplify_atlas.mjs`).
- The page runs `js/app.bundle.js` (the five app scripts, minified and concatenated) and `vendor/d3-lite.min.js` (only the d3 and topojson functions in use). Rebuild both with `scripts/build_js.mjs` after editing the sources. Record details (`js/data.js`) are prefetched at idle so the first panel opens without waiting.
- `sw.js` caches versioned assets on the device and serves the page from cache while refreshing it in the background, so repeat visits do not wait on the network.
