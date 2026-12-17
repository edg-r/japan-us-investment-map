# December 16 Judge Round 1 & Round 2 Remediation Log

## Round 1 Remediation (after 6.5/10 score)
Remediated all 2 critical, 20 confirmed major, 8 plausible major, 2 additional sweep-detected trade-press pairs, and 7 minor findings:
- Rescued `sc-kyocera-avx-2020` ($1,031M) by replacing buyer's counsel (Davis Polk & Wardwell) with AVX Corporation's verified SEC Schedule 14D-9 (`https://www.sec.gov/Archives/edgar/data/859163/000119312520059038/d865735dsc14d9.htm`), which reports $21.75/share across 169,216,825 outstanding shares (121,800,000 held by Kyocera), implying 47,416,825 acquired shares and $1,031.3M equity consideration.
- Downgraded 34 non-independent records to `single_source_searched: 1` (same corporate group, government recitals/brochures, buyer's counsel/staff bio pages, local news/trade press/agency relays).
- Cleaned 5 additional records (`vt-omron-onlogic-2026`, `wv-toyota-hino-mineral-wells-2017`, `ca-sony-crunchyroll-2020`, `ca-bridgestone-azuga-2021`, `md-shimadzu-innovation-2015`).

## Round 2 Remediation (after 8.9/10 score)
Fixed every remaining defect from Judge Round 2:
- **A1 (`pa-kuraray-calgon-2017`):** Removed `"value"` from the SEC insider-trading complaint and joint release; added `"value"` to Calgon Carbon's definitive merger proxy (`d452469ddefm14a.htm`, verified $21.50/share) and Kuraray's TDnet disclosure (`140120170921476261.pdf`).
- **A2 & C1 (`ga-ykk-ap-macon-2022`):** Removed `"value"` from SSOE (relabeled `secondary`); added `"value"` to Georgia Governor's 2022-08-16 release; coded `value_qualifier = "up_to"`. Also coded `tx-aisin-cibolo-2019` as `up_to`, removed TVA value from `al-daikin-decatur-2019` (`single_source_searched: 1`), and clarified `up_to` contingent-only exclusion in `scripts/build_data.py` and `data/METHODOLOGY.md` §6.
- **B3 (`ca-sumitomo-air-lease-2025`):** Removed `"value"` from post-closing 2026 10-Qs; added verified pre-closing Air Lease `DEFM14A` (`https://www.sec.gov/Archives/edgar/data/1487712/000119312525264858/d28474ddefm14a.htm`, 2025-11-04, $65.00/share).
- **B4 (`al-daiichi-protective-2014`):** Removed `"value"` from post-closing Q2 2015 10-Q; added verified pre-closing Protective Life `DEFM14A` (`https://www.sec.gov/Archives/edgar/data/355429/000104746914007192/a2221231zdefm14a.htm`, 2014-08-25, $70.00/share).
- **B5 (`co-sekisui-mdc-2024`):** Removed `"value"` from post-closing Q2 2024 10-Q; added verified pre-closing M.D.C. Holdings `DEFM14A` (`https://www.sec.gov/Archives/edgar/data/773141/000114036124011076/ny20020698x2_defm14a.htm`, 2024-03-04, $63.00/share).
- **C2–C5:** Downgraded `tn-kewpie-clarksville-2022` (404 Clarksville Now) and `hi-daisho-royal-hawaiian-land-2025` (403 CoStar) to `single_source_searched: 1`; set `md-shimadzu-innovation-2015` (5-year research/operating budget) to `confidence: "low"` (excluded from capital totals); cleared joint-release date/location double-count on `ca-daiichisankyo-ambit-2014` (now `medium`).
- **Code (`scripts/build_data.py`):** Repaired `canonical_publisher()` so normalized alias keys, trailing parenthetical suffixes (`(SEC filing)`, `(pressroom)`, etc.), and joint releases (`X and Y`) collapse to a single `group:<key>` label; verified via Python assertions.
- **Methodology (`data/METHODOLOGY.md`):** Updated to Version 3.1 (2026-12-16) with changelog, pre-closing vs. post-closing target filing rule, corrected news-relay wording, and explicit enforcement scope.
- **Primary/secondary labels & exports:** Relabeled Evercore, NGKF reprint (`bostonrealestatetimes.com`), SSOE, Locust Walk, Intrepid, and Latham & Watkins from `primary` to `secondary` (which accurately moves `ma-mori-back-bay-2016` to `no primary value source`, joining `wa-takenaka-tilt49-2017` and `az-panasonic-blueyonder-stake-2020`). Re-exported all downloadable files in `data/` with verified readback across CSV, Excel, Stata 118, and GeoPackage.

## Final Build & Export Summary
- **409 records, 103 counted ($141,126.96M across 29 states and 67 corporate groups; $92.84B paid/spent, $48.29B announced budgets)**
- **1,930 source citations, 283 exclusions**
- **0 errors, 0 `independence review pending`, 3 `no primary value source`**
- **Verified export readback:** CSV, Excel, Stata 118, GeoPackage (`data/validation_report.json` matches `source/validation.json`)
