#!/usr/bin/env python3
"""Export the version 3 ledger as CSV, Excel, Stata, GeoPackage and a ZIP.

Run from anywhere, after scripts/build_data.py:
    python3 -I scripts/export_dataset.py

Inputs: source/ledger.csv, source/sources.csv, source/exclusions.csv (written by
scripts/build_data.py), js/data.js (what the site shows) and js/atlas.js (state
shapes). No network access is used.

Reproducibility checks, all fatal on failure: record ids, values and the
counted-in-total flag agree between the ledger and js/data.js; the national
total equals the sum of state totals and the js/data.js total; every source row
belongs to a record; every saved format is read back and its counts and totals
are checked.

Optional packages: openpyxl (Excel, required), pandas (Stata .dta),
geopandas (GeoPackage; GeoJSON otherwise). Install them in a virtual
environment, for example: python3 -m venv .venv && .venv/bin/pip install
pandas openpyxl geopandas
"""
import csv
import hashlib
import importlib.util
import json
import math
import re
import sys
import zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data"
SOURCE = ROOT / "source"
PREFIX = "japan_us_investment"
URL = "https://edg-r.github.io/japan-us-investment-map/"

NUMERIC = {"unallocated_usd_m", "lat", "lon", "value_usd_m", "orig_value_m", "fx_rate", "jp_share_pct", "jp_value_usd_m",
           "origin_lon", "origin_lat", "documented_total_usd_million", "greenfield_total_usd_million",
           "announced_total_usd_million", "reported_cost_usd_million", "equity_value_usd_million",
           "enterprise_value_usd_million", "paid_spent_usd_million", "target_voting_pct", "value_usd_m_excluded"}
INTEGER = {"year", "original_year", "fund_investment", "jobs_announced", "below_threshold", "counted_in_total", "source_count",
           "primary_source_count", "source_n", "record_count", "counted_record_count",
           "not_counted_record_count", "operating_count", "under_construction_count", "announced_count",
           "closed_deal_count", "unconfirmed_count", "canceled_withdrawn_count", "no_state_total"}
FLAGS = {"below_threshold", "fund_investment", "counted_in_total", "no_state_total"}
CATEGORICAL = {"geo_precision", "sector_naics2", "record_kind", "value_basis", "value_class", "value_qualifier",
               "date_precision", "status", "allocation_rule", "confidence", "type", "shard"}

