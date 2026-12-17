#!/usr/bin/env python3
"""Build the version 2 ledger and the map data from research shards.

Run from anywhere with:  python3 -I scripts/build_data.py [--v1] [--strict]

Inputs
  source/research/*.json  one file per research shard:
                          {records, exclusions, handoffs, search_log, open_questions}
  source/schema.json      JSON Schema for one record (data/METHODOLOGY.md section 4)
  source/v1/              frozen version 1 release, used when no shard holds a
                          valid record, or when --v1 is given

Outputs
  source/ledger.csv       one row per valid record (sources counted, not listed)
  source/sources.csv      long table of sources, keyed by record id
  source/exclusions.csv   candidate events the researchers excluded, with reasons
  source/validation.json  shard status, errors, warnings, duplicates, totals
  js/data.js              complete records for exports and on-demand evidence
  js/map-index.js         compact records for the initial map

Rules applied beyond the schema: independent evidence by field, a primary
source, voting power for stakes and funds, threshold and value-basis
consistency, allocation rule, revision chains and likely duplicate events
across shards (same parent, state and year, values within 10%), and the
counted-in-total logic of METHODOLOGY.md section 6. Records with errors are
left out of every output except validation.json. Standard library only; no
network access. The output is deterministic for the same inputs.
"""
import argparse
from collections import defaultdict
import csv
import hashlib
import json
import math
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "source"
RESEARCH = SOURCE / "research"
V1_DIR = SOURCE / "v1"
SCHEMA_PATH = SOURCE / "schema.json"
I18N_PATH = ROOT / "js" / "i18n.js"
DATA_JS = ROOT / "js" / "data.js"
MAP_INDEX_JS = ROOT / "js" / "map-index.js"

START = "2014-01-01"
CUTOFF = "2026-11-27"
THRESHOLD = 50
NOT_COUNTED_STATUS = {"canceled", "withdrawn"}
COMPANY_KINDS = {"acquisition", "minority_stake"}

STATES = {
    "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas", "CA": "California",
    "CO": "Colorado", "CT": "Connecticut", "DE": "Delaware", "DC": "District of Columbia",
    "FL": "Florida", "GA": "Georgia", "HI": "Hawaii", "ID": "Idaho", "IL": "Illinois",
    "IN": "Indiana", "IA": "Iowa", "KS": "Kansas", "KY": "Kentucky", "LA": "Louisiana",
    "ME": "Maine", "MD": "Maryland", "MA": "Massachusetts", "MI": "Michigan", "MN": "Minnesota",
    "MS": "Mississippi", "MO": "Missouri", "MT": "Montana", "NE": "Nebraska", "NV": "Nevada",
    "NH": "New Hampshire", "NJ": "New Jersey", "NM": "New Mexico", "NY": "New York",
    "NC": "North Carolina", "ND": "North Dakota", "OH": "Ohio", "OK": "Oklahoma", "OR": "Oregon",
    "PA": "Pennsylvania", "RI": "Rhode Island", "SC": "South Carolina", "SD": "South Dakota",
    "TN": "Tennessee", "TX": "Texas", "UT": "Utah", "VT": "Vermont", "VA": "Virginia",
    "WA": "Washington", "WV": "West Virginia", "WI": "Wisconsin", "WY": "Wyoming",
}

LEDGER_FIELDS = [
    "id", "parent_en", "parent_ja", "group_en", "group_ja", "investing_entity", "target", "partners",
    "state_code", "city", "lat", "lon", "geo_precision", "project_en", "project_ja",
    "sector_naics2", "record_kind", "value_usd_m", "value_basis", "value_class", "value_qualifier",
    "orig_currency", "orig_value_m", "fx_rate", "fx_date", "jp_share_pct", "jp_value_usd_m", "target_voting_pct", "fund_investment",
    "announce_date", "date_precision", "year", "original_year", "year_allocations", "unallocated_usd_m", "status", "status_date", "status_source",
    "jobs_announced", "supersedes", "superseded_by", "allocation_rule", "below_threshold",
    "confidence", "counted_in_total", "not_counted_reason", "source_count",
    "primary_source_count", "notes", "notes_ja", "origin_lon", "origin_lat", "origin_label",
    "shard",
]
SOURCE_FIELDS = ["id", "source_n", "url", "title", "publisher", "date", "type", "supports",
                 "archived_url", "language", "independent_supports"]
OPTIONAL_NULL = ["target", "partners", "city_ja", "orig_currency", "orig_value_m", "fx_rate",
                 "fx_date", "jp_share_pct", "jp_value_usd_m", "status_date", "status_source",
                 "jobs_announced", "supersedes"]

# Japanese head offices used for flow origins. The ledger has no origin field;
# version 1 origins are reused by company group, then this table, then Tokyo.
TOKYO = (139.749462, 35.686963, "Tokyo")
HQ = {
    "Toyota": (137.156, 35.083, "Toyota City"), "Nissan": (139.638, 35.444, "Yokohama"),
    "Mazda": (132.441, 34.390, "Fuchu (Hiroshima)"), "Panasonic": (135.59, 34.73, "Kadoma"),
    "Denso": (137.003, 34.989, "Kariya"), "Daikin": (135.502, 34.692, "Osaka"),
    "Kubota": (135.502, 34.692, "Osaka"), "Sekisui Chemical": (135.502, 34.692, "Osaka"),
    "Sumitomo Rubber": (135.196, 34.690, "Kobe"), "Kawasaki": (134.997, 34.649, "Akashi"),
    "Kyocera": (135.759, 34.985, "Kyoto"), "Murata": (135.759, 34.985, "Kyoto"),
    "Nidec": (135.759, 34.985, "Kyoto"), "Omron": (135.759, 34.985, "Kyoto"),
    "Shimadzu": (135.759, 34.985, "Kyoto"), "Aisin": (137.149, 35.043, "Kariya"),
    "Toyota Industries": (137.003, 34.989, "Kariya"), "Toyota Tsusho": (136.906, 35.171, "Nagoya"),
    "Suzuki": (137.726, 34.711, "Hamamatsu"), "Yamaha": (137.726, 34.711, "Hamamatsu"),
    "Subaru": TOKYO, "Honda": TOKYO,
}
GROUP_ALIASES = {
    "toyota motor": "Toyota", "honda motor": "Honda", "nissan motor": "Nissan",
    "mazda motor": "Mazda", "subaru": "Subaru", "mitsubishi motors": "Mitsubishi Motors",
    "panasonic holdings": "Panasonic", "panasonic energy": "Panasonic",
    "hitachi": "Hitachi", "softbank group": "SoftBank", "nippon steel": "Nippon Steel",
    "nippon telegraph and telephone": "NTT", "ntt": "NTT", "ntt data group": "NTT",
    "daikin industries": "Daikin", "kawasaki heavy industries": "Kawasaki",
    "mitsubishi heavy industries": "Mitsubishi Heavy Industries",
    "fujifilm holdings": "Fujifilm", "otsuka holdings": "Otsuka",
    "astellas pharma": "Astellas", "takeda pharmaceutical": "Takeda",
    "nippon life insurance": "Nippon Life", "sony group": "Sony", "mitsubishi": "Mitsubishi Corporation",
}
LEGAL_SUFFIX = re.compile(r"(,?\s+(co\.?,?\s*ltd\.?|company,?\s*limited|corporation|corp\.?|company|"
                          r"incorporated|inc\.?|limited|ltd\.?|k\.?k\.?|holdings?|group|plc|co\.?))+$", re.I)

