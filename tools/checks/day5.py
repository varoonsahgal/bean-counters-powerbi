"""
Day 5 - The Café (publish, secure & scale) and the capstone.

Lab 5.1  row-level security: what each regional manager sees once RegionManagers filters Stores.
Lab 5.3  incremental refresh on the sales folder: how much a refresh window actually reads.
Capstone "FY26 Year in Review": the answers to the board's questions.

The SQL here is the twin of the DAX in the pages: a role filter on Stores is simply a WHERE on Region,
because RLS is just a filter that the engine applies before any measure is evaluated.
"""
from __future__ import annotations

import re

from .common import RAW, one

REGIONS = ["Northwest", "Mountain", "South", "Midwest", "Online"]
FY26 = "FY = 'FY2026'"
FY25 = "FY = 'FY2025'"


def _f(x):
    return float(x or 0)


def _net(con, where: str) -> float:
    return _f(one(con, f"select sum(net) from s where {where}"))


def _budget(con, where: str) -> float:
    return _f(one(con, f"""
        select sum(b.BudgetAmount) from budget b
        join stores st using (StoreID)
        join dates d on d.Date = b.MonthStart
        where {where}"""))


def _month_label(d) -> str:
    return d.strftime("%b %Y")


def _sales_files():
    return sorted(f for f in (RAW / "sales").iterdir()
                  if f.suffix == ".csv" and re.fullmatch(r"sales_\d{4}_\d{2}\.csv", f.name))


