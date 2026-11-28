# Methodology: Japanese investment in U.S. states, 2014 to November 2026

Version 2 (draft, 2026-11-28). This file defines the unit of observation, the universe, the variables and the verification rules. Every record in `source/ledger.csv` must satisfy it. Where a rule and a record disagree, the record is wrong.

## 1. Research question and measurement target
The data set measures **announced and completed investment events by Japanese-parented firms that are located in, or allocated to, a U.S. state**. It is an event ledger. It is not a measure of foreign direct investment (FDI) stock, FDI flows, or balance-of-payments positions, which the Bureau of Economic Analysis (BEA) publishes only at the national level and, for employment, by state.

## 2. Unit of observation
One **investment event**: a distinct, publicly announced commitment or transaction by one investor group, at one location (greenfield, expansion, joint venture, real estate) or for one target company (acquisition, minority stake).
- A later announcement that restates or enlarges the same project is a new record that `supersedes` the earlier one. Only records that are not superseded count in totals.
- Multi-state projects with a stated per-state split are split into one record per state. Without a stated split, the event is one record allocated by the rule in section 5, and `allocation_rule` says so.

## 3. Universe (inclusion criteria)
A record is in scope when **all** of the following hold:
1. **Investor:** the ultimate parent is headquartered in Japan, or a Japanese parent holds at least 10% of the voting equity of the investing entity (the BEA/OECD FDI threshold). Joint ventures with non-Japanese partners qualify; record the Japanese share.
2. **Date:** first public announcement between 2014-01-01 and 2026-11-27 (the cutoff). Status is assessed as of the cutoff.
3. **Size:** total disclosed event value of **at least USD 50 million** at announcement. Events below the threshold that were in version 1 stay in the ledger with `below_threshold = 1` and are excluded from coverage claims, not from totals.
4. **Kind:** one of `greenfield`, `expansion`, `joint_venture`, `acquisition` (at least 10% voting equity of a U.S. company or U.S. business unit), `minority_stake` (10% to 50%), `real_estate` (development or purchase of U.S. property).
5. **Evidence:** at least two independent sources (section 7).

Excluded, and logged in `source/exclusions.csv` with the reason: portfolio stakes under 10%, debt financing, loans, venture-fund commitments without a named U.S. location, U.S. firms' investments in Japan, sales or offices without a disclosed capital amount, events that could not reach two sources, and rumours.

