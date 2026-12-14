"""
Bean Counters - course validator ("the test kitchen").

Runs on a Mac (or anywhere) with no Power BI install:

  1. DAX twin      DuckDB recomputes every number quoted in the labs (tools/checks/*.py)
  2. Data tests    the raw->clean Power Query logic is replayed and compared
  3. DAX lint      every ```dax block: balanced brackets, known functions, real tables/columns
  4. M lint        every ```m block parsed by Microsoft's @microsoft/powerquery-parser
  5. SQL lint      every ```sql block and sql/*.sql parsed as T-SQL by sqlglot

Writes build/answers.json (used by build_site.py) and build/report.json.
Exit code 1 if anything fails.

  .venv/bin/python tools/validate.py
"""
from __future__ import annotations

import datetime as dt
import importlib
import json
import pkgutil
import re
import subprocess
import sys
import time
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from checks import common  # noqa: E402

CONTENT = ROOT / "content"
BUILD = ROOT / "build"

DAX_FUNCS = set("""
ABS ADDCOLUMNS ADDMISSINGITEMS ALL ALLCROSSFILTERED ALLEXCEPT ALLNOBLANKROW ALLSELECTED AND AVERAGE AVERAGEA AVERAGEX
BLANK CALCULATE CALCULATETABLE CALENDAR CALENDARAUTO CEILING COALESCE COLLAPSE COLLAPSEALL COMBINEVALUES CONCATENATE
CONCATENATEX CONTAINS CONTAINSROW CONTAINSSTRING CONVERT COUNT COUNTA COUNTAX COUNTBLANK COUNTROWS COUNTX CROSSFILTER
CROSSJOIN CURRENCY CUSTOMDATA DATATABLE DATE DATEADD DATEDIFF DATESBETWEEN DATESINPERIOD DATESMTD DATESQTD DATESWTD
DATESYTD DATEVALUE DAY DETAILROWS DISTINCT DISTINCTCOUNT DISTINCTCOUNTNOBLANK DIVIDE EARLIER EDATE ENDOFMONTH
ENDOFQUARTER ENDOFYEAR EOMONTH EVALUATEANDLOG EXCEPT EXP EXPAND EXPANDALL FALSE FILTER FILTERS FIND FIRST FIRSTDATE
FIRSTNONBLANK FIXED FLOOR FORMAT GENERATE GENERATEALL GENERATESERIES GROUPBY HASONEFILTER HASONEVALUE HOUR IF IF.EAGER
IFERROR INDEX INT INTERSECT ISATLEVEL ISBLANK ISCROSSFILTERED ISEMPTY ISERROR ISEVEN ISFILTERED ISINSCOPE ISLOGICAL
ISNUMBER ISODD ISONORAFTER ISSELECTEDMEASURE ISTEXT KEEPFILTERS LAST LASTDATE LASTNONBLANK LEFT LEN LN LOG LOG10
LOOKUP LOOKUPVALUE LOOKUPWITHTOTALS LOWER MATCHBY MAX MAXA MAXX MEDIAN MEDIANX MID MIN MINA MINUTE MINX MOD MONTH
MOVINGAVERAGE MROUND NAMEOF NATURALINNERJOIN NATURALLEFTOUTERJOIN NETWORKDAYS NEXT NEXTDAY NEXTMONTH NEXTQUARTER
NEXTYEAR NONVISUAL NOT NOW OFFSET OR ORDERBY PARALLELPERIOD PARTITIONBY PATH PATHCONTAINS PATHITEM PATHLENGTH
PERCENTILE.INC PERCENTILE.EXC PERCENTILEX.INC PI POWER PREVIOUS PREVIOUSDAY PREVIOUSMONTH PREVIOUSQUARTER PREVIOUSYEAR
PRODUCT PRODUCTX QUARTER RAND RANDBETWEEN RANGE RANK RANK.EQ RANKX RELATED RELATEDTABLE REMOVEFILTERS REPLACE REPT
RIGHT ROLLUP ROLLUPADDISSUBTOTAL ROUND ROUNDDOWN ROUNDUP ROW ROWNUMBER RUNNINGSUM SAMEPERIODLASTYEAR SAMPLE SEARCH
SECOND SELECTCOLUMNS SELECTEDMEASURE SELECTEDMEASURENAME SELECTEDVALUE SIGN SQRT STARTOFMONTH STARTOFQUARTER
STARTOFYEAR STDEV.P STDEV.S SUBSTITUTE SUBSTITUTEWITHINDEX SUM SUMMARIZE SUMMARIZECOLUMNS SUMX SWITCH TIME TIMEVALUE
TOCSV TODAY TOJSON TOPN TOTALMTD TOTALQTD TOTALWTD TOTALYTD TREATAS TRIM TRUE TRUNC UNICHAR UNICODE UNION UPPER
USERCULTURE USERELATIONSHIP USERNAME USEROBJECTID USERPRINCIPALNAME UTCNOW UTCTODAY VALUE VALUES VAR.P VAR.S WEEKDAY
WEEKNUM WINDOW XIRR XNPV YEAR YEARFRAC INFO.VIEW.MEASURES INFO.VIEW.TABLES INFO.VIEW.COLUMNS INFO.VIEW.RELATIONSHIPS
INFO.MEASURES INFO.TABLES INFO.COLUMNS INFO.RELATIONSHIPS INFO.CALCULATIONITEMS INFO.STORAGETABLECOLUMNS
INFO.STORAGETABLECOLUMNSEGMENTS ISSUBTOTAL CLOSINGBALANCEMONTH OPENINGBALANCEMONTH CURRENTGROUP
""".split())
DAX_KEYWORDS = {"VAR", "RETURN", "DEFINE", "MEASURE", "EVALUATE", "ORDER", "BY", "ASC", "DESC", "IN", "FUNCTION",
                "COLUMN", "TABLE", "START", "AT", "NOT", "AND", "OR"}