def answers(con):
    a = {}

    # ------------------------------------------------------------------ Lab 5.1 · RLS
    a["d5_managers"] = (one(con, "select count(*) from region_managers"), "int")
    for r in REGIONS:
        k = r.lower()
        a[f"d5_net_{k}"] = (_net(con, f"Region = '{r}' and {FY26}"), "money")
        a[f"d5_stores_{k}"] = (one(con, f"select count(*) from stores where Region = '{r}'"), "int")
        a[f"d5_bud_{k}"] = (_budget(con, f"st.Region = '{r}' and d.\"Fiscal Year\" = 'FY2026'"), "money")
        a[f"d5_share_{k}"] = (_net(con, f"Region = '{r}' and {FY26}") / _net(con, FY26), "pct1")
    a["d5_stores_all"] = (one(con, "select count(*) from stores"), "int")
    a["d5_bud_fy26"] = (_budget(con, "d.\"Fiscal Year\" = 'FY2026'"), "money")
    a["d5_members_all"] = (one(con, "select count(*) from members"), "int")
    a["d5_products_all"] = (one(con, "select count(*) from products"), "int")
    a["d5_weather_all"] = (one(con, "select count(*) from weather"), "int")
    # members a Northwest manager could see if the filter reached Members via Sales (bi-directional security filter)
    a["d5_nw_members_bought"] = (one(con, """
        select count(distinct MemberID) from s where Region = 'Northwest' and MemberID <> 'GUEST'"""), "int")
    a["d5_nw_members_home"] = (one(con, """
        select count(*) from members m join stores st on st.StoreID = m.HomeStoreID where st.Region = 'Northwest'"""),
        "int")
    # stretch: Sam Whitfield (Online) also covers the South
    a["d5_two_regions_net"] = (_net(con, f"Region in ('Online', 'South') and {FY26}"), "money")
    a["d5_two_regions_stores"] = (one(con, "select count(*) from stores where Region in ('Online','South')"), "int")

    # ------------------------------------------------------------------ Lab 5.3 · incremental refresh
    files = _sales_files()
    a["d5_ir_files_all"] = (len(files), "int")
    a["d5_ir_rows_all"] = (one(con, "select count(*) from sales"), "int")
    a["d5_ir_dev_files"] = (sum(1 for f in files if f.name >= "sales_2026_05.csv"), "int")
    a["d5_ir_dev_rows"] = (one(con, "select count(*) from sales where OrderDate >= DATE '2026-05-01'"), "int")
    jun = one(con, "select count(*) from sales where OrderDate >= DATE '2026-06-01'")
    a["d5_ir_refresh_rows"] = (jun, "int")
    a["d5_ir_refresh_pct"] = (jun / a["d5_ir_rows_all"][0], "pct1")
    a["d5_ir_year_files_2024"] = (sum(1 for f in files if f.name.startswith("sales_2024_")), "int")
    a["d5_ir_rows_2024"] = (one(con, "select count(*) from sales where year(OrderDate) = 2024"), "int")
    a["d5_ir_rows_skipped"] = (a["d5_ir_rows_all"][0] - jun, "int")

    # ------------------------------------------------------------------ Capstone
    net26, net25 = _net(con, FY26), _net(con, FY25)
    a["cap_net_fy26"] = (net26, "money")
    a["cap_net_fy25"] = (net25, "money")
    a["cap_yoy_fy26"] = ((net26 - net25) / net25, "spct1")
    yoy = {}
    for r in REGIONS:
        n26, n25 = _net(con, f"Region = '{r}' and {FY26}"), _net(con, f"Region = '{r}' and {FY25}")
        yoy[r] = (n26 - n25) / n25
        a[f"cap_yoy_{r.lower()}"] = (yoy[r], "spct1")
        a[f"cap_net25_{r.lower()}"] = (n25, "money")
    best = max(yoy, key=yoy.get)
    worst = min(yoy, key=yoy.get)
    a["cap_region_best"] = (best, "text")
    a["cap_region_best_yoy"] = (yoy[best], "spct1")
    a["cap_region_worst"] = (worst, "text")
    a["cap_region_worst_yoy"] = (yoy[worst], "spct1")

    # like-for-like: stores trading for the whole of FY25 and FY26
    lfl = "OpenDate < DATE '2024-07-01' and (CloseDate is null or CloseDate >= DATE '2026-06-30')"
    a["cap_lfl_stores"] = (one(con, f"select count(*) from stores where {lfl}"), "int")
    l26, l25 = _net(con, f"{lfl} and {FY26}"), _net(con, f"{lfl} and {FY25}")
    a["cap_lfl_yoy"] = ((l26 - l25) / l25, "spct1")
    m26, m25 = _net(con, f"StoreID = 'S11' and {FY26}"), _net(con, f"StoreID = 'S11' and {FY25}")
    a["cap_midwest_lfl_yoy"] = ((m26 - m25) / m25, "spct1")
    a["cap_s13_fy26"] = (_net(con, f"StoreID = 'S13' and {FY26}"), "money")
    a["cap_s13_fy25"] = (_net(con, f"StoreID = 'S13' and {FY25}"), "money")

    # S12 kiosk closure
    last = one(con, "select max(MonthStart) from s where StoreID = 'S12'")
    a["cap_s12_last_month"] = (_month_label(last), "text")
    a["cap_s12_close_date"] = (one(con, "select strftime(CloseDate, '%-d %b %Y') from stores where StoreID='S12'"),
                               "text")
    a["cap_s12_last_month_net"] = (_net(con, f"StoreID = 'S12' and MonthStart = DATE '{last}'"), "money")
    a["cap_s12_fy25"] = (_net(con, f"StoreID = 'S12' and {FY25}"), "money")
    a["cap_s12_fy26"] = (_net(con, f"StoreID = 'S12' and {FY26}"), "money")
    # what the kiosk sold in the same months one year earlier (Nov 2024 - Jun 2025): sales FY26 no longer has
    a["cap_s12_lost"] = (_net(con, "StoreID = 'S12' and OrderDate between DATE '2024-11-01' and DATE '2025-06-30'"),
                         "money")
    a["cap_s12_phantom_budget"] = (_f(one(con, """
        select sum(BudgetAmount) from budget where StoreID = 'S12' and MonthStart >= DATE '2025-11-01'""")), "money")
    a["cap_s12_phantom_months"] = (one(con, """
        select count(distinct MonthStart) from budget where StoreID = 'S12' and MonthStart >= DATE '2025-11-01'"""),
        "int")

    # S13 ramp-up: first three full months vs the last three months of FY26
    a["cap_s13_open"] = (one(con, "select strftime(OpenDate, '%-d %b %Y') from stores where StoreID='S13'"), "text")
    first3 = _net(con, "StoreID = 'S13' and MonthStart between DATE '2025-05-01' and DATE '2025-07-01'") / 3
    last3 = _net(con, "StoreID = 'S13' and MonthStart between DATE '2026-04-01' and DATE '2026-06-01'") / 3
    a["cap_s13_first3"] = (first3, "money")
    a["cap_s13_last3"] = (last3, "money")
    a["cap_s13_ramp"] = ((last3 - first3) / first3, "spct1")
    nh = one(con, """select avg(m) from (select MonthStart, sum(net) m from s
                     where StoreID in ('S02','S03','S04','S06','S07','S09','S11') and MonthStart between
                     DATE '2026-04-01' and DATE '2026-06-01' group by StoreID, MonthStart)""")
    a["cap_neigh_avg_month"] = (_f(nh), "money")

    # budget variance by region, FY26
    for r in REGIONS:
        k = r.lower()
        n = _net(con, f"Region = '{r}' and {FY26}")
        b = _budget(con, f"st.Region = '{r}' and d.\"Fiscal Year\" = 'FY2026'")
        a[f"cap_bud_{k}"] = (b, "money")
        a[f"cap_bunder_{k}"] = (abs(n - b), "money")   # quoted as "$X under budget" (all regions are under)
        a[f"cap_bvarpct_{k}"] = ((n - b) / b, "spct1")
    b_all = _budget(con, "d.\"Fiscal Year\" = 'FY2026'")
    a["cap_bud_fy26"] = (b_all, "money")
    a["cap_bunder_fy26"] = (abs(net26 - b_all), "money")
    a["cap_bvarpct_fy26"] = ((net26 - b_all) / b_all, "spct1")
    mw_n = _net(con, f"Region = 'Midwest' and {FY26}")
    mw_b = a["cap_bud_midwest"][0] - a["cap_s12_phantom_budget"][0]
    a["cap_bvarpct_midwest_ex"] = ((mw_n - mw_b) / mw_b, "spct1")

    # iced share by month in FY26
    rows = con.execute(f"""
        select MonthStart,
               sum(net) filter (where Temperature = 'Iced') / sum(net) filter (where Temperature in ('Hot','Iced'))
        from s where {FY26} group by 1 order by 2 desc""").fetchall()
    a["cap_iced_peak_month"] = (_month_label(rows[0][0]), "text")
    a["cap_iced_peak"] = (rows[0][1], "pct1")
    over = sorted(r[0] for r in rows if r[1] > 0.5)
    names = [_month_label(d) for d in over]
    a["cap_iced_over_half_months"] = (", ".join(names[:-1]) + " and " + names[-1] if len(names) > 1 else names[0],
                                      "text")
    a["cap_iced_over_half_n"] = (len(over), "int")
    a["cap_iced_low_month"] = (_month_label(rows[-1][0]), "text")
    a["cap_iced_low"] = (rows[-1][1], "pct1")
    a["cap_iced_fy26"] = (_f(one(con, f"""
        select sum(net) filter (where Temperature = 'Iced') / sum(net) filter (where Temperature in ('Hot','Iced'))
        from s where {FY26}""")), "pct1")

    # loyalty tiers
    tier = dict(con.execute(f"""
        select m.Tier, sum(net) from s join members m using (MemberID) where {FY26} group by 1""").fetchall())
    member_sales = sum(_f(v) for k, v in tier.items() if k != "Guest")
    a["cap_member_sales_fy26"] = (member_sales, "money")
    a["cap_member_share_fy26"] = (member_sales / net26, "pct1")
    a["cap_goldres_share"] = ((_f(tier["Gold"]) + _f(tier["Reserve"])) / member_sales, "pct1")
    n_members = one(con, "select count(*) from members where MemberID <> 'GUEST'")
    n_gr = one(con, "select count(*) from members where Tier in ('Gold', 'Reserve')")
    a["cap_goldres_members_pct"] = (n_gr / n_members, "pct1")
    spend = dict(con.execute(f"""
        select m.Tier, sum(net) / count(distinct MemberID) from s join members m using (MemberID)
        where {FY26} and MemberID <> 'GUEST' group by 1""").fetchall())
    a["cap_spend_reserve"] = (_f(spend["Reserve"]), "money2")
    a["cap_spend_bean"] = (_f(spend["Bean"]), "money2")
    a["cap_spend_gold"] = (_f(spend["Gold"]), "money2")

    # online
    onl = _net(con, f"Channel = 'Online' and {FY26}")
    a["cap_online_net_fy26"] = (onl, "money")
    a["cap_online_share_fy26"] = (onl / net26, "pct1")
    a["cap_mobile_share_fy26"] = (_net(con, f"Channel = 'Mobile Order' and {FY26}") / net26, "pct1")
    return a