# Version 1 conversion tables, reviewed by hand for all 67 records.
V1_KIND = {
    "al-mazda-toyota-huntsville-2311": "joint_venture", "ak-unisea-dock-2015": "expansion",
    "AZ-fujifilm-mesa-2022": "expansion", "AZ-panasonic-blueyonder-2021-unallocated": "acquisition",
    "ar-nucoryamato-sheetpiling": "joint_venture", "CA-hitachi-globallogic-2021-unallocated": "acquisition",
    "CA-honda-firstelement-2014": "minority_stake", "CO-terumo-douglas-2022": "greenfield",
    "ct-indeed-stamford-2017": "expansion", "de-fujifilm-inkjet-2022": "expansion",
    "dc-mori-601mass-2022": "real_estate", "fl-noven-miami-2024": "expansion",
    "fl-softbank-lumu-2021": "minority_stake", "ga-kubota-gainesville-2022": "expansion",
    "ga-mhi-pooler-2026": "expansion", "hi-mitsui-halepuna-2019": "real_estate",
    "hi-resorttrust-kahala-2014": "real_estate", "ID-sakae-office-2017": "greenfield",
    "IL-ntt-itasca-2020": "greenfield", "IL-tokyo-century-ntt-equity-2024": "minority_stake",
    "IN-toyota-princeton-bev-2024": "expansion", "IA-spiber-clinton-2020": "joint_venture",
    "ks-panasonic-desoto": "greenfield", "ky-astemo-berea-2023": "expansion",
    "ky-toyota-paint-2024": "expansion", "la-bluepoint-ammonia": "joint_venture",
    "me-aqua-ventus-2020": "joint_venture", "md-shimadzu-innovation-2015": "expansion",
    "ma-olympus-westborough-2021": "greenfield", "ma-otsuka-jnana-2024": "acquisition",
    "MI-ntt-secure24-acquisition-2018": "acquisition", "MI-toyota-battery-lab-2023": "expansion",
    "MN-daikin-plymouth-rd-2025": "greenfield", "MN-daikin-technical-institute-2026": "greenfield",
    "ms-yokohama-west-point-2015": "greenfield", "MO-ajinomoto-joplin-2017": "greenfield",
    "MT-pastamontana-line-2017": "expansion", "ne-kawasaki-lincoln": "expansion",
    "NV-panasonic-reno-2021": "greenfield", "nh-fujifilm-dimatix-presence": "greenfield",
    "nj-astellas-iveric-2023": "acquisition", "nm-fujitsu-nmsu-testbed": "joint_venture",
    "nm-fujitsu-quantum": "joint_venture", "ny-sumitomo-tonawanda-2016": "expansion",
    "nc-fujifilm-holly-springs-3200": "greenfield", "nc-toyota-liberty-13900": "greenfield",
    "nd-yamabiko-crary-westfargo": "acquisition", "OH-honda-ev-hub-retooling-2025": "expansion",
    "ok-mitsubishi-pci": "acquisition", "or-ntt-sunpower-2019": "real_estate",
    "pa-nippon-mon-valley-2025": "expansion", "ri-toray-cogeneration-2014": "expansion",
    "sc-toray-moore-2014": "greenfield", "sd-etria-mitchell": "joint_venture",
    "tn-denso-maryville-2017": "expansion", "tn-nttdata-nashville-2021": "greenfield",
    "tx-daikin-waller": "greenfield", "tx-toyota-sanantonio-drivetrain": "expansion",
    "UT-nippn-utahflour-2023": "minority_stake", "vt-omron-onlogic-2026": "acquisition",
    "va-ntt-va3-2016": "greenfield", "wa-sekisui-aim-2019": "acquisition",
    "wa-shreit-ivey-2024": "real_estate", "wa-nlm-2023": "minority_stake",
    "wv-toyota-hybrid-2025": "expansion", "WI-kikkoman-jefferson-2024": "greenfield",
    "WY-kawasaki-jcoal-demo-2023": "greenfield",
}
V1_NAICS = {
    "al-mazda-toyota-huntsville-2311": "31-33", "ak-unisea-dock-2015": "31-33",
    "AZ-fujifilm-mesa-2022": "31-33", "AZ-panasonic-blueyonder-2021-unallocated": "51",
    "ar-nucoryamato-sheetpiling": "31-33", "CA-hitachi-globallogic-2021-unallocated": "54",
    "CA-honda-firstelement-2014": "44-45", "CO-terumo-douglas-2022": "31-33",
    "ct-indeed-stamford-2017": "51", "de-fujifilm-inkjet-2022": "31-33",
    "dc-mori-601mass-2022": "53", "fl-noven-miami-2024": "31-33", "fl-softbank-lumu-2021": "51",
    "ga-kubota-gainesville-2022": "31-33", "ga-mhi-pooler-2026": "31-33",
    "hi-mitsui-halepuna-2019": "72", "hi-resorttrust-kahala-2014": "72",
    "ID-sakae-office-2017": "54", "IL-ntt-itasca-2020": "51",
    "IL-tokyo-century-ntt-equity-2024": "51", "IN-toyota-princeton-bev-2024": "31-33",
    "IA-spiber-clinton-2020": "31-33", "ks-panasonic-desoto": "31-33",
    "ky-astemo-berea-2023": "31-33", "ky-toyota-paint-2024": "31-33",
    "la-bluepoint-ammonia": "31-33", "me-aqua-ventus-2020": "22",
    "md-shimadzu-innovation-2015": "54", "ma-olympus-westborough-2021": "54",
    "ma-otsuka-jnana-2024": "54", "MI-ntt-secure24-acquisition-2018": "51",
    "MI-toyota-battery-lab-2023": "54", "MN-daikin-plymouth-rd-2025": "54",
    "MN-daikin-technical-institute-2026": "61", "ms-yokohama-west-point-2015": "31-33",
    "MO-ajinomoto-joplin-2017": "31-33", "MT-pastamontana-line-2017": "31-33",
    "ne-kawasaki-lincoln": "31-33", "NV-panasonic-reno-2021": "54",
    "nh-fujifilm-dimatix-presence": "31-33", "nj-astellas-iveric-2023": "31-33",
    "nm-fujitsu-nmsu-testbed": "54", "nm-fujitsu-quantum": "54",
    "ny-sumitomo-tonawanda-2016": "31-33", "nc-fujifilm-holly-springs-3200": "31-33",
    "nc-toyota-liberty-13900": "31-33", "nd-yamabiko-crary-westfargo": "31-33",
    "OH-honda-ev-hub-retooling-2025": "31-33", "ok-mitsubishi-pci": "51",
    "or-ntt-sunpower-2019": "53", "pa-nippon-mon-valley-2025": "31-33",
    "ri-toray-cogeneration-2014": "31-33", "sc-toray-moore-2014": "31-33",
    "sd-etria-mitchell": "31-33", "tn-denso-maryville-2017": "31-33",
    "tn-nttdata-nashville-2021": "54", "tx-daikin-waller": "31-33",
    "tx-toyota-sanantonio-drivetrain": "31-33", "UT-nippn-utahflour-2023": "31-33",
    "vt-omron-onlogic-2026": "31-33", "va-ntt-va3-2016": "51", "wa-sekisui-aim-2019": "31-33",
    "wa-shreit-ivey-2024": "53", "wa-nlm-2023": "31-33", "wv-toyota-hybrid-2025": "31-33",
    "WI-kikkoman-jefferson-2024": "31-33", "WY-kawasaki-jcoal-demo-2023": "54",
}
V1_BASIS = {"announced_project_total": "announced_total", "completed_project_total": "reported_cost",
            "acquisition_price": "transaction_equity", "undisclosed": "undisclosed"}