# ---------------------------------------------------------------- content scanning
FENCE = re.compile(r"^(?P<indent>[ \t]*)```(?P<lang>[\w\-]+)?[^\n]*\n(?P<code>.*?)^(?P=indent)```", re.S | re.M)


ONLY = None   # set by --only dayN: restrict to one day's check module and pages


REF_PAGES = {"ref-dax.md", "ref-m.md", "data.md", "troubleshooting.md", "glossary.md", "instructor.md", "mac.md",
             "start.md"}


def content_files(all_: bool = False):
    """Content pages to check. --only dayN / --only ref narrows it (so parallel authors don't trip each other)."""
    files = sorted(CONTENT.glob("*.md"))
    if ONLY and not all_:
        if ONLY == "ref":
            keep = REF_PAGES
        else:
            n = ONLY[-1]
            keep = {f"day{n}.md"} | {f.name for f in files if f.name.startswith(f"lab-{n}-")}
            if n == "5":
                keep.add("capstone.md")
        files = [f for f in files if f.name in keep]
    return files


def code_blocks(lang: str, all_: bool = False):
    out = []
    for md in content_files(all_):
        text = md.read_text(encoding="utf-8")
        for m in FENCE.finditer(text):
            if (m.group("lang") or "").lower() == lang:
                line = text[: m.start()].count("\n") + 1
                code = "\n".join(l[len(m.group("indent")):] if l.startswith(m.group("indent")) else l
                                 for l in m.group("code").splitlines())
                out.append((f"{md.name}:{line}", code))
    return out


def strip_dax(code: str) -> str:
    code = re.sub(r"/\*.*?\*/", " ", code, flags=re.S)
    code = re.sub(r"(//|--)[^\n]*", " ", code)
    code = re.sub(r'"(?:[^"]|"")*"', '""', code)
    return code


# ---------------------------------------------------------------- DAX lint
def collect_definitions(blocks):
    measures, functions, names = set(), set(), set()
    for _, code in blocks:
        c = strip_dax(code)
        for m in re.finditer(r"MEASURE\s+(?:'[^']+'|\w+)\s*\[([^\]]+)\]\s*=", c, re.I):
            measures.add(m.group(1).strip())
        for m in re.finditer(r"FUNCTION\s+([\w\.]+)\s*=", c, re.I):
            functions.add(m.group(1).upper())
        for m in re.finditer(r"^\s*([A-Za-z%#_][^=\n\[\]\(\)\"']*?)\s*=(?!=)", c, re.M):
            nm = m.group(1).strip()
            if nm.split()[0].upper() in ("VAR", "RETURN", "DEFINE", "MEASURE", "FUNCTION", "EVALUATE", "COLUMN"):
                continue
            measures.add(nm)
        for m in re.finditer(r"\bVAR\s+([\w]+)", c, re.I):
            names.add(m.group(1))
        for m in re.finditer(r'"([^"]+)"', code):   # names introduced by ADDCOLUMNS/SUMMARIZECOLUMNS
            names.add(m.group(1))
    return measures, functions, names


