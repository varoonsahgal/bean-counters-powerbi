"""
Mac test kitchen checks: keep tools/inspect_pbix.py's idea of "the course model" in step with the
DAX twin, and compute the few numbers mac.md quotes (data size on disk).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from .common import CLEAN, MODEL, RAW, ROOT, one

sys.path.insert(0, str(ROOT / "tools"))
import inspect_pbix as ip  # noqa: E402

TWIN = {"Sales": "sales", "Products": "products", "Stores": "stores", "Members": "members", "Budget": "budget",
        "Weather": "weather", "RegionManagers": "region_managers", "Date": "dates"}


def _mb(folder: Path) -> float:
    return sum(f.stat().st_size for f in folder.rglob("*") if f.is_file()) / 1e6


def answers(con):
    return {
        "mac_raw_mb": (_mb(RAW), "dec1"),
        "mac_clean_mb": (_mb(CLEAN), "dec1"),
        "mac_data_mb": (_mb(RAW) + _mb(CLEAN), "int"),
        "mac_date_days": (one(con, "select count(*) from dates"), "int"),
        "mac_rubric_checks": (len(ip.EXPECTED_TABLES) + 1 + 3 + 2 + len(ip.EXPECTED_RELS) + len(ip.DAY5_RELS)
                              + len(ip.CORE_MEASURES), "int"),
    }


def tests(con):
    out = []
    # every table/column the inspector expects exists in the model students build
    for t in ip.EXPECTED_TABLES:
        out.append((f"inspector: table {t} in MODEL", t in MODEL, ""))
    for ft, fc, tt, tc, _ in ip.EXPECTED_RELS + ip.DAY5_RELS:
        ok = fc in MODEL.get(ft, []) and tc in MODEL.get(tt, [])
        out.append((f"inspector: relationship columns {ft}[{fc}] -> {tt}[{tc}] exist", ok, ""))

    # one side of each many-to-one relationship is unique, and every many-side key finds a match
    for ft, fc, tt, tc, _ in ip.EXPECTED_RELS + ip.DAY5_RELS:
        if (ft, tt) == ("Budget", "Products"):      # Category: many-to-many by design
            continue
        many, one_t = TWIN[ft], TWIN[tt]
        dupes = one(con, f'select count(*) - count(distinct "{tc}") from {one_t}')
        orphans = one(con, f'select count(*) from {many} m where m."{fc}" is not null and not exists '
                           f'(select 1 from {one_t} o where o."{tc}" = m."{fc}")')
        out.append((f"twin: {tt}[{tc}] unique and covers {ft}[{fc}]", dupes == 0 and orphans == 0,
                    f"{dupes} duplicate keys, {orphans} orphans"))

    # the inspector's row expectations equal the twin's tables
    exp = ip.expected_rows()
    for t, n in exp.items():
        got = one(con, f"select count(*) from {TWIN[t]}")
        out.append((f"inspector: expected rows for {t}", got == n, f"{got} vs {n}"))

    # the core measures the rubric looks for are the canonical ones documented in core.py
    core_doc = (ROOT / "tools" / "checks" / "core.py").read_text()
    canon = re.findall(r"^\s{2}([A-Za-z][A-Za-z %]+?)\s*=", core_doc.split('"""')[1], re.M)
    out.append(("inspector: core measure list matches core.py", sorted(canon) == sorted(ip.CORE_MEASURES),
                f"{sorted(set(canon) ^ set(ip.CORE_MEASURES))}"))

    # Date table must cover every order and ship date (the rubric's 2026-07-03 bound)
    max_ship = one(con, "select max(coalesce(ShipDate, OrderDate)) from sales")
    out.append(("inspector: date bound covers last ship date", str(max_ship) <= "2026-07-03", str(max_ship)))
    return out