V1_QUALIFIER = {"reported": "exact", "about": "about", "at least": "at_least"}
V1_STATUS = {"announced": "announced", "operating": "operating", "unknown": "unconfirmed",
             "under_construction": "under_construction",
             "closed subsequently": "unconfirmed", "status uncertain; models canceled": "unconfirmed"}
V1_STATUS_NOTE = {
    "closed subsequently": "Version 1 status: the facility later closed. The version 2 status list has no value for a completed facility that closed, so the status reads unconfirmed until the record is re-verified.",
    "status uncertain; models canceled": "Version 1 status: uncertain after the planned models were canceled.",
}
PRIMARY_HINT = re.compile(r"government|governor|state of|commonwealth|county|city of|department|"
                          r"commission|authority|agency|economic development|securities and exchange|"
                          r"sec\b|edgar|university", re.I)
PROSE_WORDS = ("in", "to", "of", "with", "for", "adding", "create", "floors", "underground", "page",
               "half", "late", "summer", "Numeric", "onAugust", "January", "February", "March",
               "April", "May", "June", "July", "August", "September", "October", "November",
               "December")
MISSING_SPACE = re.compile(r"https?://\S+|www\.\S+|(?<![\w/.-])(?P<word>" + "|".join(PROSE_WORDS) + r")(?=\d)")
URL_RE = re.compile(r"https?://[^\s;,)\]]+")


def clean_free_text(value):
    """Insert only reviewed word/number spaces (version 1 prose), preserving URLs."""
    if not isinstance(value, str):
        return value
    return MISSING_SPACE.sub(lambda m: ("on August" if m.group("word") == "onAugust" else m.group(0)) + " "
                             if m.group("word") else m.group(0), value)


# ---------------------------------------------------------------- JSON Schema
JSON_TYPES = {
    "string": lambda v: isinstance(v, str), "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v),
    "null": lambda v: v is None, "array": lambda v: isinstance(v, list),
    "object": lambda v: isinstance(v, dict), "boolean": lambda v: isinstance(v, bool),
}