def tests(con):
    t = []
    tot = _net(con, FY26)
    parts = sum(_net(con, f"Region = '{r}' and {FY26}") for r in REGIONS)
    t.append(("Lab 5.1: the five regional views add up to the company FY26 total (no store in two roles)",
              abs(tot - parts) < 0.01, f"{parts:.2f} vs {tot:.2f}"))
    t.append(("Lab 5.1: RegionManagers has exactly one row per region, and covers every Stores region",
              one(con, "select count(*) = count(distinct Region) from region_managers") and
              one(con, """select count(*) from (select distinct Region from stores)
                          where Region not in (select Region from region_managers)""") == 0, ""))
    t.append(("Lab 5.1: manager emails are unique and lower-case (USERPRINCIPALNAME() comparisons)",
              one(con, "select count(distinct ManagerEmail) = count(*) and bool_and(ManagerEmail = lower(ManagerEmail)) "
                       "from region_managers"), ""))
    b_parts = sum(_budget(con, f"st.Region = '{r}' and d.\"Fiscal Year\" = 'FY2026'") for r in REGIONS)
    t.append(("Lab 5.1: per-region budgets add up to the FY26 budget",
              abs(b_parts - _budget(con, "d.\"Fiscal Year\" = 'FY2026'")) < 0.01, ""))
    t.append(("Capstone: Channel 'Online' is exactly store S14 (online share = S14 share)",
              one(con, "select count(*) from sales where (Channel = 'Online') <> (StoreID = 'S14')") == 0, ""))
    t.append(("Capstone: S12 has no sales after its close date, but budget rows for Nov-Dec 2025",
              one(con, "select count(*) from s where StoreID = 'S12' and OrderDate > CloseDate") == 0 and
              one(con, "select count(*) from budget where StoreID = 'S12' and MonthStart >= DATE '2025-11-01'") > 0,
              ""))
    t.append(("Capstone: every region finished FY26 under budget (pages say 'under')",
              all(_net(con, f"Region = '{r}' and {FY26}") < _budget(con, f"st.Region = '{r}' and d.\"Fiscal Year\" = 'FY2026'")
                  for r in REGIONS), ""))
    t.append(("Capstone: no S12 budget after Dec 2025",
              one(con, "select count(*) from budget where StoreID='S12' and MonthStart > DATE '2025-12-01'") == 0, ""))
    t.append(("Capstone: S13 opened in April 2025, so May 2025 is its first full month",
              str(one(con, "select OpenDate from stores where StoreID='S13'"))[:7] == "2025-04", ""))

    # Lab 5.3: the file-name filter is safe only if every monthly file holds exactly its own month
    files = _sales_files()
    bad = []
    for f in files:
        ym = f.stem[6:10] + "-" + f.stem[11:13]
        n_out = one(con, f"""select count(*) from read_csv('{f.as_posix()}', header=true, all_varchar=true)
                             where substr(OrderDateTime, 1, 7) <> '{ym}'""")
        if n_out:
            bad.append(f.name)
    t.append(("Lab 5.3: each sales_YYYY_MM.csv holds only that month (file-date filter can't drop or double rows)",
              not bad, ", ".join(bad)))
    t.append(("Lab 5.3: the regex-named monthly files exclude README and the '- Copy' file",
              len(files) == 30 and not any("Copy" in f.name for f in files), f"{len(files)} files"))
    return t