DEFINITIONS = {
    "id": "Stable record identifier; join key between Records and Sources.",
    "parent_en": "Ultimate Japanese parent, English name.",
    "parent_ja": "Ultimate Japanese parent, official Japanese name.",
    "group_en": "Company group used by the map's company view (derived from parent_en).",
    "group_ja": "Company group, Japanese name.",
    "investing_entity": "Entity that made the investment.",
    "target": "Acquired company or business (acquisitions and stakes only).",
    "partners": "Non-Japanese co-investors, if any.",
    "state_code": "Two-letter U.S. postal code, including DC; join key to States.",
    "state_fips": "Two-character FIPS state code with leading zero, from bundled us-atlas.",
    "state_name": "State or District of Columbia name.",
    "city": "City of the site, or of the target headquarters for target_hq records.",
    "lat": "Latitude, EPSG:4326, at geo_precision; not necessarily a facility.",
    "lon": "Longitude, EPSG:4326, at geo_precision.",
    "geo_precision": "Precision of the coordinates: site, city, county or state.",
    "project_en": "Short description in English.",
    "project_ja": "Short description in Japanese.",
    "sector_naics2": "Two-digit NAICS sector (31-33, 44-45 and 48-49 as official ranges).",
    "record_kind": "greenfield, expansion, joint_venture, acquisition, minority_stake or real_estate.",
    "value_usd_m": "Event value, USD millions, nominal. Blank = undisclosed, not zero.",
    "value_basis": "announced_total, reported_cost, transaction_equity, transaction_enterprise or undisclosed.",
    "value_class": "Announced budget or paid or reported spent, derived from value_basis.",
    "target_voting_pct": "Verified target voting power held after this transaction, percent.",
    "fund_investment": "1 if the investor is an investment fund and the voting-power test applies.",
    "original_year": "Announcement year of the first record in the revision chain.",
    "unallocated_usd_m": "Verified cumulative amount without a verified year, USD millions. 年別集計に含めない時期未確定額（百万米ドル）。",
    "year_allocations": "JSON object mapping each credited year to USD millions. Blank for uncounted records.",
    "independent_supports": "Fields independently established by this publisher, after human review.",
    "paid_spent_usd_million": "Counted transaction equity, enterprise value and reported spending.",
    "value_qualifier": "exact, at_least, about or up_to.",
    "orig_currency": "Currency of the reported value when not U.S. dollars.",
    "orig_value_m": "Reported value in orig_currency, millions.",
    "fx_rate": "orig_currency per U.S. dollar, Federal Reserve H.10, at fx_date.",
    "fx_date": "Date of the exchange rate.",
    "jp_share_pct": "Japanese ownership share of the event, percent, when disclosed.",
    "jp_value_usd_m": "Implied Japanese value, USD millions, when disclosed.",
    "announce_date": "First public announcement: YYYY-MM-DD, YYYY-MM or YYYY (see date_precision).",
    "date_precision": "day, month or year.",
    "year": "This record’s announcement year. The map filters by year_allocations for revisions.",
    "status": "Status as of the cutoff: announced, under_construction, operating, closed_deal, canceled, withdrawn or unconfirmed.",
    "status_date": "Date of the latest evidence for status.",
    "status_source": "URL of the latest evidence for status.",
    "jobs_announced": "Jobs announced, when given.",
    "supersedes": "id of an earlier record this one restates.",
    "superseded_by": "id of the later record that restates this one; superseded records are not counted.",
    "allocation_rule": "site (physical location) or target_hq (credited to the target's headquarters state).",
    "below_threshold": "1 if value_usd_m is under USD 50 million.",
    "confidence": "Derived field-level corroboration grade. See METHODOLOGY section 7.",
    "counted_in_total": "1 if the record counts in totals (METHODOLOGY section 6).",
    "not_counted_reason": "Why a record is not counted, when it is not.",
    "source_count": "Number of sources in Sources for this record.",
    "primary_source_count": "Number of primary sources for this record.",
    "notes": "Caveats shown on the site.",
    "notes_ja": "Japanese translation of notes.",
    "origin_lon": "Longitude of the Japanese head office used for map arcs (not a financing source).",
    "origin_lat": "Latitude of the Japanese head office used for map arcs.",
    "origin_label": "Name of the Japanese head-office location used for map arcs.",
    "shard": "Research shard the record came from (v1 for converted version 1 records).",
    "as_of": "Research cutoff of this release.",
    "documented_total_usd_million": "Sum of value_usd_m over counted records in the state. Blank = no counted value, not zero.",
    "greenfield_total_usd_million": "As documented_total_usd_million, excluding acquisitions and stakes (the map's Greenfield only view).",
    "announced_total_usd_million": "Counted value with value_basis announced_total.",
    "reported_cost_usd_million": "Counted value with value_basis reported_cost.",
    "equity_value_usd_million": "Counted value with value_basis transaction_equity.",
    "enterprise_value_usd_million": "Counted value with value_basis transaction_enterprise.",
    "record_count": "Records allocated to the state (superseded records excluded).",
    "counted_record_count": "Records counted in the state total.",
    "not_counted_record_count": "Records not counted (undisclosed value, canceled, withdrawn, low confidence).",
    "operating_count": "Records with status operating.",
    "under_construction_count": "Records with status under_construction.",
    "announced_count": "Records with status announced.",
    "closed_deal_count": "Records with status closed_deal.",
    "unconfirmed_count": "Records with status unconfirmed.",
    "canceled_withdrawn_count": "Records with status canceled or withdrawn.",
    "no_state_total": "1 if the state has no counted value. Missing does not mean zero investment.",
    "source_n": "Order of the source within its record.",
    "url": "Source URL.",
    "title": "Source title.",
    "publisher": "Source publisher.",
    "date": "Source publication date.",
    "type": "primary or secondary.",
    "supports": "Variables addressed by the source, separated by semicolons.",
    "archived_url": "Archived copy (Wayback Machine), when available.",
    "language": "Source language, when recorded.",
}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def close(a, b):
    return (a is None and b is None) or (a is not None and b is not None and math.isclose(a, b, abs_tol=1e-6))