def schema_check(value, schema, path, errors, warnings):
    """Validate the JSON Schema subset used by source/schema.json."""
    types = schema.get("type")
    if types:
        types = [types] if isinstance(types, str) else types
        if not any(JSON_TYPES[t](value) for t in types):
            errors.append(f"{path}: expected {' or '.join(types)}, got {type(value).__name__}")
            return
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: {value!r} is not one of {schema['enum']}")
    if isinstance(value, str):
        if "minLength" in schema and len(value.strip()) < schema["minLength"]:
            errors.append(f"{path}: shorter than {schema['minLength']} characters")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errors.append(f"{path}: {value!r} does not match {schema['pattern']}")
    if JSON_TYPES["number"](value):
        if "minimum" in schema and value < schema["minimum"]:
            errors.append(f"{path}: {value} is below {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            errors.append(f"{path}: {value} is above {schema['maximum']}")
    if isinstance(value, list):
        if "minItems" in schema and len(value) < schema["minItems"]:
            errors.append(f"{path}: needs at least {schema['minItems']} items")
        for i, item in enumerate(value):
            schema_check(item, schema.get("items", {}), f"{path}[{i}]", errors, warnings)
    if isinstance(value, dict):
        props = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in value:
                errors.append(f"{path}.{key}: required field missing")
        for key, item in value.items():
            if key in props:
                schema_check(item, props[key], f"{path}.{key}", errors, warnings)
            elif schema.get("additionalProperties") is False:
                warnings.append(f"{path}.{key}: field not in schema (ignored)")


# ---------------------------------------------------------------- helpers
def norm_text(value):
    return re.sub(r"\s+", " ", value).strip() if isinstance(value, str) else value


def publisher_key(name):
    """Treat 'Company, via GlobeNewswire' and 'Company Inc.' as one publisher."""
    name = (name or "").lower()
    name = re.split(r"\s*[,(]?\s*(via|through|distributed by)\s+", name)[0]
    name = LEGAL_SUFFIX.sub("", name)
    return re.sub(r"[^a-z0-9぀-ヿ一-鿿]+", "", name)


def alias_key(name):
    name = re.sub(r"\(.*?\)", "", name or "")
    name = name.split("/")[0]
    return re.sub(r"\s+", " ", LEGAL_SUFFIX.sub("", name.strip())).strip().lower()


def group_of(parent_en, aliases):
    key = alias_key(parent_en)
    if key in aliases:
        return aliases[key]
    if key in GROUP_ALIASES:
        return GROUP_ALIASES[key]
    parts = [LEGAL_SUFFIX.sub("", re.sub(r"\(.*?\)", "", part)).strip(" ,")
             for part in re.split(r"\s*[/;]\s*|\s+and\s+(?=[A-Z])", parent_en)]
    parts = [aliases.get(p.lower()) or GROUP_ALIASES.get(p.lower()) or p for p in parts if p]
    return " / ".join(parts) or parent_en


def group_ja_of(parent_ja):
    text = re.sub(r"[（(].*?[）)]", "", parent_ja or "")
    text = re.sub(r"株式会社|相互会社", "", text).strip(" 　")
    return text or None


def year_of(value):
    return int(value[:4]) if isinstance(value, str) and re.match(r"^\d{4}", value) else None


def num(value):
    if value in (None, ""):
        return None
    result = float(value)
    return int(result) if result.is_integer() else round(result, 6)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def js_object(text, name):
    """Read one `const NAME = {...};` table from js/i18n.js as JSON."""
    start = text.index("const " + name + " = {")
    end = text.index("\n  };", start)
    body = text[text.index("{", start):end + 4].rstrip(";").rstrip()
    body = "\n".join(line for line in body.splitlines() if not line.strip().startswith("//"))
    body = re.sub(r",(\s*[}\]])", r"\1", body)
    body = re.sub(r"(?m)^(\s*)([A-Z]{2}):", r'\1"\2":', body)
    return json.loads(body)


# ---------------------------------------------------------------- research shards
def load_shards(report):
    shards = []
    for path in sorted(RESEARCH.glob("*.json")) if RESEARCH.exists() else []:
        entry = {"file": str(path.relative_to(ROOT)), "status": "ok", "records": 0, "valid_records": 0,
                 "exclusions": 0, "handoffs": 0, "search_log": 0, "open_questions": 0, "messages": []}
        report["shards"].append(entry)
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except UnicodeDecodeError as error:
            entry.update(status="unreadable", messages=[str(error)])
            continue
        except json.JSONDecodeError as error:
            entry.update(status="invalid_json", messages=[f"line {error.lineno}, column {error.colno}: {error.msg} (file may still be in progress)"])
            continue
        if not isinstance(data, dict):
            entry.update(status="invalid_structure", messages=["top level is not an object"])
            continue
        for key in ["records", "exclusions", "handoffs", "search_log", "open_questions"]:
            if key not in data:
                entry["messages"].append(f"missing '{key}' (treated as empty)")
            elif not isinstance(data[key], list):
                entry["messages"].append(f"'{key}' is not a list (ignored)")
                data[key] = []
            entry[key if key != "records" else "records"] = len(data.get(key) or [])
        if entry["messages"]:
            entry["status"] = "partial"
        entry["completed"] = data.get("completed")
        entry["shard"] = data.get("shard")
        shards.append((path.stem, data, entry))
    return shards


def normalize(record, warnings):
    rec = {k: norm_text(v) if isinstance(v, str) else v for k, v in record.items()}
    for key in OPTIONAL_NULL:
        rec.setdefault(key, None)
    for key in ("target", "partners", "city_ja", "supersedes", "status_source", "status_date"):
        if rec.get(key) == "":
            rec[key] = None
    if "date_precision" not in rec and isinstance(rec.get("announce_date"), str):
        rec["date_precision"] = {10: "day", 7: "month", 4: "year"}.get(len(rec["announce_date"]))
        warnings.append("date_precision missing; inferred from announce_date")
    value = rec.get("value_usd_m")
    if "below_threshold" not in rec and (value is None or JSON_TYPES["number"](value)):
        rec["below_threshold"] = int(value is not None and value < THRESHOLD)
        warnings.append("below_threshold missing; inferred from value_usd_m")
    if isinstance(rec.get("partners"), list):
        rec["partners"] = "; ".join(str(x) for x in rec["partners"]) or None
    if rec.get("geo_precision") is None and "geo_precision" in record:
        rec["geo_precision"] = "city" if rec.get("city") else "state"
        warnings.append("geo_precision blank; inferred " + rec["geo_precision"])
    if isinstance(rec.get("sources"), list):
        rec["sources"] = [dict(s, archived_url=s.get("archived_url") or None) if isinstance(s, dict) else s
                          for s in rec["sources"]]
    return rec


def rule_check(rec, errors, warnings, legacy=False):
    """Cross-field rules from METHODOLOGY.md sections 3, 5, 6 and 7."""
    add = warnings.append if legacy else errors.append
    sources = [s for s in rec.get("sources") or [] if isinstance(s, dict)]
    urls = [s.get("url") for s in sources]
    if len(set(urls)) < len(urls):
        warnings.append("sources: the same URL is listed twice")
    for source in sources:
        if not set(source.get("independent_supports") or []) <= set(source["supports"]):
            add("sources: independent_supports must be a subset of supports")
    value = rec.get("value_usd_m")
    below = rec.get("below_threshold")
    if value is not None and below != int(value < THRESHOLD):
        errors.append(f"below_threshold is {below} but value is {value}")
    if value is None and not legacy:
        warnings.append("value undisclosed: the USD 50M threshold cannot be verified (METHODOLOGY 3.3)")
    basis = rec.get("value_basis")
    if (value is None) != (basis == "undisclosed"):
        errors.append(f"value_basis {basis!r} is inconsistent with value {value!r}")
    date = rec.get("announce_date")
    if isinstance(date, str) and not legacy and not (START[:len(date)] <= date <= CUTOFF[:len(date)]):
        errors.append(f"announce_date {date} is outside {START} to {CUTOFF}")
    kind = rec.get("record_kind")
    rule = rec.get("allocation_rule")
    if kind in COMPANY_KINDS and rule != "target_hq":
        errors.append(f"{kind} must use allocation_rule target_hq")
    if kind and kind not in COMPANY_KINDS and rule != "site":
        errors.append(f"{kind} must use allocation_rule site")
    if kind in COMPANY_KINDS and not rec.get("target") and not legacy:
        warnings.append("target is blank for an acquisition or stake")
    share = rec.get("jp_share_pct")
    # jp_share_pct is the Japanese share of the event (METHODOLOGY 4), not the
    # stake bought in the target, so a 100% Japanese-funded minority stake is
    # valid. The 10% to 50% target stake of a minority_stake is stated in notes.
    if share is not None and share < 10:
        errors.append(f"jp_share_pct {share}% is below the 10% FDI threshold")
    jp_value = rec.get("jp_value_usd_m")
    if jp_value is not None and share is not None and value:
        if abs(jp_value - value * share / 100) > max(0.5, 0.02 * value):
            warnings.append("jp_value_usd_m does not equal value_usd_m times jp_share_pct")
    currency = rec.get("orig_currency")
    if currency and currency != "USD" and any(rec.get(k) in (None, "") for k in ("orig_value_m", "fx_rate", "fx_date")):
        errors.append("orig_currency set without orig_value_m, fx_rate and fx_date")
    if (rec.get("lat") is None) != (rec.get("lon") is None):
        errors.append("lat and lon must both be set or both be blank")
    if rec.get("geo_precision") != "state" and not rec.get("city"):
        warnings.append("city is blank but geo_precision is not state")
    if rec.get("notes") and not rec.get("notes_ja") and not legacy:
        errors.append("notes_ja is blank")
    if rec.get("status") not in (None, "announced") and not rec.get("status_source") and not legacy:
        warnings.append("status_source is blank")
    rid = rec.get("id") or ""
    # Version 1 ids are kept unchanged so links and citations stay stable
    # (METHODOLOGY 4, `id`); they are exempt from the pattern and year checks.
    if not legacy and rid in V1_IDS:
        return
    if not legacy and not re.fullmatch(r"[a-z]{2}-[a-z0-9]+(-[a-z0-9]+)*-(19|20)[0-9]{2}", rid):
        warnings.append("id does not follow <state>-<parent>-<short>-<year> in lowercase")
    if not legacy and isinstance(rec.get("state_code"), str) and not rid.startswith(rec["state_code"].lower() + "-"):
        warnings.append("id does not start with the state code")
    if not legacy and year_of(date) and not rid.endswith(str(year_of(date))):
        warnings.append("id year differs from announce_date year")


def load_v1_ids():
    """Ids published in version 1: the `id` column of the version 1 release of
    data/japan_us_investment_records.csv. The frozen copy in source/v1/ is read
    first, because scripts/export_dataset.py rewrites data/ with version 2 ids."""
    for path in (V1_DIR / "records_v1.csv", ROOT / "data" / "japan_us_investment_records.csv"):
        if path.exists():
            with path.open(encoding="utf-8-sig", newline="") as handle:
                return frozenset(row["id"] for row in csv.DictReader(handle) if row.get("id"))
    return frozenset()


V1_IDS = load_v1_ids()

SECTOR_RANGE = {"31": "31-33", "32": "31-33", "33": "31-33", "44": "44-45", "45": "44-45",
                "48": "48-49", "49": "48-49"}


GROUP_PUBLISHER_ALIASES = {
    "unitedstatessteel": "nipponsteel",
    "unitedstatessteelcorp": "nipponsteel",
    "unitedstatessteelcorporation": "nipponsteel",
    "ussteel": "nipponsteel",
    "bridgestoneamericas": "bridgestone",
    "pharmavite": "otsuka",
    "hino": "toyota",
    "hinomotors": "toyota",
    "toyotamotornorthamerica": "toyota",
    "americanhonda": "honda",
    "americanhondamotor": "honda",
    "sony": "sony",
}

_PUBLISHER_SUFFIX_RE = re.compile(
    r"\s*\((?:sec filing|pressroom|newsroom|ir|investor relations)\)\s*$",
    re.I,
)


def _norm_pub_part(text):
    cleaned = _PUBLISHER_SUFFIX_RE.sub("", (text or "").strip())
    return publisher_key(cleaned)


def canonical_publisher(publisher, rec):
    """Merge parent, subsidiary, SEC-filing, and joint-release labels within the same corporate group."""
    raw = (publisher or "").strip()
    if not raw:
        return ""
    group_terms = []
    for field in ("group_en", "parent_en", "investing_entity"):
        val = _norm_pub_part(rec.get(field) or "")
        if val and len(val) >= 4:
            group_terms.append(val)
    canonical_group = group_terms[0] if group_terms else None

    # Split joint releases like "X and Y" or "X & Y" to detect overlap with the corporate group
    parts = [p.strip() for p in re.split(r"\s+(?:and|&)\s+", raw, flags=re.I) if p.strip()]
    if not parts:
        parts = [raw]

    for part in parts:
        k = _norm_pub_part(part)
        if not k:
            continue
        for alias, grp in GROUP_PUBLISHER_ALIASES.items():
            if k == alias or k.startswith(alias):
                return "group:" + grp
        if canonical_group:
            for term in group_terms:
                if k == term or k.startswith(term) or term.startswith(k):
                    return "group:" + canonical_group

    return _norm_pub_part(raw) or publisher_key(raw)


def evidence(rec):
    """Count attested original reporting by field, never publisher labels alone."""
    publishers = defaultdict(set)
    primary = False
    primary_value_supported = False
    supported_fields = set()
    all_publishers = set()
    voting_evidence = False
    for source in rec["sources"]:
        sup = source.get("supports") or []
        supported_fields.update(sup)
        if source["type"] == "primary" and "value" in sup:
            primary_value_supported = True
        publisher = canonical_publisher(source["publisher"], rec)
        fields = source.get("independent_supports", [])
        if not publisher or not fields:
            continue
        all_publishers.add(publisher)
        primary |= source["type"] == "primary" and "value" in fields
        voting_evidence |= "voting_power" in fields
        for field in fields:
            publishers[field].add(publisher)
    required = {"value", "date", "location", "parent"}
    corroborated = (primary and len(all_publishers) >= 2 and
                    all(publishers[field] for field in required) and
                    len(publishers["value"]) >= 2)
    primary_verified = primary_value_supported and required <= supported_fields
    return publishers, corroborated, voting_evidence, primary, primary_verified, primary_value_supported


def assess(rec, superseded):
    if rec["confidence"] == "v1_unverified":
        return False, "confidence v1_unverified"
    publishers, corroborated, voting_evidence, primary, primary_verified, primary_value_supported = evidence(rec)
    low = rec["confidence"] == "low"
    needs_vote = rec["record_kind"] == "minority_stake" or rec.get("fund_investment")
    voting_ok = not needs_vote or (voting_evidence and (rec.get("target_voting_pct") or 0) >= 10)
    if rec.get("fund_investment"):
        voting_ok = voting_ok and bool(publishers["jp_share"]) and (rec.get("jp_share_pct") or 0) >= 10
    rec["confidence"] = ("high" if corroborated else "medium") if primary_verified and voting_ok and not low else "low"
    if rec.get("value_usd_m") is None:
        return False, "value undisclosed"
    if rec["id"] in superseded:
        return False, "superseded by " + superseded[rec["id"]]
    if rec.get("status") in NOT_COUNTED_STATUS:
        return False, "status " + rec["status"]
    if not voting_ok:
        return False, "voting power under 10% or unverified"
    if not primary_verified:
        return False, "no primary value source" if not primary_value_supported else "missing required source fields"
    if low:
        return False, "confidence low"
    if rec.get("value_qualifier") == "up_to" and rec.get("record_kind") in ("acquisition", "minority_stake"):
        return False, "maximum contingent value"
    return True, None


VALUE_CLASSES = {
    "announced_total": "announced budget",
    "reported_cost": "paid or reported spent",
    "transaction_equity": "paid or reported spent",
    "transaction_enterprise": "paid or reported spent",
}


def allocate_years(rec, by_id):
    """Allocate a record's final value over all announcement years in its chain."""
    chain = [rec]
    while chain[-1].get("supersedes"):
        chain.append(by_id[chain[-1]["supersedes"]])
    if rec.get("value_usd_m") == 0:
        return chain[-1].get("year"), {rec["year"]: 0}
    # Each segment ends at a verified cumulative amount. A missing checkpoint
    # leaves the increase across its interval without a unique year.
    segments = []
    previous = 0
    interval_years = set()
    for version in reversed(chain):
        interval_years.add(version["year"])
        amount = version.get("value_usd_m")
        if amount is None or (version is not rec and not evidence(version)[1]):
            continue
        delta = amount - previous
        if delta > 0:
            year = version["year"] if len(interval_years) == 1 else None
            segments.append([year, delta])
        elif delta < 0:
            remaining = -delta
            for segment in reversed(segments):
                reduction = min(segment[1], remaining)
                segment[1] -= reduction
                remaining -= reduction
                if remaining <= 0:
                    break
        previous = amount
        interval_years.clear()
    buckets = defaultdict(float)
    for year, amount in segments:
        if year is not None and amount > 0:
            buckets[year] += amount
    return chain[-1].get("year"), dict(buckets)


def link_supersedes(records, report, legacy=False):
    by_id = {r["id"]: r for r in records}
    superseded = {}
    for rec in records:
        target = rec.get("supersedes")
        if not target:
            continue
        if target == rec["id"]:
            rec["_errors"].append("supersedes itself")
        elif target not in by_id:
            rec["_errors"].append(f"supersedes {target!r}, which is not in the ledger")
        elif target in superseded:
            rec["_errors"].append(f"supersedes {target!r}, which already has a successor")
        elif rec.get("announce_date", "") < by_id[target].get("announce_date", ""):
            rec["_errors"].append(f"supersedes {target!r}, which has a later announcement")
        else:
            superseded[target] = rec["id"]
    for start in list(superseded):
        seen, node = set(), start
        while node in superseded:
            if node in seen:
                by_id[start]["_errors"].append("supersedes chain forms a cycle")
                break
            seen.add(node)
            node = superseded[node]
    invalid = {rec["id"] for rec in records if rec["_errors"]}
    while True:
        dependents = [rec for rec in records if rec["id"] not in invalid and rec.get("supersedes") in invalid]
        if not dependents:
            break
        for rec in dependents:
            rec["_errors"].append("supersedes an invalid record")
            invalid.add(rec["id"])
    return {old: new for old, new in superseded.items() if old not in invalid and new not in invalid}


def likely_duplicates(records):
    groups = {}
    for rec in records:
        if rec.get("value_usd_m") is None:
            continue
        key = (alias_key(rec.get("parent_en")), rec.get("state_code"), year_of(rec.get("announce_date")))
        groups.setdefault(key, []).append(rec)
    pairs = []
    for key, rows in groups.items():
        for i, a in enumerate(rows):
            for b in rows[i + 1:]:
                if a.get("supersedes") == b["id"] or b.get("supersedes") == a["id"]:
                    continue
                va, vb = a["value_usd_m"], b["value_usd_m"]
                if max(va, vb) == 0 or abs(va - vb) / max(va, vb) <= 0.10:
                    pairs.append({"ids": [a["id"], b["id"]], "shards": [a.get("_shard"), b.get("_shard")],
                                  "parent": key[0], "state": key[1], "year": key[2],
                                  "values_usd_m": [va, vb]})
    return pairs


# ---------------------------------------------------------------- version 1
def convert_v1(report):
    csv_path = V1_DIR / "records_v1.csv"
    if not csv_path.exists():
        csv_path = ROOT / "data" / "japan_us_investment_records.csv"
    rows = list(csv.DictReader(csv_path.open(encoding="utf-8-sig", newline="")))
    if not rows or "firm_group" not in rows[0]:
        raise SystemExit(f"BUILD FAILED: {csv_path} is not a version 1 ledger and source/v1/ is missing")
    extras_path = V1_DIR / "map_extras_v1.json"
    extras = json.loads(extras_path.read_text(encoding="utf-8")) if extras_path.exists() else {"records": {}}
    i18n = I18N_PATH.read_text(encoding="utf-8")
    companies_ja, projects_ja = js_object(i18n, "COMPANIES_JA"), js_object(i18n, "PROJECTS_JA")
    firms_ja, cities_ja = js_object(i18n, "FIRMS_JA"), js_object(i18n, "CITIES_JA")
    report["inputs"] = {str(csv_path.relative_to(ROOT)): sha256(csv_path), "js/i18n.js": sha256(I18N_PATH)}
    if extras_path.exists():
        report["inputs"][str(extras_path.relative_to(ROOT))] = sha256(extras_path)
    cleanups, records = [], []
    for r in rows:
        rid = r["id"]
        extra = extras.get("records", {}).get(rid, {})
        kind = V1_KIND[rid]
        value = num(r["amount_usd_million"])
        date = r["announcement_date"] or None
        year = year_of(date) or (int(extra["year"]) if extra.get("year") else None)
        status = r["status"]
        if status == "completed":
            status = "closed_deal" if kind in COMPANY_KINDS or r["record_kind"] != "documented project" and kind == "real_estate" else "operating"
        else:
            status = V1_STATUS[status]
            if kind in COMPANY_KINDS and status == "operating":
                status = "closed_deal"
        notes = []
        for key in ("allocation_note", "investor_commitment_note"):
            text = r.get(key) or ""
            cleaned = clean_free_text(text)
            if cleaned != text:
                cleanups.append({"id": rid, "field": key, "before": text, "after": cleaned})
            if cleaned:
                notes.append(cleaned)
        if r["status"] in V1_STATUS_NOTE:
            notes.append(V1_STATUS_NOTE[r["status"]])
        if r["record_kind"] in ("existing presence", "cooperation agreement",
                                "ownership transfer between Japanese-affiliated parties"):
            notes.insert(0, f"Version 1 record type: {r['record_kind']}.")
        if value is None and r["amount_basis"] != "undisclosed":
            notes.append("No state-allocated value in version 1, so the record is not in the total.")
        sources = [{"url": r["source_url"], "title": clean_free_text(r["source_title"]) or urlparse(r["source_url"]).netloc,
                    "publisher": r["source_publisher"] or urlparse(r["source_url"]).netloc,
                    "date": r["source_date"] or None,
                    "type": "primary" if (PRIMARY_HINT.search(r["source_publisher"] or "") or alias_key(r["firm_group"]).split(" ")[0] in (r["source_publisher"] or "").lower()) else "secondary",
                    "supports": ["value", "date", "location", "status"], "archived_url": None, "language": "en"}]
        seen = {r["source_url"]}
        if r.get("origin_source_url") and r["origin_source_url"] not in seen:
            seen.add(r["origin_source_url"])
            host = urlparse(r["origin_source_url"]).netloc
            sources.append({"url": r["origin_source_url"], "title": "Company profile (" + host + ")",
                            "publisher": host, "date": None, "type": "primary", "supports": ["parent"],
                            "archived_url": None, "language": None})
        for url in URL_RE.findall((r.get("evidence_summary") or "") + " " + (r.get("allocation_note") or "")):
            url = url.rstrip(".")
            if url in seen:
                continue
            seen.add(url)
            host = urlparse(url).netloc
            sources.append({"url": url, "title": host + urlparse(url).path[:48], "publisher": host, "date": None,
                            "type": "secondary", "supports": ["status"], "archived_url": None, "language": None})
        group = r["firm_group"]
        ja = companies_ja.get(group)
        rec = {
            "id": rid, "parent_en": r["japanese_parent"], "parent_ja": ja[0] if ja else None,
            "group_en": group, "group_ja": ja[0] if ja else None, "group_kana": ja[1] if ja else None,
            "investing_entity": r["firm"], "investing_entity_ja": firms_ja.get(r["firm"]),
            "target": r["firm"] if kind in COMPANY_KINDS else None, "partners": None,
            "state_code": r["state_code"], "city": r["city"] or None, "city_ja": cities_ja.get(r["city"]),
            "lat": num(r["latitude"]), "lon": num(r["longitude"]),
            "geo_precision": "state" if r["dest_kind"] == "state" else "city",
            "project_en": clean_free_text(r["project_name"]), "project_ja": projects_ja.get(rid),
            "sector_naics2": V1_NAICS[rid], "record_kind": kind, "value_usd_m": value,
            "value_basis": V1_BASIS[r["amount_basis"]] if value is not None else "undisclosed",
            "value_qualifier": V1_QUALIFIER[r["amount_qualifier"]],
            "orig_currency": None, "orig_value_m": None, "fx_rate": None, "fx_date": None,
            "jp_share_pct": None, "jp_value_usd_m": None,
            "announce_date": date or (str(year) if year else None),
            "date_precision": "day" if date else ("year" if year else None), "year": year,
            "status": status, "status_date": None, "status_source": None, "jobs_announced": None,
            "supersedes": None, "allocation_rule": "target_hq" if kind in COMPANY_KINDS else "site",
            "below_threshold": int(value is not None and value < THRESHOLD),
            "sources": sources, "confidence": "v1_unverified",
            "notes": " ".join(notes), "notes_ja": "",
            "origin_lon": num(r["origin_longitude"]), "origin_lat": num(r["origin_latitude"]),
            "origin_label": extra.get("origin_label") or r["origin_city_japan"],
            "v1_record_kind": r["record_kind"], "v1_status": r["status"], "_shard": "v1",
            "_errors": [], "_warnings": [],
        }
        rule_check(rec, rec["_errors"], rec["_warnings"], legacy=True)
        records.append(rec)
    report["v1_text_cleanups"] = cleanups
    return records, extras.get("as_of") or "2026-10-29"


# ---------------------------------------------------------------- main build
def build(force_v1=False):
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    report = {"build": "scripts/build_data.py", "methodology": "data/METHODOLOGY.md (version 3)",
              "cutoff": CUTOFF, "threshold_usd_m": THRESHOLD, "shards": [], "errors": [],
              "warnings": [], "duplicate_ids": [], "likely_duplicate_events": [],
              "open_questions": [], "handoffs": []}
    shards = load_shards(report)
    candidates, exclusions = [], []
    for stem, data, entry in shards:
        for i, raw in enumerate(data.get("records") or []):
            if not isinstance(raw, dict):
                report["errors"].append({"shard": stem, "index": i, "id": None, "messages": ["record is not an object"]})
                continue
            warnings = []
            rec = normalize(raw, warnings)
            errors = []
            schema_check(rec, schema, "record", errors, warnings)
            if not errors:
                rule_check(rec, errors, warnings)
            rec.update(_shard=stem, _index=i, _errors=errors, _warnings=warnings)
            candidates.append(rec)
        for item in data.get("exclusions") or []:
            row = {"shard": stem}
            if isinstance(item, dict):
                for key, value in item.items():
                    row[key] = " | ".join(map(str, value)) if isinstance(value, list) else value
            else:
                row["description"] = str(item)
            exclusions.append(row)
        report["open_questions"] += [{"shard": stem, "question": q} for q in data.get("open_questions") or []]
        report["handoffs"] += [{"shard": stem, "handoff": h} for h in data.get("handoffs") or []]
    # Duplicate ids: the first occurrence (by file name, then position) wins.
    first = {}
    for rec in candidates:
        rid = rec.get("id")
        if isinstance(rid, str) and rid in first:
            rec["_errors"].append(f"duplicate id; first defined in {first[rid]['_shard']}")
            report["duplicate_ids"].append({"id": rid, "shards": [first[rid]["_shard"], rec["_shard"]]})
        elif isinstance(rid, str):
            first[rid] = rec
    pool = [r for r in candidates if not r["_errors"]]
    superseded = link_supersedes(pool, report)
    research_valid = [r for r in pool if not r["_errors"]]
    mode = "research" if research_valid and not force_v1 else "v1"
    if mode == "v1":
        records, as_of = convert_v1(report)
        superseded = {}
        report["mode_reason"] = "--v1 flag" if force_v1 else "no research shard holds a valid record"
    else:
        records, as_of = research_valid, CUTOFF
        for rec in records:
            rec["sector_naics2"] = SECTOR_RANGE.get(rec["sector_naics2"], rec["sector_naics2"])
        report["mode_reason"] = f"{len(research_valid)} valid research record(s)"
        aliases = {}
        v1_origin = {}
        v1_csv = V1_DIR / "records_v1.csv"
        if v1_csv.exists():
            for r in csv.DictReader(v1_csv.open(encoding="utf-8-sig", newline="")):
                aliases[alias_key(r["japanese_parent"])] = r["firm_group"]
                aliases[alias_key(r["firm_group"])] = r["firm_group"]
                v1_origin.setdefault(r["firm_group"], (num(r["origin_longitude"]), num(r["origin_latitude"]), r["origin_city_japan"]))
        companies_ja = js_object(I18N_PATH.read_text(encoding="utf-8"), "COMPANIES_JA")
        names_ja = {}
        for rec in records:
            rec["group_en"] = group_of(rec["parent_en"], aliases)
            names_ja.setdefault(rec["group_en"], {}).setdefault(group_ja_of(rec["parent_ja"]), 0)
            names_ja[rec["group_en"]][group_ja_of(rec["parent_ja"])] += 1
        for rec in records:
            options = names_ja[rec["group_en"]]
            known = companies_ja.get(rec["group_en"])
            rec["group_ja"] = known[0] if known else sorted(options, key=lambda k: (-options[k], k or ""))[0]
            lon, lat, label = v1_origin.get(rec["group_en"]) or HQ.get(rec["group_en"]) or TOKYO
            rec.update(origin_lon=lon, origin_lat=lat, origin_label=label,
                       year=year_of(rec["announce_date"]), investing_entity_ja=None,
                       group_kana=known[1] if known else None)
        report["inputs"] = {str(p.relative_to(ROOT)): sha256(p) for p in sorted(RESEARCH.glob("*.json"))}
    report["mode"] = mode
    by_id = {r["id"]: r for r in records}
    for rec in records:
        ok, reason = assess(rec, superseded)
        rec["value_class"] = VALUE_CLASSES.get(rec["value_basis"])
        original, allocations = allocate_years(rec, by_id)
        rec["original_year"] = original
        rec["_year_allocations"] = allocations if ok else {}
        rec["year_allocations"] = json.dumps(rec["_year_allocations"], separators=(",", ":")) if ok else None
        rec["unallocated_usd_m"] = round(rec["value_usd_m"] - sum(allocations.values()), 8) if ok else None
        rec["counted_in_total"] = int(ok)
        rec["not_counted_reason"] = reason
        rec["superseded_by"] = superseded.get(rec["id"])
    for rec in records:
        rec["fund_investment"] = int(rec.get("fund_investment", 0))
    report["likely_duplicate_events"] = likely_duplicates(records)
    for rec in candidates + (records if mode == "v1" else []):
        if rec["_errors"]:
            report["errors"].append({"shard": rec["_shard"], "index": rec.get("_index"), "id": rec.get("id"), "messages": rec["_errors"]})
        if rec["_warnings"]:
            report["warnings"].append({"shard": rec["_shard"], "id": rec.get("id"), "messages": rec["_warnings"]})
    for entry in report["shards"]:
        stem = Path(entry["file"]).stem
        entry["valid_records"] = sum(1 for r in research_valid if r["_shard"] == stem)
        entry["records_with_errors"] = sum(1 for r in candidates if r["_shard"] == stem and r["_errors"])
    records.sort(key=lambda r: (r["state_code"], -(r["value_usd_m"] or -1), r["id"]))
    totals = [r["value_usd_m"] for r in records if r["counted_in_total"]]
    report["summary"] = {
        "records": len(records), "counted_records": len(totals),
        "total_usd_m": round(sum(totals), 6),
        "states_with_records": len({r["state_code"] for r in records}),
        "states_with_total": len({r["state_code"] for r in records if r["counted_in_total"]}),
        "counted_groups": len({r["group_en"] for r in records if r["counted_in_total"]}),
        "independence_review_pending_records": sum(r["not_counted_reason"] == "independence review pending" for r in records),
        "single_independent_source_records": sum(r["not_counted_reason"] == "single independent source" for r in records),
        "below_threshold_records": sum(r["below_threshold"] for r in records),
        "exclusions": len(exclusions),
        "research_candidates": len(candidates), "research_valid": len(research_valid),
        "error_records": len(report["errors"]), "warning_records": len(report["warnings"]),
    }
    return mode, as_of, records, exclusions, report


def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore", lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: ("" if row.get(k) is None else row.get(k)) for k in fields})


def map_record(rec):
    """Fields the site reads. Names follow METHODOLOGY.md, plus derived fields."""
    return {
        "id": rec["id"], "group": rec["group_en"], "group_ja": rec.get("group_ja"),
        "group_kana": rec.get("group_kana"), "parent_en": rec["parent_en"], "parent_ja": rec.get("parent_ja"),
        "entity": rec.get("investing_entity"), "entity_ja": rec.get("investing_entity_ja"),
        "target": rec.get("target"), "partners": rec.get("partners"),
        "state": rec["state_code"], "city": rec.get("city"), "city_ja": rec.get("city_ja"),
        "lat": rec.get("lat"), "lon": rec.get("lon"), "geo": rec.get("geo_precision"),
        "project_en": rec["project_en"], "project_ja": rec.get("project_ja"),
        "sector": rec.get("sector_naics2"), "kind": rec["record_kind"], "value": rec.get("value_usd_m"),
        "basis": rec["value_basis"], "qualifier": rec["value_qualifier"],
        "jp_share": rec.get("jp_share_pct"), "jp_value": rec.get("jp_value_usd_m"),
        "date": rec.get("announce_date"), "year": rec.get("year"), "status": rec["status"],
        "value_class": rec.get("value_class"),
        "year_allocations": rec["_year_allocations"] if rec.get("supersedes") and rec["counted_in_total"] else None,
        "unallocated_usd_m": rec.get("unallocated_usd_m") or None,
        "status_date": rec.get("status_date"), "alloc": rec["allocation_rule"],
        "below": rec["below_threshold"], "supersedes": rec.get("supersedes"),
        "superseded_by": rec.get("superseded_by"), "confidence": rec["confidence"],
        "counted": bool(rec["counted_in_total"]), "not_counted": rec.get("not_counted_reason"),
        "notes": rec.get("notes") or "", "notes_ja": rec.get("notes_ja") or "",
        "jobs": rec.get("jobs_announced"),
        "sources": [{k: s.get(k) for k in ("url", "title", "publisher", "date", "type", "archived_url", "language")}
                    for s in rec.get("sources") or []],
        "origin": [rec.get("origin_lon"), rec.get("origin_lat")], "origin_label": rec.get("origin_label"),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--v1", action="store_true", help="convert the frozen version 1 release even if research records exist")
    parser.add_argument("--strict", action="store_true", help="exit with status 1 when any record has an error")
    parser.add_argument("--check", action="store_true", help="validate and print the report without writing files")
    args = parser.parse_args()
    mode, as_of, records, exclusions, report = build(force_v1=args.v1)
    summary = report["summary"]
    if not args.check:
        ledger = [dict(r, source_count=len(r["sources"]), shard=r["_shard"],
                       primary_source_count=sum(s.get("type") == "primary" for s in r["sources"])) for r in records]
        write_csv(SOURCE / "ledger.csv", LEDGER_FIELDS, ledger)
        write_csv(SOURCE / "sources.csv", SOURCE_FIELDS, [
            dict(s, id=r["id"], source_n=n, supports=";".join(s.get("supports") or []),
                 independent_supports=";".join(s.get("independent_supports") or []))
            for r in records for n, s in enumerate(r["sources"], 1)])
        ex_fields = ["shard"] + sorted({k for row in exclusions for k in row} - {"shard"})
        if len(ex_fields) == 1:
            ex_fields += ["parent_en", "state_code", "project_en", "value_usd_m", "reason", "sources"]
        write_csv(SOURCE / "exclusions.csv", ex_fields, exclusions)
        report["outputs"] = {}
        payload = {
            "version": 3, "mode": mode, "asOf": as_of, "cutoff": CUTOFF, "start": START,
            "threshold": THRESHOLD, "yearMin": 2014, "yearMax": int(CUTOFF[:4]),
            "total": summary["total_usd_m"], "recordCount": summary["records"],
            "states": [{"code": c, "name": n} for c, n in STATES.items()],
            "records": [map_record(r) for r in records],
        }
        body = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
        DATA_JS.write_text("// Generated by scripts/build_data.py from " +
                           ("source/v1 (version 1 records in the version 3 shape)" if mode == "v1" else "source/research") +
                           f". {summary['records']} records, {summary['counted_records']} in the total, "
                           f"USD {summary['total_usd_m']:,} million. Do not edit by hand.\nwindow.MAP_DATA = " + body + ";\n",
                           encoding="utf-8")
        # Keep the complete records available to the export tool and the detail
        # panel. Do not send notes, citations or unused metadata on startup.
        index = dict(payload, detailsVersion=sha256(DATA_JS)[:16], records=[
            {key: value for key, value in record.items()
             if value is not None and key not in {"notes", "notes_ja", "sources", "city", "city_ja", "geo",
                                                  "date", "status_date", "supersedes", "jobs", "origin_label"}}
            for record in payload["records"]
        ])
        MAP_INDEX_JS.write_text("// Generated by scripts/build_data.py. Do not edit by hand.\nwindow.MAP_INDEX = " +
                                json.dumps(index, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
        for path in [SOURCE / "ledger.csv", SOURCE / "sources.csv", SOURCE / "exclusions.csv", DATA_JS, MAP_INDEX_JS]:
            report["outputs"][str(path.relative_to(ROOT))] = sha256(path)
        (SOURCE / "validation.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"mode: {mode} ({report['mode_reason']})")
    for entry in report["shards"]:
        print(f"  shard {entry['file']}: {entry['status']}, {entry['records']} records, "
              f"{entry['valid_records']} valid" + (f"; {'; '.join(entry['messages'])}" if entry["messages"] else ""))
    print(f"records: {summary['records']}, counted: {summary['counted_records']}, total: USD {summary['total_usd_m']:,} million, "
          f"states with a total: {summary['states_with_total']}")
    print(f"errors: {summary['error_records']} record(s), warnings: {summary['warning_records']} record(s), "
          f"duplicate ids: {len(report['duplicate_ids'])}, likely duplicate events: {len(report['likely_duplicate_events'])}")
    if args.strict and report["errors"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
