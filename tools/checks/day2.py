"""
Day 2 - The Roast (modeling).

The model students build today is declared below (TABLES, RELATIONSHIPS). The tests prove every
relationship claim the labs make against the data: the "one" side really is unique, every key on the
"many" side finds a partner (no blank row), the many-to-many really is many-to-many, and the Date table
built from the lab's DAX/M formulas equals the twin's Date table row for row.

Answers are the numbers students see in Labs 2.1-2.4, computed with SQL against the clean files.
"""
from __future__ import annotations

import datetime as dt

from .common import one

# Tables at the end of Lab 2.1 (seven from Day 1, plus Date and _Measures)
TABLES = ["Sales", "Products", "Stores", "Members", "RegionManagers", "Budget", "Weather", "Date", "_Measures"]

# (lab, many-side table.col, one-side table.col, cardinality, active, direction)
RELATIONSHIPS = [
    ("2.1", "sales.ProductID", "products.ProductID", "many-to-one", True, "single"),
    ("2.1", "sales.StoreID", "stores.StoreID", "many-to-one", True, "single"),
    ("2.1", "sales.MemberID", "members.MemberID", "many-to-one", True, "single"),
    ("2.1", "sales.OrderDate", "dates.Date", "many-to-one", True, "single"),
    ("2.1", "sales.ShipDate", "dates.Date", "many-to-one", False, "single"),
    ("2.2", "budget.StoreID", "stores.StoreID", "many-to-one", True, "single"),
    ("2.2", "budget.Category", "products.Category", "many-to-many", True, "single (Products filters Budget)"),
    ("2.2", "budget.MonthStart", "dates.Date", "many-to-one", True, "single"),
    ("2.2", "weather.Date", "dates.Date", "many-to-one", True, "single"),
]

# Day 2 adds one placeholder measure (Day 3 builds the real menu) and the stretch-goal bridge table.
EXTRA_TABLES = {"Cities": ["City"], "Categories": ["Category"]}


def _q(con, sql):
    return con.execute(sql).fetchall()


def _days(y0: int, y1: int) -> int:
    return (dt.date(y1, 12, 31) - dt.date(y0, 1, 1)).days + 1