def js_value(path, assignment):
    return json.JSONDecoder().raw_decode(path.read_text(encoding="utf-8").split(assignment, 1)[1].lstrip())[0]


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def typed(rows):
    out = []
    for row in rows:
        new = {}
        for key, value in row.items():
            if value in (None, ""):
                new[key] = None
            elif key in INTEGER:
                new[key] = int(float(value))
            elif key in NUMERIC:
                number = float(value)
                new[key] = int(number) if number.is_integer() else number
            else:
                new[key] = value
        out.append(new)
    return out


def write_csv(path, rows, fields):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: "" if row.get(k) is None else row.get(k) for k in fields})


def polygons(topology):
    """Decode bundled TopoJSON delta arcs without a geometry download."""
    scale, translate = topology["transform"]["scale"], topology["transform"]["translate"]
    decoded = []
    for arc in topology["arcs"]:
        x = y = 0
        points = []
        for dx, dy in arc:
            x, y = x + dx, y + dy
            points.append([x * scale[0] + translate[0], y * scale[1] + translate[1]])
        decoded.append(points)

    def ring(indices):
        points = []
        for index in indices:
            arc = decoded[index] if index >= 0 else list(reversed(decoded[~index]))
            points.extend(arc if not points else arc[1:])
        while len(points) < 4:
            points.append(points[0])
        return points

    result = {}
    for geom in topology["objects"]["states"]["geometries"]:
        if geom["type"] == "Polygon":
            coordinates = [ring(r) for r in geom["arcs"]]
        else:
            coordinates = [[ring(r) for r in poly] for poly in geom["arcs"]]
        result[geom["properties"]["name"]] = (str(geom["id"]).zfill(2), {"type": geom["type"], "coordinates": coordinates})
    return result


def codebook_rows(tables):
    rows = []
    for table, (records, fields) in tables.items():
        for key in fields:
            check(re.fullmatch(r"[a-z][a-z0-9_]{0,31}", key), "Invalid variable name: " + key)
            check(key in DEFINITIONS, "Undocumented variable: " + key)
            values = sorted({str(r[key]) for r in records if r.get(key) is not None})
            kind = "integer" if key in INTEGER else "numeric" if key in NUMERIC else "string"
            units = "USD millions (nominal)" if key.endswith(("usd_million", "usd_m")) else "degrees (EPSG:4326)" if key in {"lat", "lon", "origin_lat", "origin_lon"} else "percent" if key.endswith("_pct") else "none"
            allowed = ("0 = no; 1 = yes" if key in FLAGS else "; ".join(values) if key in CATEGORICAL | {"state_code", "as_of"} and len(values) <= 25
                       else "number or blank" if kind != "string" else "text; blank = missing")
            rows.append({"table": table, "variable": key, "type": kind, "units": units, "allowed_values": allowed, "definition": DEFINITIONS[key]})
    return rows