def lint_dax(blocks, model, extra_funcs, def_blocks=None):
    measures, functions, names = collect_definitions(def_blocks if def_blocks is not None else blocks)
    functions |= {f.upper() for f in extra_funcs}
    all_cols = {c for cols in model.values() for c in cols}
    results = []
    for where, code in blocks:
        errs, warns = [], []
        c = strip_dax(code)
        cq = re.sub(r"'[^']*'", "'T'", c)
        for o, cl in ("()", "{}", "[]"):
            if cq.count(o) != cq.count(cl):
                errs.append(f"unbalanced {o}{cl}: {cq.count(o)} vs {cq.count(cl)}")
        for m in re.finditer(r"(?:'([^']+)'|\b([A-Za-z_][\w]*))\s*\[([^\]]+)\]", c):
            table = m.group(1) or m.group(2)
            col = m.group(3).strip()
            if table.upper() in DAX_FUNCS or table.upper() in DAX_KEYWORDS:
                continue
            if table not in model:
                errs.append(f"unknown table '{table}' in '{table}'[{col}]")
            elif col not in model[table] and col not in measures:
                errs.append(f"unknown column/measure '{table}'[{col}]")
        for m in re.finditer(r"(?<![\w\.'\]])([A-Za-z_][\w\.]*)\s*\(", c):
            fn = m.group(1).upper()
            if fn in DAX_KEYWORDS or fn in DAX_FUNCS or fn in functions:
                continue
            errs.append(f"unknown function {m.group(1)}()")
        for m in re.finditer(r"(?<!['\w\]])\[([^\]]+)\]", c):
            nm = m.group(1).strip()
            if nm not in measures and nm not in all_cols and nm not in names:
                warns.append(f"unresolved [{nm}]")
        results.append({"where": where, "ok": not errs, "errors": errs, "warnings": warns})
    return results, sorted(measures), sorted(functions)


# ---------------------------------------------------------------- M lint
def lint_m(blocks):
    if not blocks:
        return []
    node = ROOT / "tools" / "mlint" / "mlint.js"
    if not (ROOT / "tools" / "mlint" / "node_modules").exists():
        return [{"where": "mlint", "ok": False, "errors": ["run: (cd tools/mlint && npm install)"]}]
    payload = []
    for where, code in blocks:
        # formula-bar snippets are shown as "= Table.SelectRows(...)": the "=" is the editor's, not M's
        code = re.sub(r"^\s*=\s*", "", code, count=1)
        payload.append({"id": where + "|raw", "code": code})
        payload.append({"id": where + "|let", "code": "let\n" + code.rstrip().rstrip(",") + "\nin\n  null"})
    out = subprocess.run(["node", str(node)], input=json.dumps(payload), capture_output=True, text=True, check=True)
    res = {r["id"]: r for r in json.loads(out.stdout)}
    results = []
    for where, _ in blocks:
        raw, wrapped = res[where + "|raw"], res[where + "|let"]
        ok = raw["ok"] or wrapped["ok"]
        results.append({"where": where, "ok": ok, "errors": [] if ok else [raw["error"]]})
    return results


# ---------------------------------------------------------------- SQL lint
def lint_sql(blocks):
    import sqlglot
    from sqlglot import exp
    results = []
    files = [(f"sql/{p.name}", p.read_text()) for p in sorted((ROOT / "sql").glob("*.sql"))]
    bulk = re.compile(r"^\s*BULK\s+INSERT\s+[\w\.\[\]]+\s+FROM\s+'[^']+'\s+WITH\s*\(([^()]*)\)\s*;?\s*$", re.I | re.M)
    for where, code in blocks + files:
        errs = []
        code = re.sub(r"/\*.*?\*/", "", code, flags=re.S)
        for batch in re.split(r"^\s*GO\s*$", code, flags=re.M | re.I):
            # BULK INSERT is T-SQL-only syntax sqlglot doesn't model: check its shape, then remove it
            for m in bulk.finditer(batch):
                opts = {o.split("=")[0].strip().upper() for o in m.group(1).split(",")}
                if not opts <= {"FORMAT", "FIRSTROW", "FIELDQUOTE", "CODEPAGE", "KEEPNULLS", "TABLOCK",
                                "FIELDTERMINATOR", "ROWTERMINATOR", "MAXERRORS", "BATCHSIZE"}:
                    errs.append(f"unknown BULK INSERT option in: {m.group(0)[:80]}")
            batch = bulk.sub("", batch)
            if re.search(r"\bBULK\s+INSERT\b", batch, re.I):
                errs.append("malformed BULK INSERT statement")
            if not batch.strip():
                continue
            try:
                for stmt in sqlglot.parse(batch, read="tsql"):
                    if stmt is None:
                        continue
                    if isinstance(stmt, exp.Command) and not re.match(r"\s*(EXEC|USE|PRINT|SET|DBCC)",
                                                                      stmt.sql(dialect="tsql"), re.I):
                        errs.append(f"could not parse: {stmt.sql(dialect='tsql')[:80]}")
            except Exception as e:  # noqa: BLE001
                errs.append(str(e).splitlines()[0][:200])
        results.append({"where": where, "ok": not errs, "errors": errs})
    return results


# ---------------------------------------------------------------- main
def to_jsonable(v):
    if isinstance(v, Decimal):
        return float(v)
    if isinstance(v, (dt.date, dt.datetime)):
        return v.isoformat()
    if hasattr(v, "item"):
        return v.item()
    return v