def answers(con):
    a = {}
    # ------------------------------------------------------------ model shape
    a["d2_tables"] = (len(TABLES), "int")
    a["d2_rel_21"] = (sum(r[0] == "2.1" for r in RELATIONSHIPS), "int")
    a["d2_rel_22_new"] = (sum(r[0] == "2.2" for r in RELATIONSHIPS), "int")
    a["d2_rel_total"] = (len(RELATIONSHIPS), "int")
    a["d2_rel_active"] = (sum(r[4] for r in RELATIONSHIPS), "int")
    a["d2_rel_inactive"] = (sum(not r[4] for r in RELATIONSHIPS), "int")

    # ------------------------------------------------------------ Date table
    a["d2_date_rows"] = (one(con, "select count(*) from dates"), "int")
    a["d2_date_months"] = (one(con, 'select count(distinct "Month Start") from dates'), "int")
    a["d2_date_fy_values"] = (one(con, 'select count(distinct "Fiscal Year") from dates'), "int")
    a["d2_date_first"] = (one(con, "select min(Date) from dates").isoformat(), "text")
    a["d2_date_last"] = (one(con, "select max(Date) from dates").isoformat(), "text")
    a["d2_ship_after_june"] = (one(con, "select count(*) from sales where ShipDate > DATE '2026-06-30'"), "int")
    a["d2_max_ship"] = (one(con, "select max(ShipDate) from sales").isoformat(), "text")

    # CALENDARAUTO() would scan every date column in the model: earliest is a store opening in 2019
    date_cols = [("sales", "OrderDate"), ("sales", "ShipDate"), ("products", "LaunchDate"), ("stores", "OpenDate"),
                 ("stores", "CloseDate"), ("members", "JoinDate"), ("budget", "MonthStart"), ("weather", "Date")]
    mins = [one(con, f'select min("{c}") from {t}') for t, c in date_cols]
    maxs = [one(con, f'select max("{c}") from {t}') for t, c in date_cols]
    lo, hi = min(mins), max(maxs)
    a["d2_calendarauto_first"] = (dt.date(lo.year, 1, 1).isoformat(), "text")
    a["d2_calendarauto_rows"] = (_days(lo.year, hi.year), "int")
    a["d2_earliest_date"] = (lo.isoformat(), "text")

    # Auto date/time: one hidden table per date column (full calendar years) while no relationships exist
    a["d2_autodate_tables"] = (len(date_cols), "int")
    a["d2_autodate_rows"] = (sum(_days(lo_.year, hi_.year) for lo_, hi_ in zip(mins, maxs)), "int")
    # after Day 2's relationships, only columns NOT on the many side of a relationship would still get one
    many_side = {r[1] for r in RELATIONSHIPS}
    left = [(t, c) for t, c in date_cols if f"{t}.{c}" not in many_side]
    a["d2_autodate_tables_after"] = (len(left), "int")

    # ------------------------------------------------------------ Lab 2.1 checkpoints (Line Count = COUNTROWS(Sales))
    for y in (2024, 2025, 2026):
        a[f"d2_lines_{y}"] = (one(con, f"select count(*) from sales where year(OrderDate) = {y}"), "int")
    for fy in ("FY2024", "FY2025", "FY2026"):
        a[f"d2_lines_fy{fy[-2:]}"] = (one(con, f"select count(*) from s where FY = '{fy}'"), "int")
    for reg in ("Northwest", "Mountain", "South", "Midwest", "Online"):
        a[f"d2_lines_{reg.lower()}"] = (one(con, f"select count(*) from s where Region = '{reg}'"), "int")
    for cat, key in (("Espresso Bar", "espresso"), ("Brewed & Tea", "brewed"), ("Bakery", "bakery"),
                     ("Whole Bean", "wholebean"), ("Merch", "merch")):
        a[f"d2_lines_cat_{key}"] = (one(con, f"select count(*) from s where Category = '{cat}'"), "int")
    a["d2_members_rows"] = (one(con, "select count(*) from members"), "int")
    a["d2_fullname_distinct"] = (one(con, "select count(distinct FullName) from members"), "int")

    # ------------------------------------------------------------ Lab 2.2: Budget
    for fy in ("FY2024", "FY2025", "FY2026"):
        a[f"d2_budget_fy{fy[-2:]}"] = (one(con, f"""
            select sum(BudgetAmount) from budget b join dates d on d.Date = b.MonthStart
            where d."Fiscal Year" = '{fy}'"""), "money")
    a["d2_budget_unique_grain"] = (one(con, "select count(*) from (select distinct StoreID, Category, MonthStart from budget)"), "int")
    cats = dict(_q(con, "select Category, sum(BudgetAmount) from budget group by 1"))
    nprod = dict(_q(con, "select Category, count(*) from products group by 1"))
    a["d2_budget_espresso"] = (cats["Espresso Bar"], "money")
    a["d2_budget_bakery"] = (cats["Bakery"], "money")
    a["d2_budget_brewed"] = (cats["Brewed & Tea"], "money")
    a["d2_budget_wholebean"] = (cats["Whole Bean"], "money")
    a["d2_budget_merch"] = (cats["Merch"], "money")
    a["d2_espresso_products"] = (nprod["Espresso Bar"], "int")
    # Budget by ProductName: every product row shows its whole category's budget
    rowsum = sum(float(cats[c]) * nprod[c] for c in cats)
    total = float(one(con, "select sum(BudgetAmount) from budget"))
    a["d2_budget_product_rowsum"] = (rowsum, "money")
    a["d2_budget_product_ratio"] = (rowsum / total, "dec1")
    a["d2_budget_latte_row"] = (one(con, """
        select sum(b.BudgetAmount) from budget b where b.Category = (select Category from products where ProductName = 'Latte')"""), "money")

    # S12 closed 31 Oct 2025 but is budgeted for Nov and Dec 2025
    a["d2_s12_close"] = (one(con, "select CloseDate from stores where StoreID = 'S12'").isoformat(), "text")
    a["d2_s12_last_sale"] = (one(con, "select max(OrderDate) from sales where StoreID = 'S12'").isoformat(), "text")
    a["d2_s12_nov"] = (one(con, "select sum(BudgetAmount) from budget where StoreID='S12' and MonthStart = DATE '2025-11-01'"), "money")
    a["d2_s12_dec"] = (one(con, "select sum(BudgetAmount) from budget where StoreID='S12' and MonthStart = DATE '2025-12-01'"), "money")
    a["d2_s12_ghost"] = (one(con, "select sum(BudgetAmount) from budget where StoreID='S12' and MonthStart > DATE '2025-10-31'"), "money")
    a["d2_s14_budget_categories"] = (one(con, "select count(distinct Category) from budget where StoreID = 'S14'"), "int")

    # Budget sits on the 1st of each month: by weekday it's nonsense
    wd = _q(con, "select strftime(MonthStart, '%a') wd, sum(BudgetAmount) amt from budget group by 1 order by 2 desc")
    a["d2_budget_weekday_top"] = (wd[0][0], "text")
    a["d2_budget_weekday_top_amt"] = (wd[0][1], "money")
    a["d2_budget_weekday_low"] = (wd[-1][0], "text")
    a["d2_budget_weekday_low_amt"] = (wd[-1][1], "money")
    a["d2_budget_jul25"] = (one(con, "select sum(BudgetAmount) from budget where MonthStart = DATE '2025-07-01'"), "money")

    # ------------------------------------------------------------ Lab 2.2: Weather
    a["d2_weather_cities"] = (one(con, "select count(distinct City) from weather"), "int")
    a["d2_store_cities"] = (one(con, "select count(distinct City) from stores"), "int")
    a["d2_seattle_stores"] = (one(con, "select count(*) from stores where City = 'Seattle'"), "int")
    a["d2_multi_store_cities"] = (one(con, "select count(*) from (select City from stores group by 1 having count(*) > 1)"), "int")
    a["d2_weather_avg_all"] = (one(con, "select avg(HighTempF) from weather"), "dec1")
    hot = _q(con, "select City, avg(HighTempF) from weather group by 1 order by 2 desc")
    a["d2_weather_hottest"] = (hot[0][0], "text")
    a["d2_weather_hottest_avg"] = (hot[0][1], "dec1")
    a["d2_weather_coldest"] = (hot[-1][0], "text")
    a["d2_weather_coldest_avg"] = (hot[-1][1], "dec1")
    a["d2_weather_seattle_avg"] = (one(con, "select avg(HighTempF) from weather where City='Seattle'"), "dec1")
    a["d2_weather_seattle_sum"] = (one(con, "select sum(HighTempF) from weather where City='Seattle'"), "int")
    a["d2_weather_seattle_days"] = (one(con, "select count(*) from weather where City='Seattle'"), "int")

    # ------------------------------------------------------------ Lab 2.3: cardinality (DISTINCTCOUNT counts a blank as a value)
    a["d2_distinct_orderid"] = (one(con, "select count(distinct OrderID) from sales"), "int")
    a["d2_distinct_ordertime"] = (one(con, "select count(distinct OrderTime) from sales"), "int")
    a["d2_distinct_orderhour"] = (one(con, "select count(distinct hour(OrderTime)) from sales"), "int")
    a["d2_distinct_minutes"] = (one(con, "select count(distinct hour(OrderTime) * 60 + minute(OrderTime)) from sales"), "int")
    a["d2_distinct_orderdate"] = (one(con, "select count(distinct OrderDate) from sales"), "int")
    a["d2_distinct_shipdate_dax"] = (one(con, "select count(distinct ShipDate) + (count(*) > count(ShipDate))::INT from sales"), "int")
    a["d2_distinct_shipdate"] = (one(con, "select count(distinct ShipDate) from sales"), "int")
    a["d2_distinct_memberid"] = (one(con, "select count(distinct MemberID) from sales"), "int")
    a["d2_distinct_unitprice"] = (one(con, "select count(distinct UnitPrice) from sales"), "int")
    a["d2_distinct_discount"] = (one(con, "select count(distinct DiscountAmount) from sales"), "int")
    a["d2_distinct_quantity"] = (one(con, "select count(distinct Quantity) from sales"), "int")
    a["d2_distinct_orderline"] = (one(con, "select count(distinct OrderLine) from sales"), "int")
    a["d2_lines_per_order"] = (one(con, "select count(*) * 1.0 / count(distinct OrderID) from sales"), "dec2")
    a["d2_orderid_unique_share"] = (one(con, "select count(distinct OrderID) * 1.0 / count(*) from sales"), "pct0")
    a["d2_sales_cols_before"] = (len(_q(con, "describe sales")), "int")
    a["d2_sales_cols_after"] = (len(_q(con, "describe sales")) + 1, "int")

    # ------------------------------------------------------------ Lab 2.4: sabotage outcomes
    ship = dict(_q(con, "select coalesce(year(ShipDate)::VARCHAR, '(Blank)'), count(*) from sales group by 1"))
    a["d2_s1_2024"] = (ship["2024"], "int")
    a["d2_s1_2025"] = (ship["2025"], "int")
    a["d2_s1_2026"] = (ship["2026"], "int")
    a["d2_s1_blank"] = (ship["(Blank)"], "int")
    a["d2_s1_blank_share"] = (ship["(Blank)"] / one(con, "select count(*) from sales"), "pct1")
    latte = _q(con, "select count(*), sum(Quantity) from sales where ProductID = (select ProductID from products where ProductName = 'Latte')")[0]
    a["d2_s3_latte_lines"] = (latte[0], "int")
    a["d2_s3_latte_qty"] = (latte[1], "int")
    a["d2_s3_latte_id"] = (one(con, "select ProductID from products where ProductName = 'Latte'"), "text")
    a["d2_s4_ballard_members"] = (one(con, "select count(distinct MemberID) from sales where StoreID = 'S02'"), "int")
    a["d2_s5_years"] = (one(con, "select count(distinct Year) from dates"), "int")
    a["d2_sum_of_year"] = (one(con, "select sum(Year) from dates"), "int")
    a["d2_s9_day_15jul"] = a["d2_budget_jul25"]
    return a