def stata(tables, book, total):
    labels = {(r["table"], r["variable"]): r["definition"][:80] for r in book}
    lines = ["* Run from the extracted data folder. Requires Stata 14 or later.", "version 14", "clear all", "set more off", ""]
    have_pandas = importlib.util.find_spec("pandas") is not None
    for name, (rows, fields) in tables.items():
        if name == "exclusions":
            continue
        stem = PREFIX + "_" + name
        lines.append(f'import delimited using "{stem}.csv", clear varnames(1) encoding("utf-8") stringcols(_all) bindquote(strict)')
        for key in fields:
            if key in NUMERIC | INTEGER:
                lines.append(f"destring {key}, replace")
            lines.append(f'label variable {key} "{labels[(name, key)]}"')
        for key in sorted(CATEGORICAL & set(fields)):
            lines.extend([f"encode {key}, gen(category_tmp)", f"drop {key}", f"rename category_tmp {key}", f'label variable {key} "{labels[(name, key)]}"'])
        lines.append(f"assert _N == {len(rows)}")
        amount = {"records": "value_usd_m if counted_in_total == 1", "states": "documented_total_usd_million"}.get(name)
        if amount:
            lines.extend(["quietly summarize " + amount, f"assert abs(r(sum) - {total}) < 0.001"])
        lines.extend([f'save "{stem}.dta", replace', ""])
        if have_pandas:
            import pandas as pd
            frame = pd.DataFrame(rows, columns=fields)
            for key in fields:
                if key in NUMERIC | INTEGER:
                    frame[key] = pd.to_numeric(frame[key])
                elif key in CATEGORICAL:
                    frame[key] = pd.Categorical(frame[key], categories=sorted(frame[key].dropna().unique()))
                else:
                    frame[key] = frame[key].fillna("").astype(str)
            strl = [k for k in fields if frame[k].dtype == object and frame[k].str.len().max() > 2000]
            path = OUT / (stem + ".dta")
            frame.to_stata(path, version=118, write_index=False, time_stamp=datetime(2026, 11, 28),
                           data_label="Japanese investment in U.S. states; USD millions", convert_strl=strl,
                           variable_labels={k: labels[(name, k)] for k in fields})
            back = pd.read_stata(path, convert_categoricals=False)
            check(len(back) == len(rows), "Stata readback row count: " + name)
            if name == "records":
                check(close(float(back.loc[back["counted_in_total"] == 1, "value_usd_m"].sum()), total), "Stata readback total")
            if name == "states":
                check(close(float(back["documented_total_usd_million"].sum()), total), "Stata readback state total")
    (OUT / "import_stata.do").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return have_pandas


def excel(tables, book, notes, total):
    if importlib.util.find_spec("openpyxl") is None:
        raise RuntimeError("Excel export requires openpyxl")
    from openpyxl import Workbook, load_workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    workbook = Workbook()
    workbook.remove(workbook.active)
    sheets = {"README": ([{"topic": k, "description": v} for k, v in notes.items()], ["topic", "description"])}
    sheets.update({name.title(): value for name, value in tables.items()})
    sheets["Codebook"] = (book, ["table", "variable", "type", "units", "allowed_values", "definition"])
    for name, (rows, fields) in sheets.items():
        sheet = workbook.create_sheet(name)
        sheet.append(fields)
        for row in rows:
            sheet.append([row.get(k) for k in fields])
        sheet.freeze_panes = "A2"
        sheet.auto_filter.ref = sheet.dimensions
        for cell in sheet[1]:
            cell.fill = PatternFill("solid", fgColor="146C3A")
            cell.font = Font(bold=True, color="FFFFFF")
            cell.alignment = Alignment(wrap_text=True, vertical="center")
        for col, key in enumerate(fields, 1):
            wide = key in {"notes", "notes_ja", "description", "definition", "url", "title", "project_en", "reason"}
            sheet.column_dimensions[get_column_letter(col)].width = 48 if wide else 14 if key in NUMERIC | INTEGER else 24
            for (cell,) in sheet.iter_rows(min_row=2, min_col=col, max_col=col):
                cell.alignment = Alignment(vertical="top", wrap_text=wide)
                if key in NUMERIC and key not in {"lat", "lon", "origin_lat", "origin_lon"}:
                    cell.number_format = "#,##0.###"
    path = OUT / (PREFIX + ".xlsx")
    workbook.save(path)
    back = load_workbook(path, data_only=True)
    for name, (rows, fields) in sheets.items():
        check(back[name].max_row - 1 == len(rows), "Excel row count: " + name)
    rows = list(back["States"].values)
    for field in ("documented_total_usd_million", "announced_total_usd_million", "paid_spent_usd_million"):
        index = rows[0].index(field)
        expected = sum(r[field] or 0 for r in tables["states"][0])
        check(close(sum(r[index] or 0 for r in rows[1:]), expected), "Excel state subtotal: " + field)
    rows = list(back["Records"].values)
    flag = rows[0].index("counted_in_total")
    value = rows[0].index("value_usd_m")
    check(close(sum(r[value] or 0 for r in rows[1:] if r[flag]), total), "Excel record total")