def main() -> int:
    t0 = time.time()
    BUILD.mkdir(exist_ok=True)
    con = common.connect()
    answers, tests = {}, []
    model = {k: list(v) for k, v in common.MODEL.items()}
    extra_funcs = []
    global ONLY
    if "--only" in sys.argv:
        ONLY = sys.argv[sys.argv.index("--only") + 1]
    modules = sorted(m.name for m in pkgutil.iter_modules([str(ROOT / "tools" / "checks")]) if m.name != "common")
    group = {"ref": ("ref", "mac")}.get(ONLY, (ONLY,))
    selected = [m for m in modules if m in ("core", "day1") + group] if ONLY else modules
    for name in modules:
        try:
            mod = importlib.import_module(f"checks.{name}")
        except Exception as e:  # another author's module mid-edit: only fatal if it's one we're checking
            if name in selected:
                raise
            print(f"  (skipping {name}: {e.__class__.__name__})")
            continue
        for t, cols in getattr(mod, "EXTRA_COLUMNS", {}).items():
            model.setdefault(t, []).extend(cols)
        for t, cols in getattr(mod, "EXTRA_TABLES", {}).items():
            model.setdefault(t, []).extend(cols)
        extra_funcs += getattr(mod, "EXTRA_FUNCTIONS", [])
        if name not in selected:
            continue
        if hasattr(mod, "answers"):
            for k, (v, f) in mod.answers(con).items():
                if k in answers:
                    raise SystemExit(f"duplicate answer key {k} in {name}")
                answers[k] = {"value": to_jsonable(v), "text": common.fmt_value(v, f), "fmt": f, "module": name}
        if hasattr(mod, "tests"):
            for tn, ok, detail in mod.tests(con):
                tests.append({"module": name, "name": tn, "ok": bool(ok), "detail": detail})

    dax_blocks = code_blocks("dax")
    dax, measures, functions = lint_dax(dax_blocks, model, extra_funcs, code_blocks("dax", all_=True))
    mres = lint_m(code_blocks("m"))
    sres = lint_sql(code_blocks("sql"))

    # every {{ans:key}} used in content must exist
    used = set()
    for md in content_files():
        used |= set(re.findall(r"\{\{\s*ans:([\w\-]+)\s*\}\}", md.read_text(encoding="utf-8")))
    missing = sorted(used - set(answers))

    summary = {
        "generated": dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "seconds": round(time.time() - t0, 1),
        "answers": len(answers),
        "answers_used": len(used & set(answers)),
        "tests_passed": sum(t["ok"] for t in tests), "tests": len(tests),
        "dax_ok": sum(r["ok"] for r in dax), "dax": len(dax),
        "dax_warnings": sum(len(r["warnings"]) for r in dax),
        "m_ok": sum(r["ok"] for r in mres), "m": len(mres),
        "sql_ok": sum(r["ok"] for r in sres), "sql": len(sres),
        "missing_answers": missing,
        "measures_defined": len(measures),
        "rows": {t: common.one(con, f"select count(*) from {t}") for t in
                 ("sales", "products", "stores", "members", "budget", "weather", "dates")},
    }
    out_dir = BUILD if not ONLY else BUILD / f"only-{ONLY}"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "answers.json").write_text(json.dumps(answers, indent=1))
    (out_dir / "report.json").write_text(json.dumps(
        {"summary": summary, "tests": tests, "dax": dax, "m": mres, "sql": sres, "measures": measures,
         "functions": functions}, indent=1))

    print(f"\n☕ Bean Counters test kitchen  ({summary['seconds']}s)")
    print(f"  answers computed : {summary['answers']} ({summary['answers_used']} used in content)")
    print(f"  data tests       : {summary['tests_passed']}/{summary['tests']} passed")
    print(f"  DAX blocks       : {summary['dax_ok']}/{summary['dax']} clean, {summary['dax_warnings']} warnings")
    print(f"  M blocks         : {summary['m_ok']}/{summary['m']} parse")
    print(f"  SQL blocks/files : {summary['sql_ok']}/{summary['sql']} parse")
    bad = False
    for t in tests:
        if not t["ok"]:
            bad = True
            print(f"  ✗ TEST  {t['module']}: {t['name']}  {t['detail']}")
    for r in dax + mres + sres:
        if not r["ok"]:
            bad = True
            print(f"  ✗ LINT  {r['where']}: {'; '.join(r['errors'])}")
    if "-v" in sys.argv:
        for r in dax:
            for w in r["warnings"]:
                print(f"  ~ warn  {r['where']}: {w}")
    if missing:
        bad = True
        print(f"  ✗ content uses unknown answer keys: {', '.join(missing)}")
    print("  RESULT: " + ("FAIL" if bad else "ALL GREEN"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