## 4. Variables (see `source/schema.json` for types)
| Variable | Definition |
|---|---|
| `id` | Stable slug: `<state>-<parent>-<short>-<year>` (lowercase), where `<year>` is the `announce_date` year. Ids published in version 1 (the `id` column of version 1 `data/japan_us_investment_records.csv`, frozen in `source/v1/records_v1.csv`) never change, so links and citations to them stay valid; they are exempt from the pattern, state-prefix and year checks even when they use uppercase, omit the year or end in a value. New ids that break the pattern are renamed before release, and every `supersedes` reference is updated with them. |
| `parent_en`, `parent_ja` | Ultimate Japanese parent. `parent_ja` is the official Japanese name from the company's own Japanese site (for example トヨタ自動車). |
| `investing_entity` | The U.S. or Japanese entity that made the investment. |
| `target` | Acquired company or business (acquisitions and stakes only). |
| `partners` | Non-Japanese co-investors, if any. |
| `state_code`, `city`, `lat`, `lon` | Location (section 5). City-level coordinates; `geo_precision` = `site`, `city`, `county` or `state`. |
| `project_en`, `project_ja` | Short description in English and natural, formal written Japanese. |
| `sector_naics2` | Two-digit North American Industry Classification System (NAICS) sector. |
| `record_kind` | Section 3, item 4. |
| `value_usd_m` | Event value in millions of U.S. dollars, nominal. |
| `value_basis` | `announced_total` (planned project spending), `reported_cost` (spending a source says was made), `transaction_equity` (price paid for equity), `transaction_enterprise` (equity plus assumed debt), `undisclosed`. Use `transaction_equity` when both are given and record the other in `notes`. |
| `value_qualifier` | `exact`, `at_least`, `about`, `up_to`. |
| `orig_currency`, `orig_value_m`, `fx_rate`, `fx_date` | When a source reports a currency other than U.S. dollars, convert at the Federal Reserve H.10 noon rate on the announcement date (or the nearest business day) and record all four. |
| `jp_share_pct`, `jp_value_usd_m` | Japanese ownership share of the event and the implied Japanese value (`jp_value_usd_m` = `value_usd_m` × `jp_share_pct` / 100), when disclosed. The percentage of the target bought in an acquisition or stake is not this share; it goes in `notes`. Both blank when unknown; never assumed. |
| `announce_date` | First public announcement (YYYY-MM-DD; YYYY-MM or YYYY when that is all the sources give, with `date_precision`). |
| `status` | `announced`, `under_construction`, `operating` (facility producing or open), `closed_deal` (acquisition or stake completed), `canceled`, `withdrawn` (deal abandoned or blocked), `unconfirmed` (no source establishes status after announcement). |
| `status_date`, `status_source` | Date and URL of the latest evidence for `status`. |
| `jobs_announced` | Jobs announced, when given. |
| `supersedes` | `id` of an earlier record this one restates. |
| `allocation_rule` | `site` (physical location) or `target_hq` (acquisition credited to the target's headquarters state). |
| `below_threshold` | 1 when value is under USD 50 million. |
| `sources` | At least two, each with `url`, `title`, `publisher`, `date`, `type` (`primary` or `secondary`), `supports` (subset of `value`, `date`, `location`, `parent`, `status`), and `archived_url` when available. |
| `confidence` | `high` (two or more independent sources agree on value, location and date; at least one primary), `medium` (two sources, minor disagreement resolved and explained in `notes`), `low` (kept for transparency; excluded from totals). |
| `notes` | Plain-language caveats a reader must see: Japanese share, phase structure, disagreement between sources, superseding history. Shown on the site. |
| `notes_ja` | Japanese translation of `notes`. |

## 5. Geographic allocation
- **Site events** (`greenfield`, `expansion`, `joint_venture`, `real_estate`): the state of the physical site.
- **Company events** (`acquisition`, `minority_stake`): the full value is credited to the state where the target was headquartered at announcement (`allocation_rule = target_hq`). The site offers a **Greenfield only** view that drops these records, because a headquarters allocation does not show where the acquired assets are.
- Multi-site greenfield programs without a per-state split: allocate to the main named site and say so in `notes`.

## 6. Value rules
- Totals sum `value_usd_m` over records with `confidence` high or medium, `status` not `canceled` or `withdrawn`, and not superseded.
- Announced totals are planned spending, often over many years and phases. The site always shows `value_basis` next to `status`: a plant can be `operating` while its value is still an `announced_total`.
- Never use the value of a joint venture as the Japanese share. Record the full value, and record `jp_share_pct` when disclosed.
- No inflation adjustment in the ledger; the site reports nominal dollars.
- **Buyouts of remaining shares** (a Japanese parent that already controls a U.S. company buys out the minority): `value_usd_m` is the price paid for the shares acquired in this event, never the whole-company equity value. If only the whole-company value is disclosed, record it in `notes`, compute the acquired share's value when the share is disclosed, and otherwise mark `value_basis = undisclosed`.
- **Contingent consideration** (milestone or earn-out payments): `value_usd_m` is the upfront consideration plus any guaranteed deferred payments. The maximum contingent amount goes in `notes` ("up to USD X million including milestones"). `value_qualifier = up_to` is not used for totals.
- **Foreign-domiciled targets:** an acquisition of a company headquartered outside the United States is out of scope, even when it has large U.S. operations, unless the sources state a separately priced U.S. business unit; then that unit is in scope and allocated to the unit's U.S. headquarters state.
- **Transfers between Japanese owners:** the sale of a U.S. asset or stake from one Japanese-parented owner to another brings no new Japanese capital into the United States, so it is out of scope and logged in exclusions with the reason "transfer between Japanese owners". The original Japanese investment stays in the ledger. A purchase from a non-Japanese seller is in scope even when a Japanese firm already holds part of the asset.
- **Investment funds:** an investment by a fund counts only when the fund itself is at least 10% Japanese-owned (for example, SoftBank Vision Fund 2, wholly owned by SoftBank Group) and the stake reaches 10% of voting equity. Fund commitments without a named U.S. target are excluded.

## 7. Verification standard
- **Two independent sources minimum**, from different publishers. A company release and the same release reposted by a wire service count as one source.
- **At least one primary source**: company press release or investor-relations disclosure (including Japanese timely disclosures, 適時開示), U.S. Securities and Exchange Commission (SEC) filing, state or local government release, or regulator decision.
- Value, location, announcement date and parent must each be supported by at least one source; value must be supported by two whenever two exist.
- Where sources disagree, prefer primary over secondary and later over earlier for status, and explain in `notes`.
- Every URL is checked to load. Dead links are replaced with an archived copy (Wayback Machine) in `archived_url`.

## 8. Search protocol (coverage)
For each state, and for acquisitions by year, researchers search and log in `source/search-log/`:
1. The state economic development agency and governor's office news archive, 2014 to cutoff, for "Japan" and "Japanese".
2. State Tokyo or Japan offices, where the state has one.
3. JETRO (Japan External Trade Organization) and SelectUSA announcements.
4. Japanese-language company disclosures and news (適時開示, 日本経済新聞, 日刊工業新聞) for 米国, 新工場, 買収.
5. SEC EDGAR filings by U.S. targets (8-K, DEFM14A, SC TO) for Japanese acquirers.
6. Trade and site-selection press (Site Selection, Area Development, Automotive News, local business journals).
7. Wire and financial press (Reuters, Nikkei Asia, Bloomberg, AP).
Each candidate event found is either in the ledger or in `source/exclusions.csv` with a reason, so the coverage is auditable.

## 9. Known limitations
- Announced values overstate realized spending; abandoned projects may never be publicly canceled.
- Small and private Japanese firms disclose less, so coverage near the USD 50 million threshold is less complete than for large events.
- Headquarters allocation of acquisitions concentrates value in headquarters states.
- Event values are not comparable to BEA FDI stock or flows.