def main():
    data = js_value(ROOT / "js/data.js", "window.MAP_DATA =")
    shapes = polygons(js_value(ROOT / "js/atlas.js", "window.US_ATLAS ="))
    ledger = typed(read_csv(SOURCE / "ledger.csv"))
    sources = typed(read_csv(SOURCE / "sources.csv"))
    exclusion_rows = read_csv(SOURCE / "exclusions.csv")
    with (SOURCE / "exclusions.csv").open(encoding="utf-8-sig", newline="") as handle:
        exclusion_fields = next(csv.reader(handle))
    names = {s["code"]: s["name"] for s in data["states"]}
    fips = {code: shapes[name][0] for code, name in names.items()}

    # Reconcile the ledger with what the site shows.
    by_id = {r["id"]: r for r in ledger}
    check(len(by_id) == len(ledger), "Duplicate ledger ids")
    site = {r["id"]: r for r in data["records"]}
    check(set(site) == set(by_id), "Ledger and js/data.js ids differ")
    for rid, record in site.items():
        row = by_id[rid]
        check(close(row["value_usd_m"], record["value"]), "Value mismatch: " + rid)
        check(bool(row["counted_in_total"]) == record["counted"], "Counted flag mismatch: " + rid)
        check(row["state_code"] == record["state"] and row["status"] == record["status"], "Field mismatch: " + rid)
        check(row["source_count"] == len(record["sources"]), "Source count mismatch: " + rid)
    check(all(s["id"] in by_id for s in sources), "Source rows without a record")
    check(sum(1 for _ in sources) == sum(r["source_count"] for r in ledger), "Sources table length")
    counted_ledger = [r for r in ledger if r["counted_in_total"]]
    totals_by_year = {}
    for row in counted_ledger:
        allocations = json.loads(row["year_allocations"])
        latest = site[row["id"]]
        browser_allocations = latest["year_allocations"] if latest["year_allocations"] is not None else {str(latest["year"]): latest["value"]}
        check(allocations == browser_allocations, "Year allocation mismatch: " + row["id"])
        check(close(row["unallocated_usd_m"], latest.get("unallocated_usd_m") or 0), "Unallocated mismatch: " + row["id"])
        check(close(sum(allocations.values()) + row["unallocated_usd_m"], row["value_usd_m"]), "Year allocations do not sum: " + row["id"])
        for year, amount in allocations.items():
            if year not in totals_by_year:
                totals_by_year[year] = {"usd_million": 0, "states": set()}
            totals_by_year[year]["usd_million"] += amount
            totals_by_year[year]["states"].add(row["state_code"])
    total = sum(r["value_usd_m"] for r in counted_ledger)
    check(close(total, data["total"]), "National total differs from js/data.js")

    record_fields = ["id", "state_code", "state_fips", "state_name"] + [k for k in read_csv(SOURCE / "ledger.csv")[0] if k not in {"id", "state_code"}] + ["as_of"]
    records = [dict(r, state_fips=fips[r["state_code"]], state_name=names[r["state_code"]], as_of=data["asOf"]) for r in ledger]
    states = []
    for code, name in names.items():
        rows = [r for r in records if r["state_code"] == code and not r["superseded_by"]]
        counted = [r for r in rows if r["counted_in_total"]]
        def amount(rs):
            return round(sum(r["value_usd_m"] for r in rs), 6) if rs else None
        status = lambda *keys: sum(r["status"] in keys for r in rows)
        states.append({
            "state_fips": fips[code], "state_code": code, "state_name": name,
            "documented_total_usd_million": amount(counted),
            "greenfield_total_usd_million": amount([r for r in counted if r["allocation_rule"] == "site"]),
            "announced_total_usd_million": amount([r for r in counted if r["value_basis"] == "announced_total"]),
            "paid_spent_usd_million": amount([r for r in counted if r["value_class"] == "paid or reported spent"]),
            "reported_cost_usd_million": amount([r for r in counted if r["value_basis"] == "reported_cost"]),
            "equity_value_usd_million": amount([r for r in counted if r["value_basis"] == "transaction_equity"]),
            "enterprise_value_usd_million": amount([r for r in counted if r["value_basis"] == "transaction_enterprise"]),
            "record_count": len(rows), "counted_record_count": len(counted), "not_counted_record_count": len(rows) - len(counted),
            "operating_count": status("operating"), "under_construction_count": status("under_construction"),
            "announced_count": status("announced"), "closed_deal_count": status("closed_deal"),
            "unconfirmed_count": status("unconfirmed"), "canceled_withdrawn_count": status("canceled", "withdrawn"),
            "no_state_total": int(not counted), "as_of": data["asOf"],
        })
    state_fields = list(states[0])
    check(close(sum(s["documented_total_usd_million"] or 0 for s in states), total), "State totals do not sum to the national total")
    budget = sum(s["announced_total_usd_million"] or 0 for s in states)
    paid = sum(s["paid_spent_usd_million"] or 0 for s in states)
    check(close(paid + budget, total), "Value classes do not reconcile to the gross total")
    source_fields = list(read_csv(SOURCE / "sources.csv")[0]) if sources else ["id", "source_n", "url"]
    for key in exclusion_fields:
        DEFINITIONS.setdefault(key, "Exclusion field written by the research shard.")
    tables = {"records": (records, record_fields), "states": (states, state_fields),
              "sources": (sources, source_fields), "exclusions": (exclusion_rows, exclusion_fields)}
    book = codebook_rows({k: v for k, v in tables.items() if v[0]})
    mode = data["mode"]
    counted_n = sum(r["counted_in_total"] for r in ledger)
    notes = {
        "Title": "Japanese investment in U.S. states, 2014 to " + datetime.fromisoformat(data["asOf"]).strftime("%B %Y"),
        "Release": ("Version 1 records converted to the version 3 format (confidence v1_unverified). They predate the two-source rule, "
                    "include events below USD 50 million and are not a census." if mode == "v1" else
                    "Version 3 research ledger. Counted values require two independent sources, including at least one primary source."),
        "Coverage": f"{len(records)} records, {counted_n} counted in totals, {sum(not s['no_state_total'] for s in states)} states with a total. Cutoff {data['asOf']}.",
        "Documented subtotal": f"{total:,.3f} USD millions, nominal: the sum of value_usd_m where counted_in_total = 1. Not FDI stock or flows.",
        "Value classes": f"Paid or reported spent: {paid:,.3f} USD millions. Announced budgets: {budget:,.3f} USD millions.",
        "Year allocation": "Sum year_allocations for annual figures. Add unallocated_usd_m once for the all-years total. 年別集計には year_allocations を使い、全期間の合計には時期未確定額を一度だけ加えます。",
        "Method": "See METHODOLOGY.md: unit of observation, universe, variables, allocation, value rules and verification standard.",
        "Allocation": "Site events count in the site's state. Acquisitions and stakes (allocation_rule target_hq) count in the target's headquarters state; greenfield_total_usd_million drops them.",
        "Sources": "Sources holds one row per source link, keyed by id. Exclusions lists candidate events the researchers left out, with reasons.",
        "Formats": "UTF-8 CSV, Excel, Stata 118 (Stata 14+) and GeoPackage for QGIS. Dates are text because some are YYYY-MM or YYYY. FIPS codes keep leading zeros.",
        "Geography": "EPSG:4326. States from bundled us-atlas states-10m (Census / Natural Earth). Project points use ledger coordinates at geo_precision; records without coordinates keep a null geometry.",
        "License": "Data compilation: CC BY 4.0. Source material and trademarks keep their own rights.",
        "Citation": f"Agunias, E. (2026). Japanese investment in U.S. states, 2014 to {datetime.fromisoformat(data['asOf']).strftime('%B %Y')} [Data set]. {URL}",
        "Reproduce": "From the reproduction folder: python3 -I scripts/build_data.py [--v1], then python3 -I scripts/export_dataset.py. Any mismatch between the ledger, js/data.js and the exports aborts the export.",
    }
    OUT.mkdir(exist_ok=True)
    for name, (rows, fields) in tables.items():
        write_csv(OUT / f"{PREFIX}_{name}.csv", rows, fields)
        back = read_csv(OUT / f"{PREFIX}_{name}.csv")
        check(len(back) == len(rows), "CSV readback: " + name)
    check(close(sum(float(r["value_usd_m"]) for r in read_csv(OUT / f"{PREFIX}_records.csv") if r["counted_in_total"] == "1"), total), "CSV total")
    dta = stata(tables, book, total)
    excel(tables, book, notes, total)
    features = {"states": [(s, shapes[s["state_name"]][1]) for s in states],
                "projects": [(r, {"type": "Point", "coordinates": [r["lon"], r["lat"]]} if r["lat"] is not None else None) for r in records]}
    gpkg = importlib.util.find_spec("geopandas") is not None
    repairs = []
    if gpkg:
        import geopandas as gpd
        from shapely import make_valid
        from shapely.geometry import shape
        from shapely.ops import unary_union
        from shapely.validation import explain_validity
        path = OUT / (PREFIX + ".gpkg")
        if path.exists():
            path.unlink()
        for name, items in features.items():
            frame = gpd.GeoDataFrame([p for p, _ in items], geometry=[shape(g) if g else None for _, g in items], crs="EPSG:4326")
            for index in frame.index[frame.geometry.notna() & ~frame.geometry.is_valid]:
                original = frame.at[index, "geometry"]
                try:
                    fixed = make_valid(original)
                except Exception:
                    fixed = make_valid(original, method="structure", keep_collapsed=False)
                if fixed.geom_type == "GeometryCollection":
                    fixed = unary_union([g for g in fixed.geoms if g.geom_type in {"Polygon", "MultiPolygon"}])
                repairs.append({"state_code": frame.at[index, "state_code"], "reason": explain_validity(original),
                                "method": "Shapely make_valid; polygon parts kept", "area_change_square_degrees": fixed.area - original.area})
                frame.at[index, "geometry"] = fixed
            frame.to_file(path, layer=name, driver="GPKG", mode="w" if name == "states" else "a")
            back = gpd.read_file(path, layer=name)
            check(len(back) == len(items) and back.crs.to_epsg() == 4326, "GeoPackage readback: " + name)
            back_total = (back["documented_total_usd_million"].sum() if name == "states"
                          else back.loc[back["counted_in_total"] == 1, "value_usd_m"].sum())
            check(close(back_total, total), "GeoPackage total: " + name)
            check(back.geometry.isna().sum() == sum(g is None for _, g in items), "GeoPackage null geometry count")
    else:
        for name, items in features.items():
            (OUT / f"{PREFIX}_{name}.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": [
                {"type": "Feature", "properties": p, "geometry": g} for p, g in items]}, ensure_ascii=False), encoding="utf-8")
    sections = ["# Codebook\n"] + [f"## {k}\n\n{v}\n" for k, v in notes.items()]
    sections.append("## Variables\n\nBlank fields are missing, not zero. Allowed values list the categories present in this release. Stata stores categories as labeled integers in alphabetical order; use the value labels.\n")
    for table in tables:
        rows = [r for r in book if r["table"] == table]
        if rows:
            sections.append(f"### {table.title()}\n\n| Variable | Type | Units | Allowed values | Definition |\n|---|---|---|---|---|\n" +
                            "\n".join("| " + " | ".join(str(r[k]).replace("|", "/") for k in ["variable", "type", "units", "allowed_values", "definition"]) + " |" for r in rows) + "\n")
    if repairs:
        sections.append("## Geometry repair log\n\nThe quantized bundled topology has invalid rings in a few states. The GeoPackage repairs them with Shapely make_valid; the map topology is unchanged. Repairs: " + json.dumps(repairs) + "\n")
    (OUT / "CODEBOOK.md").write_text("\n".join(sections), encoding="utf-8")
    (OUT / "LICENSE.md").write_text("# Data license\n\nCopyright 2026 Edgar Agunias. The data compilation is licensed under Creative Commons Attribution 4.0 International (CC BY 4.0): https://creativecommons.org/licenses/by/4.0/ . Source documents and company trademarks retain their own rights. Bundled us-atlas geometry is under the ISC license; its Census / Natural Earth source data is public domain.\n\nSuggested citation: " + notes["Citation"] + "\n", encoding="utf-8")
    inputs = [SOURCE / "ledger.csv", SOURCE / "sources.csv", SOURCE / "exclusions.csv", SOURCE / "schema.json", ROOT / "js/data.js", ROOT / "js/atlas.js"]
    report = {"as_of": data["asOf"], "mode": mode, "record_count": len(records), "counted_records": counted_n,
              "counted_groups": len({r["group_en"] for r in counted_ledger}),
              "source_rows": len(sources), "exclusion_rows": len(exclusion_rows), "state_count": len(states),
              "total_usd_million": round(total, 6), "states_with_total": sum(not s["no_state_total"] for s in states),
              "paid_spent_usd_million": round(paid, 6), "announced_budget_usd_million": round(budget, 6),
              "unallocated_usd_m": sum(row["unallocated_usd_m"] for row in counted_ledger),
              "totals_by_year": {year: {"usd_million": round(entry["usd_million"], 6), "state_count": len(entry["states"])}
                                 for year, entry in sorted(totals_by_year.items())},
              "points_with_coordinates": sum(r["lat"] is not None for r in records), "geometry_repairs": repairs,
              "stata_118": dta, "geopackage": gpkg,
              "verified_readback": ["CSV", "Excel"] + (["Stata"] if dta else []) + (["GeoPackage"] if gpkg else ["GeoJSON"]),
              "input_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}}
    (OUT / "validation_report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    for stale in [OUT / "japan_us_investment_states.geojson", OUT / "japan_us_investment_projects.geojson"]:
        if gpkg and stale.exists():
            stale.unlink()
    files = sorted(p for p in OUT.iterdir() if p.suffix in {".csv", ".dta", ".do", ".xlsx", ".gpkg", ".geojson", ".md"} or p.name == "validation_report.json")
    with zipfile.ZipFile(OUT / f"{PREFIX}_data.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            archive.write(path, path.name)
        reproduction = inputs + [
            Path(__file__), ROOT / "scripts/requirements-export.txt", ROOT / "scripts/build_data.py", ROOT / "js/i18n.js",
            ROOT / "README.md", OUT / "METHODOLOGY.md", SOURCE / "validation.json",
        ]
        for folder in ("v1", "research", "search-log", "audit"):
            reproduction.extend(p for p in sorted((SOURCE / folder).rglob("*")) if p.is_file())
        for path in reproduction:
            archive.write(path, "reproduction/" + str(path.relative_to(ROOT)))
    manifest = {p.name: {"bytes": p.stat().st_size} for p in sorted(OUT.iterdir()) if p.is_file() and p.name != "manifest.json"}
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "input_sha256"}, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, RuntimeError, KeyError) as error:
        sys.exit("EXPORT FAILED: " + repr(error))