def tests(con):
    t = []
    # every relationship claim the labs make
    for lab, many, onecol, card, active, direction in RELATIONSHIPS:
        mt, mc = many.split(".")
        ot, oc = onecol.split(".")
        dupes = one(con, f'select count(*) - count(distinct "{oc}") from {ot}')
        if card == "many-to-one":
            t.append((f"Lab {lab}: {ot}[{oc}] is unique, so {mt}->{ot} can be many-to-one", dupes == 0, f"{dupes} duplicates"))
        else:
            many_dupes = one(con, f'select count(*) - count(distinct "{mc}") from {mt}')
            t.append((f"Lab {lab}: {mt}[{mc}] and {ot}[{oc}] both repeat, so the relationship must be many-to-many",
                      dupes > 0 and many_dupes > 0, f"{dupes} / {many_dupes} repeats"))
        orphans = one(con, f'select count(*) from {mt} where "{mc}" is not null and "{mc}" not in (select "{oc}" from {ot})')
        t.append((f"Lab {lab}: every {mt}[{mc}] finds a partner in {ot}[{oc}] (no blank row)", orphans == 0, f"{orphans} orphans"))

    # grains
    t.append(("Lab 2.2: Budget grain is store x category x month (no duplicates)",
              one(con, "select count(*) from budget") == one(con, "select count(*) from (select distinct StoreID, Category, MonthStart from budget)"), ""))
    t.append(("Lab 2.2: every Budget[MonthStart] is the 1st of a month",
              one(con, "select count(*) from budget where day(MonthStart) <> 1") == 0, ""))
    t.append(("Lab 2.2: Weather grain is date x city (no duplicates)",
              one(con, "select count(*) from weather") == one(con, "select count(*) from (select distinct Date, City from weather)"), ""))
    t.append(("Lab 2.2: Stores[City] repeats (so Weather can't be a lookup for Stores)",
              one(con, "select count(*) - count(distinct City) from stores") > 0, ""))
    t.append(("Lab 2.2: every store city has weather, every weather city has a store",
              one(con, "select count(*) from (select distinct City from stores) where City not in (select City from weather)") == 0
              and one(con, "select count(*) from (select distinct City from weather) where City not in (select City from stores)") == 0, ""))
    t.append(("Lab 2.2: S12 has no sales after it closed but budget for Nov-Dec 2025",
              one(con, "select count(*) from sales where StoreID='S12' and OrderDate > DATE '2025-10-31'") == 0
              and one(con, "select count(*) from budget where StoreID='S12' and MonthStart > DATE '2025-10-31'") == 10, ""))
    t.append(("Day 5 prep: RegionManagers[Region] is unique and covers every store region",
              one(con, "select count(*) - count(distinct Region) from region_managers") == 0
              and one(con, "select count(*) from stores where Region not in (select Region from region_managers)") == 0, ""))

    # Date table: contiguous, covers every date the facts use
    t.append(("Lab 2.1: Date table is contiguous (one row per day, no gaps)",
              one(con, "select count(*) from dates") == one(con, "select (max(Date) - min(Date)) + 1 from dates")
              and one(con, "select count(*) - count(distinct Date) from dates") == 0, ""))
    for tbl, col in (("sales", "OrderDate"), ("sales", "ShipDate"), ("budget", "MonthStart"), ("weather", "Date")):
        t.append((f"Lab 2.1: Date table covers every {tbl}[{col}]",
                  one(con, f'select count(*) from {tbl} where "{col}" is not null and "{col}" not in (select Date from dates)') == 0, ""))

    # Replay the lab's DAX/M Date formulas in Python and compare with the twin's Date table
    rows = con.execute('select Date, Year, Quarter, "Month Number", Month, "Year Month", "Month Start", '
                       '"Weekday Number", Weekday, "Is Weekend", "Fiscal Year", "Fiscal Quarter", "Fiscal Month Number" '
                       'from dates order by Date').fetchall()
    bad = 0
    for r in rows:
        d = r[0]
        m = d.month
        expect = (d, d.year, f"Q{(m - 1) // 3 + 1}", m, d.strftime("%b"), d.strftime("%Y-%m"), d.replace(day=1),
                  d.isoweekday(), d.strftime("%a"), d.isoweekday() >= 6,
                  f"FY{d.year + (1 if m >= 7 else 0)}",           # "FY" & ( YEAR + IF ( MONTH >= 7, 1, 0 ) )
                  f"FQ{int(((m + 5) % 12) / 3) + 1}",              # "FQ" & ( INT ( MOD ( MONTH + 5, 12 ) / 3 ) + 1 )
                  (m + 5) % 12 + 1)                                # MOD ( MONTH + 5, 12 ) + 1
        bad += tuple(r) != expect
    t.append(("Lab 2.1: the lab's Date formulas reproduce the twin Date table (all columns, all rows)", bad == 0, f"{bad} rows differ"))
    t.append(("Lab 2.1: July is fiscal month 1 and June is fiscal month 12",
              one(con, 'select min("Fiscal Month Number") from dates where "Month Number" = 7') == 1
              and one(con, 'select min("Fiscal Month Number") from dates where "Month Number" = 6') == 12, ""))

    # Lab 2.4 sabotage 1: only online lines have a ShipDate
    t.append(("Lab 2.4: lines with a ShipDate are exactly the Online lines",
              one(con, "select count(*) from sales where ShipDate is not null") == one(con, "select count(*) from sales where Channel = 'Online'")
              and one(con, "select count(*) from sales where ShipDate is not null and Channel <> 'Online'") == 0, ""))
    return t
