"""
inspect_pbix.py - look inside a Power BI .pbix file on any OS (macOS included), no Power BI needed.

    .venv/bin/python tools/inspect_pbix.py BeanCounter_Day2.pbix            readable model report
    .venv/bin/python tools/inspect_pbix.py BeanCounter_Day2.pbix --json     the same, as JSON
    .venv/bin/python tools/inspect_pbix.py BeanCounter_Day2.pbix --rubric   check against the course model
    .venv/bin/python tools/inspect_pbix.py BeanCounter_Day2.pbix --rubric --day 2   only what Days 1-2 build
    python3 inspect_pbix.py MyModel.pbix --rubric --data ~/BeanCounter/clean      standalone copy of this file

It reads the VertiPaq data model inside the file with the open-source `pbixray` library: tables, row
counts, column cardinality and storage size, relationships, measures, calculated columns, DAX
user-defined functions and the Power Query (M) behind each table. It never modifies the file.

What it can't see: the report pages and visuals, or files saved as PBIP (those are plain text
already: open the folder in VS Code). A .pbix saved with no data loaded has nothing to measure.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# TOM DataType enum -> readable name
DATATYPES = {1: "auto", 2: "text", 6: "int64", 8: "double", 9: "datetime", 10: "decimal", 11: "boolean",
             17: "binary", 19: "unknown", 20: "variant"}
COLTYPES = {1: "data", 2: "calculated", 3: "row-number", 4: "calc-table"}

# ----------------------------------------------------------------------------- the course's expected model
EXPECTED_TABLES = ["Sales", "Products", "Stores", "Members", "Date", "Budget", "Weather"]
# (from table, from column, to table, to column, must be active?)  -- the Day 2 relationships
EXPECTED_RELS = [
    ("Sales", "ProductID", "Products", "ProductID", True),
    ("Sales", "StoreID", "Stores", "StoreID", True),
    ("Sales", "MemberID", "Members", "MemberID", True),
    ("Sales", "OrderDate", "Date", "Date", True),
    ("Sales", "ShipDate", "Date", "Date", False),
    ("Budget", "StoreID", "Stores", "StoreID", True),
    ("Budget", "MonthStart", "Date", "Date", True),
    ("Budget", "Category", "Products", "Category", True),
    ("Weather", "Date", "Date", "Date", True),
]
DAY5_RELS = [("Stores", "Region", "RegionManagers", "Region", True)]
CORE_MEASURES = ["Gross Sales", "Discounts", "Net Sales", "Units Sold", "Orders", "Avg Ticket", "COGS",
                 "Gross Profit", "Gross Margin %"]
SALES_KEYS = ["ProductID", "StoreID", "MemberID"]
CLEAN_FILES = {"Sales": "sales.csv", "Products": "products.csv", "Stores": "stores.csv", "Members": "members.csv",
               "Budget": "budget.csv", "Weather": "weather.csv", "RegionManagers": "region_managers.csv"}


# ----------------------------------------------------------------------------- reading
def _safe(fn, default=None):
    try:
        return fn()
    except Exception:  # pbixray raises on features a given file doesn't have
        return default


def _df(model, attr):
    import pandas as pd
    v = _safe(lambda: getattr(model, attr))
    return v if isinstance(v, pd.DataFrame) else pd.DataFrame()


def _none(v):
    """NaN/None -> None, numpy scalars -> python."""
    try:
        if v is None or v != v:
            return None
    except Exception:
        pass
    return v.item() if hasattr(v, "item") else v


def load(path: Path):
    try:
        from pbixray import PBIXRay
    except ImportError:
        raise SystemExit("pbixray isn't installed: .venv/bin/pip install pbixray")
    if not path.exists():
        raise SystemExit(f"no such file: {path}")
    size = path.stat().st_size
    if size < 1024:
        raise SystemExit(f"{path.name} is only {size} bytes - that isn't a real .pbix (an empty or truncated "
                         "file, often a failed upload or a Git LFS pointer). Re-save it from Power BI Desktop.")
    if path.suffix.lower() == ".pbip":
        raise SystemExit("A .pbip project is already plain text: open its folder in VS Code and read the "
                         "*.SemanticModel/definition/*.tmdl files.")
    try:
        return PBIXRay(str(path))
    except Exception as e:
        msg = str(e)
        hint = ""
        if "compression" in msg.lower() or "zip" in msg.lower():
            hint = (" The file may be corrupt, a .pbit template, or saved without its data model "
                    "(e.g. a thin report connected live to a published model).")
        raise SystemExit(f"couldn't read {path.name}: {e.__class__.__name__}: {msg}.{hint}")


def collect(path: Path) -> dict:
    m = load(path)
    tables_df = _df(m, "tmschema_tables")
    cols_df = _df(m, "tmschema_columns")
    stats = _df(m, "statistics")
    rels = _df(m, "relationships")
    measures = _df(m, "dax_measures")
    pq = _df(m, "power_query")
    funcs = _df(m, "tmschema_functions")
    ann = _df(m, "tmschema_annotations")

    info = {"file": path.name, "file_bytes": path.stat().st_size,
            "model_bytes": _none(_safe(lambda: m.size)), "desktop_version": None,
            "auto_datetime_setting": None, "tables": [], "relationships": [], "measures": [],
            "calculated_columns": [], "functions": [], "power_query": {}}

    if not ann.empty and {"ObjectType", "Name", "Value"} <= set(ann.columns):
        model_ann = ann[ann["ObjectType"] == 1]
        for _, r in model_ann.iterrows():
            if r["Name"] == "PBIDesktopVersion":
                info["desktop_version"] = r["Value"]
            if r["Name"] == "__PBI_TimeIntelligenceEnabled":
                info["auto_datetime_setting"] = str(r["Value"]).strip() == "1"

    size_by_col, card_by_col = {}, {}
    if not stats.empty:
        for _, r in stats.iterrows():
            key = (r["TableName"], r["ColumnName"])
            size_by_col[key] = int(sum(_none(r.get(k)) or 0 for k in ("Dictionary", "HashIndex", "DataSize")))
            card_by_col[key] = _none(r.get("Cardinality"))

    names = list(tables_df["Name"]) if "Name" in tables_df else sorted({t for t, _ in size_by_col})
    for _, t in (tables_df.iterrows() if not tables_df.empty else []):
        name = t["Name"]
        df = _safe(lambda: m.get_table(name))
        tcols = cols_df[cols_df["TableName"] == name] if not cols_df.empty else cols_df
        columns = []
        for _, c in tcols.iterrows():
            ctype = COLTYPES.get(_none(c.get("Type")), str(_none(c.get("Type"))))
            if ctype == "row-number":
                continue
            col = {"name": c["Name"], "type": DATATYPES.get(_none(c.get("DataType")), str(_none(c.get("DataType")))),
                   "kind": ctype, "hidden": bool(_none(c.get("IsHidden")) or 0),
                   "format": _none(c.get("FormatString")),
                   "cardinality": card_by_col.get((name, c["Name"])),
                   "bytes": size_by_col.get((name, c["Name"]), 0)}
            if col["type"] == "datetime" and df is not None and c["Name"] in getattr(df, "columns", []):
                s = df[c["Name"]].dropna()
                col["has_time_part"] = bool(len(s)) and bool(
                    _safe(lambda: ((s.dt.hour != 0) | (s.dt.minute != 0) | (s.dt.second != 0)).any(), False))
            columns.append(col)
            if ctype in ("calculated", "calc-table") and _none(c.get("Expression")):
                info["calculated_columns"].append({"table": name, "name": c["Name"],
                                                   "expression": str(c["Expression"]).strip()})
        info["tables"].append({
            "name": name,
            "hidden": bool(_none(t.get("IsHidden")) or 0),
            "private": bool(_none(t.get("IsPrivate")) or 0),
            "data_category": _none(t.get("DataCategory")),
            "rows": None if df is None else int(len(df)),
            "bytes": sum(cc["bytes"] for cc in columns),
            "columns": columns,
            "_dates": _date_span(df, columns),
        })

    if not rels.empty:
        for _, r in rels.iterrows():
            info["relationships"].append({
                "from_table": r.get("FromTableName"), "from_column": r.get("FromColumnName"),
                "to_table": r.get("ToTableName"), "to_column": r.get("ToColumnName"),
                "active": bool(_none(r.get("IsActive"))), "cardinality": _none(r.get("Cardinality")),
                "cross_filter": _none(r.get("CrossFilteringBehavior"))})

    if not measures.empty:
        for _, r in measures.iterrows():
            info["measures"].append({"table": _none(r.get("TableName")), "name": r.get("Name"),
                                     "expression": str(_none(r.get("Expression")) or "").strip(),
                                     "folder": _none(r.get("DisplayFolder"))})
    if not funcs.empty and "Name" in funcs:
        for _, r in funcs.iterrows():
            info["functions"].append({"name": r.get("Name"), "expression": str(_none(r.get("Expression")) or "").strip()})
    if not pq.empty:
        for _, r in pq.iterrows():
            info["power_query"][r["TableName"]] = str(r["Expression"])
    _ = names
    return info


def _date_span(df, columns):
    """For a table with a 'Date' column: min, max, row count and whether the dates are contiguous."""
    if df is None or "Date" not in getattr(df, "columns", []):
        return None
    s = df["Date"].dropna()
    if not len(s):
        return None
    s = _safe(lambda: s.dt.normalize(), s)
    lo, hi = s.min(), s.max()
    distinct = int(s.nunique())
    span = _safe(lambda: int((hi - lo).days) + 1)
    return {"min": str(lo)[:10], "max": str(hi)[:10], "distinct": distinct,
            "contiguous": span is not None and distinct == span and distinct == len(s)}


# ----------------------------------------------------------------------------- report
def human(n):
    if n is None:
        return "?"
    for unit in ("B", "KB", "MB", "GB"):
        if abs(n) < 1024 or unit == "GB":
            return f"{n:,.0f} {unit}" if unit == "B" else f"{n:,.1f} {unit}"
        n /= 1024


def short(s, n=90):
    s = " ".join(str(s).split())
    return s if len(s) <= n else s[: n - 1] + "…"


def print_report(info, show_m=True):
    print(f"\n☕ {info['file']}  ·  file {human(info['file_bytes'])}  ·  model {human(info['model_bytes'])}"
          + (f"  ·  Desktop {info['desktop_version']}" if info["desktop_version"] else ""))
    if info["auto_datetime_setting"] is not None:
        print(f"   Auto date/time: {'ON' if info['auto_datetime_setting'] else 'off'}")

    visible = [t for t in info["tables"] if not t["private"]]
    hidden_auto = [t for t in info["tables"] if t["name"].startswith(("LocalDateTable_", "DateTableTemplate_"))]
    print(f"\nTABLES ({len(visible)})")
    print(f"  {'table':<34}{'rows':>12}{'size':>12}  cols  notes")
    for t in sorted(visible, key=lambda t: -t["bytes"]):
        notes = []
        if t["data_category"] == "Time":
            notes.append("marked date table")
        if t["hidden"]:
            notes.append("hidden")
        if t["name"].startswith(("LocalDateTable_", "DateTableTemplate_")):
            notes.append("auto date/time")
        rows = f"{t['rows']:,}" if t["rows"] is not None else "?"
        print(f"  {short(t['name'], 33):<34}{rows:>12}{human(t['bytes']):>12}  {len(t['columns']):>4}  {', '.join(notes)}")
    if hidden_auto:
        print(f"  … includes {len(hidden_auto)} auto date/time table(s): one per date column. Turn the option off.")

    allcols = [(t["name"], c) for t in visible for c in t["columns"]]
    total = sum(c["bytes"] for _, c in allcols) or 1
    print("\nLARGEST COLUMNS (VertiPaq dictionary + hash index + data)")
    print(f"  {'column':<44}{'type':<10}{'distinct':>12}{'size':>12}{'share':>8}")
    for tname, c in sorted(allcols, key=lambda x: -x[1]["bytes"])[:12]:
        flag = "  ← has a time part" if c.get("has_time_part") else ""
        card = f"{c['cardinality']:,}" if c["cardinality"] is not None else "?"
        print(f"  {short(tname + '[' + c['name'] + ']', 43):<44}{c['type']:<10}{card:>12}{human(c['bytes']):>12}"
              f"{c['bytes'] / total:>8.1%}{flag}")

    print(f"\nRELATIONSHIPS ({len(info['relationships'])})")
    for r in info["relationships"]:
        arrow = "⇄" if str(r["cross_filter"]).lower().startswith("both") else "→"
        print(f"  {'  ' if r['active'] else '··'} {r['to_table']}[{r['to_column']}] {arrow} "
              f"{r['from_table']}[{r['from_column']}]   {r['cardinality'] or ''} {'' if r['active'] else '(inactive)'}")
    if info["relationships"]:
        print("     (shown in the direction filters flow: one side → many side; ⇄ = both directions)")

    print(f"\nMEASURES ({len(info['measures'])})")
    for ms in info["measures"]:
        print(f"  {ms['table']}[{ms['name']}] = {short(ms['expression'], 80)}")
    if info["functions"]:
        print(f"\nUSER-DEFINED FUNCTIONS ({len(info['functions'])})")
        for f in info["functions"]:
            print(f"  {f['name']} = {short(f['expression'], 80)}")
    if info["calculated_columns"]:
        print(f"\nCALCULATED COLUMNS ({len(info['calculated_columns'])})")
        for c in info["calculated_columns"]:
            print(f"  {c['table']}[{c['name']}] = {short(c['expression'], 80)}")
    if show_m and info["power_query"]:
        print(f"\nPOWER QUERY ({len(info['power_query'])} table queries)")
        for t, mcode in info["power_query"].items():
            print(f"  ── {t}")
            for line in mcode.strip().splitlines()[:14]:
                print(f"     {line.rstrip()[:110]}")
            if len(mcode.strip().splitlines()) > 14:
                print("     …")


# ----------------------------------------------------------------------------- rubric
DATA_DIR = None   # --data: the course's clean\ folder, to compare row counts (defaults to this repo's data/clean)


def expected_rows():
    out = {}
    folder = DATA_DIR or ROOT / "data" / "clean"
    for t, f in CLEAN_FILES.items():
        p = folder / f
        if p.exists():
            with p.open(encoding="utf-8") as fh:
                out[t] = sum(1 for _ in fh) - 1
    return out


def rubric(info, day=5):
    results = []   # (status, area, message)

    def add(status, area, msg):
        results.append((status, area, msg))

    tables = {t["name"]: t for t in info["tables"]}
    exp_rows = expected_rows()

    # tables & rows
    for t in EXPECTED_TABLES:
        if t not in tables:
            add("FAIL", "tables", f"table '{t}' is missing")
            continue
        rows, exp = tables[t]["rows"], exp_rows.get(t)
        if exp is None or rows is None:
            add("PASS", "tables", f"{t} present")
        elif rows == exp:
            add("PASS", "tables", f"{t} present, {rows:,} rows (matches the clean files)")
        else:
            add("WARN", "tables", f"{t} has {rows:,} rows; the clean files give {exp:,}")
    if day >= 5:
        if "RegionManagers" in tables:
            add("PASS", "tables", "RegionManagers present (Day 5 RLS)")
        else:
            add("WARN", "tables", "RegionManagers missing (needed for dynamic RLS in Lab 5.1)")

    # auto date/time
    auto = [n for n in tables if n.startswith(("LocalDateTable_", "DateTableTemplate_"))]
    if auto:
        add("WARN", "dates", f"{len(auto)} auto date/time tables found: turn off Auto date/time (File → Options → Current file → Data load)")
    elif info["auto_datetime_setting"]:
        add("WARN", "dates", "Auto date/time is switched on for this file (no hidden tables yet)")
    else:
        add("PASS", "dates", "no auto date/time tables")

    # Date table
    d = tables.get("Date")
    if d:
        add("PASS" if d["data_category"] == "Time" else "WARN", "dates",
            "Date is marked as a date table" if d["data_category"] == "Time"
            else "Date isn't marked as a date table (Table tools → Mark as date table)")
        span = d.get("_dates")
        if span:
            ok = span["contiguous"] and span["min"] <= "2024-01-01" and span["max"] >= "2026-07-03"
            add("PASS" if ok else "FAIL", "dates",
                f"Date[Date] runs {span['min']} → {span['max']}, {span['distinct']:,} days, "
                + ("contiguous, covers every order and ship date" if ok else
                   "gaps or too short: it must be contiguous and cover 2024-01-01 → 2026-07-03 at least"))

    # Sales hygiene
    s = tables.get("Sales")
    if s:
        timed = [c["name"] for c in s["columns"] if c.get("has_time_part")]
        if timed:
            add("WARN", "vertipaq", f"Sales has date+time column(s) {timed}: split into a date and a time (Lab 1.1 / 2.3)")
        else:
            add("PASS", "vertipaq", "no combined date-time columns in Sales")
        visible_keys = [c["name"] for c in s["columns"] if c["name"] in SALES_KEYS and not c["hidden"]]
        if visible_keys:
            add("WARN", "hygiene", f"Sales key columns still visible: {', '.join(visible_keys)} (hide them; report authors use the dimension columns)")
        elif any(c["name"] in SALES_KEYS for c in s["columns"]):
            add("PASS", "hygiene", "Sales foreign keys are hidden")

    # relationships
    rels = info["relationships"]

    def find(ft, fc, tt, tc):
        for r in rels:
            a = (r["from_table"], r["from_column"], r["to_table"], r["to_column"])
            if a == (ft, fc, tt, tc) or a == (tt, tc, ft, fc):
                return r
        return None

    want = EXPECTED_RELS + (DAY5_RELS if day >= 5 else [])
    for ft, fc, tt, tc, active in want:
        r = find(ft, fc, tt, tc)
        label = f"{ft}[{fc}] ↔ {tt}[{tc}]"
        if not r:
            status = "WARN" if (ft, tt) == ("Stores", "RegionManagers") else "FAIL"
            add(status, "relationships", f"missing relationship {label}")
        elif r["active"] != active:
            add("FAIL", "relationships", f"{label} should be {'active' if active else 'inactive'}")
        else:
            add("PASS", "relationships", f"{label} ({r['cardinality']}, {'active' if active else 'inactive'})")
    both = [r for r in rels if str(r["cross_filter"]).lower().startswith("both")]
    for r in both:
        add("WARN", "relationships", f"bidirectional filter on {r['from_table']}[{r['from_column']}] ↔ "
            f"{r['to_table']}[{r['to_column']}]: the course model has none. Is it deliberate?")

    # measures
    if day >= 3:
        have = {m["name"] for m in info["measures"]}
        for name in CORE_MEASURES:
            add("PASS" if name in have else "FAIL", "measures",
                f"[{name}] {'exists' if name in have else 'is missing (Lab 3.1)'}")
        homes = {m["table"] for m in info["measures"] if m["name"] in CORE_MEASURES}
        if homes and homes != {"_Measures"}:
            add("WARN", "measures", f"core measures live in {sorted(homes)}; the course keeps them in _Measures")

    score = sum({"PASS": 1, "WARN": 0.5, "FAIL": 0}[r[0]] for r in results)
    return results, score, len(results)


def print_rubric(results, score, total, day):
    print(f"\nRUBRIC · Bean Counter model, through Day {day}")
    icon = {"PASS": "✔ PASS", "WARN": "▲ WARN", "FAIL": "✖ FAIL"}
    area = None
    for status, a, msg in results:
        if a != area:
            print(f"  {a}")
            area = a
        print(f"    {icon[status]}  {msg}")
    fails = sum(r[0] == "FAIL" for r in results)
    warns = sum(r[0] == "WARN" for r in results)
    print(f"\n  score {score:g}/{total}  ({score / total:.0%})  ·  {fails} fail · {warns} warn")


# ----------------------------------------------------------------------------- main
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Inspect a Power BI .pbix model without Power BI.")
    ap.add_argument("pbix", type=Path)
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--rubric", action="store_true", help="check against the Bean Counter course model")
    ap.add_argument("--day", type=int, default=5, choices=range(2, 6), help="rubric scope (default 5 = everything)")
    ap.add_argument("--no-m", action="store_true", help="don't print the Power Query code")
    ap.add_argument("--data", type=Path, help="the course's clean folder, e.g. ~/BeanCounter/clean (row-count checks)")
    a = ap.parse_args(argv)
    global DATA_DIR
    DATA_DIR = a.data

    info = collect(a.pbix)
    rub = rubric(info, a.day) if a.rubric else None
    if a.json:
        out = dict(info)
        out["tables"] = [{k: v for k, v in t.items() if k != "_dates"} | {"dates": t["_dates"]} for t in info["tables"]]
        if rub:
            results, score, total = rub
            out["rubric"] = {"day": a.day, "score": score, "total": total,
                             "results": [{"status": s, "area": ar, "message": m} for s, ar, m in results]}
        print(json.dumps(out, indent=1, default=str))
    else:
        if not a.rubric:
            print_report(info, show_m=not a.no_m)
        else:
            print(f"\n☕ {info['file']}")
            print_rubric(*rub, a.day)
    if rub and any(r[0] == "FAIL" for r in rub[0]):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
