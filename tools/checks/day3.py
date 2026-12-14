"""
Day 3 - The Grind (DAX).

Every number quoted in content/day3.md and lab-3-*.md is computed here, in SQL, against the DuckDB twin.
The SQL is written independently of the DAX in the labs: same question, answered a second way.
If a lab's DAX and this SQL disagree, one of them is wrong - and the build tells us.

Measure definitions students write (canonical names, home table _Measures) live in the lab pages and in
site/downloads/day3-measures.dax.
"""
from __future__ import annotations

from .common import ROOT, one

# Lab columns/helpers that aren't part of the Day 2 model
EXTRA_COLUMNS = {
    "Sales": ["Line Net"],                       # Lab 3.1 experiment (created, then deleted)
    "Stores": ["Lifetime Net", "Lifetime Net Naive"],   # Lab 3.2 context-transition demo (deleted afterwards)
}
EXTRA_FUNCTIONS = ["CURRENTGROUP"]               # used by the Lab 3.3 heat-band query (GROUPBY)

CATS = {"espresso": "Espresso Bar", "brewed": "Brewed & Tea", "bakery": "Bakery", "bean": "Whole Bean",
        "merch": "Merch"}
REGIONS = ["Northwest", "Mountain", "South", "Midwest", "Online"]

# Like-for-like window: the FY25 vs FY26 comparison (1 Jul 2024 - 30 Jun 2026)
LFL_START, LFL_END = "2024-07-01", "2026-06-30"
LFL_RULE = f"OpenDate <= DATE '{LFL_START}' and (CloseDate is null or CloseDate >= DATE '{LFL_END}')"


def f(x):
    return None if x is None else float(x)


def net(con, where="true"):
    return f(one(con, f"select sum(Quantity * UnitPrice - DiscountAmount) from s where {where}"))


def share(con, part, whole):
    p, w = net(con, part), net(con, whole)
    return None if not w else (p or 0) / w


def iced_share(con, where="true"):
    iced = net(con, f"({where}) and Temperature = 'Iced'") or 0
    hot = net(con, f"({where}) and Temperature = 'Hot'") or 0
    return iced / (iced + hot) if iced + hot else None


def avg_high(con, city, d1, d2):
    return f(one(con, f"select avg(HighTempF) from weather where City = '{city}' and Date between '{d1}' and '{d2}'"))


def top_products(con, where, n=1):
    rows = con.execute(f"""
        select ProductName, sum(net) v from s where {where} group by 1 order by v desc""").fetchall()
    best = rows[0][1]
    ties = [r[0] for r in rows if r[1] == best]
    return " & ".join(sorted(ties)) if n == 1 else rows[:n]


def dense_rank(con, dim, name, where):
    rows = con.execute(f"select {dim}, sum(net) v from s where {where} group by 1 order by v desc").fetchall()
    distinct_vals = sorted({r[1] for r in rows}, reverse=True)
    val = dict(rows)[name]
    return distinct_vals.index(val) + 1


def money0(v):
    return f"${v:,.0f}"


def answers(con):
    a = {}
    total = net(con)

    # ---------------------------------------------------------------- Lab 3.1 · core + members
    member = net(con, "MemberID <> 'GUEST'")
    a["d3_member_sales"] = (member, "money")
    a["d3_member_share"] = (member / total, "pct1")
    a["d3_guest_sales"] = (total - member, "money")
    for fy in ("FY2025", "FY2026"):
        a[f"d3_member_share_fy{fy[-2:]}"] = (share(con, f"FY = '{fy}' and MemberID <> 'GUEST'", f"FY = '{fy}'"), "pct1")
    units = f(one(con, "select sum(Quantity) from sales"))
    orders = f(one(con, "select count(distinct OrderID) from sales"))
    a["d3_items_per_order"] = (units / orders, "dec2")
    a["d3_wrong_gross"] = (f(one(con, "select sum(Quantity) * sum(UnitPrice) from sales")), "money")   # SUM x SUM mistake
    for fy in ("FY2024", "FY2025", "FY2026"):
        u = f(one(con, f"select sum(Quantity) from s where FY = '{fy}'"))
        o = f(one(con, f"select count(distinct OrderID) from s where FY = '{fy}'"))
        a[f"d3_items_per_order_fy{fy[-2:]}"] = (u / o, "dec2")

    for k, cat in CATS.items():
        n = net(con, f"Category = '{cat}'")
        cogs = f(one(con, f"select sum(cogs) from s where Category = '{cat}'"))
        a[f"d3_net_{k}"] = (n, "money")
        a[f"d3_gm_{k}"] = ((n - cogs) / n, "pct1")
    stores = con.execute("select StoreName, sum(net) v from s group by 1 order by v desc").fetchall()
    a["d3_top_store"] = (stores[0][0], "text")
    a["d3_top_store_net"] = (stores[0][1], "money")
    a["d3_second_store"] = (stores[1][0], "text")
    a["d3_second_store_net"] = (stores[1][1], "money")
    a["d3_store_count"] = (one(con, "select count(*) from stores"), "int")

    # ---------------------------------------------------------------- Lab 3.2 · CALCULATE
    a["d3_capitol_lifetime"] = (net(con, "StoreName = 'Capitol Hill'"), "money")
    a["d3_northloop_lifetime"] = (net(con, "StoreName = 'North Loop'"), "money")

    iced = net(con, "Temperature = 'Iced'")
    hot = net(con, "Temperature = 'Hot'")
    na = net(con, "Temperature = 'N/A'")
    a["d3_iced_sales"] = (iced, "money")
    a["d3_hot_sales"] = (hot, "money")
    a["d3_food_bean_sales"] = (na, "money")
    a["d3_iced_share"] = (iced / (iced + hot), "pct1")
    for fy in ("FY2024", "FY2025", "FY2026"):
        a[f"d3_iced_share_fy{fy[-2:]}"] = (iced_share(con, f"FY = '{fy}'"), "pct1")
    a["d3_iced_share_jul25"] = (iced_share(con, "MonthStart = DATE '2025-07-01'"), "pct1")
    a["d3_iced_share_jan26"] = (iced_share(con, "MonthStart = DATE '2026-01-01'"), "pct1")
    for r in ("South", "Northwest", "Midwest", "Mountain"):
        a[f"d3_iced_share_{r.lower()}"] = (iced_share(con, f"Region = '{r}'"), "pct1")
    a["d3_iced_share_online"] = ("(blank)", "text")   # online sells beans and merch only: iced + hot = 0

    for y in (2024, 2025, 2026):
        a[f"d3_mobile_share_{y}"] = (share(con, f"Year = {y} and Channel = 'Mobile Order'", f"Year = {y}"), "pct1")
    a["d3_mobile_share"] = (share(con, "Channel = 'Mobile Order'", "true"), "pct1")
    online = net(con, "Channel = 'Online'")
    a["d3_online_sales"] = (online, "money")
    a["d3_online_share"] = (online / total, "pct1")
    a["d3_online_sales_fy26"] = (net(con, "FY = 'FY2026' and Channel = 'Online'"), "money")

    a["d3_pct_all_online"] = (share(con, "StoreName = 'Bean Club Online'", "true"), "pct1")
    a["d3_pct_all_capitol"] = (share(con, "StoreName = 'Capitol Hill'", "true"), "pct1")
    a["d3_pct_all_lodo"] = (share(con, "StoreName = 'LoDo'", "true"), "pct1")
    a["d3_pct_sel_lodo_mountain"] = (share(con, "StoreName = 'LoDo'", "Region = 'Mountain'"), "pct1")
    a["d3_mountain_net"] = (net(con, "Region = 'Mountain'"), "money")
    a["d3_pct_cat_latte"] = (share(con, "ProductName = 'Latte'", "Category = 'Espresso Bar'"), "pct1")
    a["d3_pct_cat_sandwich"] = (share(con, "ProductName = 'Breakfast Sandwich'", "Category = 'Bakery'"), "pct1")
    a["d3_pct_cat_coldbrew"] = (share(con, "ProductName = 'Cold Brew'", "Category = 'Brewed & Tea'"), "pct1")
    a["d3_pct_all_latte"] = (share(con, "ProductName = 'Latte'", "true"), "pct1")

    lfl25 = net(con, f"FY = 'FY2025' and {LFL_RULE}")
    lfl26 = net(con, f"FY = 'FY2026' and {LFL_RULE}")
    a["d3_lfl_fy25"] = (lfl25, "money")
    a["d3_lfl_fy26"] = (lfl26, "money")
    a["d3_lfl_growth"] = ((lfl26 - lfl25) / lfl25, "spct1")
    a["d3_lfl_store_count"] = (one(con, f"select count(*) from stores where {LFL_RULE}"), "int")
    excl = con.execute(f"select StoreName from stores where not ({LFL_RULE}) order by StoreID").fetchall()
    a["d3_lfl_excluded"] = (", ".join(r[0] for r in excl), "text")
    a["d3_lfl_excluded_count"] = (len(excl), "int")
    fy25, fy26 = net(con, "FY = 'FY2025'"), net(con, "FY = 'FY2026'")
    a["d3_growth_from_new"] = (((fy26 - fy25) - (lfl26 - lfl25)), "money")

    # ---------------------------------------------------------------- Lab 3.3 · time intelligence
    n2025, n2026 = net(con, "Year = 2025"), net(con, "Year = 2026")
    h1_2025 = net(con, "OrderDate between DATE '2025-01-01' and DATE '2025-06-30'")
    a["d3_naive_yoy_2026"] = ((n2026 - n2025) / n2025, "spct1")
    n2024 = net(con, "Year = 2024")
    a["d3_yoy_2025"] = ((n2025 - n2024) / n2024, "spct1")
    a["d3_py_2026_fixed"] = (h1_2025, "money")
    a["d3_yoy_2026_h1"] = ((n2026 - h1_2025) / h1_2025, "spct1")
    h1_2024 = net(con, "OrderDate between DATE '2024-01-01' and DATE '2024-06-30'")
    a["d3_py_fy25"] = (h1_2024, "money")
    a["d3_yoy_fy25"] = ((fy25 - h1_2024) / h1_2024, "spct1")
    a["d3_yoy_fy26_amt"] = (fy26 - fy25, "money")

    fytd_dec25 = net(con, "OrderDate between DATE '2025-07-01' and DATE '2025-12-31'")
    pytd_dec25 = net(con, "OrderDate between DATE '2024-07-01' and DATE '2024-12-31'")
    a["d3_fytd_dec25"] = (fytd_dec25, "money")
    a["d3_pytd_dec25"] = (pytd_dec25, "money")
    a["d3_fytd_growth_dec25"] = ((fytd_dec25 - pytd_dec25) / pytd_dec25, "spct1")
    a["d3_fytd_mar26"] = (net(con, "OrderDate between DATE '2025-07-01' and DATE '2026-03-31'"), "money")

    a["d3_28d_jun26"] = (net(con, "OrderDate between DATE '2026-06-03' and DATE '2026-06-30'"), "money")
    a["d3_28d_jun25"] = (net(con, "OrderDate between DATE '2025-06-03' and DATE '2025-06-30'"), "money")
    a["d3_net_jun26"] = (net(con, "MonthStart = DATE '2026-06-01'"), "money")

    def shipped(d1, d2):
        return f(one(con, f"""select sum(Quantity * UnitPrice - DiscountAmount) from sales
                              where ShipDate between DATE '{d1}' and DATE '{d2}'"""))
    a["d3_online_jun26_order"] = (net(con, "Channel = 'Online' and MonthStart = DATE '2026-06-01'"), "money")
    a["d3_shipped_jun26"] = (shipped("2026-06-01", "2026-06-30"), "money")
    a["d3_shipped_jul26"] = (shipped("2026-07-01", "2026-07-31"), "money")
    a["d3_shipped_jul26_lines"] = (one(con, "select count(*) from sales where ShipDate >= DATE '2026-07-01'"), "int")
    a["d3_last_ship"] = (str(one(con, "select max(ShipDate) from sales")), "text")
    a["d3_max_ship_lag"] = (one(con, "select max(ShipDate - OrderDate) from sales where ShipDate is not null"), "int")

    def budget(where="true"):
        return f(one(con, f"""select sum(b.BudgetAmount) from budget b join stores st using (StoreID)
                              join dates d on d.Date = b.MonthStart where {where}"""))
    bud26 = budget("d.\"Fiscal Year\" = 'FY2026'")
    a["d3_budget_fy26"] = (bud26, "money")
    a["d3_budget_short_fy26"] = (bud26 - fy26, "money")      # FY26 came in under budget by this much
    a["d3_budget_var_pct_fy26"] = ((fy26 - bud26) / bud26, "spct1")
    for fy in ("FY2024", "FY2025"):
        b = budget(f"d.\"Fiscal Year\" = '{fy}'")
        n = net(con, f"FY = '{fy}'")
        a[f"d3_budget_var_pct_fy{fy[-2:]}"] = ((n - b) / b, "spct1")
    reg = {}
    for r in REGIONS:
        b = budget(f"d.\"Fiscal Year\" = 'FY2026' and st.Region = '{r}'")
        n = net(con, f"FY = 'FY2026' and Region = '{r}'")
        reg[r] = (n - b) / b
        a[f"d3_bvar_pct_{r.lower()}"] = (reg[r], "spct1")
    a["d3_bvar_best_region"] = (max(reg, key=reg.get), "text")
    a["d3_bvar_worst_region"] = (min(reg, key=reg.get), "text")
    a["d3_budget_espresso_fy26"] = (budget("d.\"Fiscal Year\" = 'FY2026' and b.Category = 'Espresso Bar'"), "money")
    a["d3_latte_net_fy26"] = (net(con, "FY = 'FY2026' and ProductName = 'Latte'"), "money")
    a["d3_s12_ghost_budget"] = (budget("b.StoreID = 'S12' and b.MonthStart >= DATE '2025-11-01'"), "money")

    a["d3_temp_sc_jul25"] = (avg_high(con, "Austin", "2025-07-01", "2025-07-31"), "dec1")
    a["d3_iced_sc_jul25"] = (iced_share(con, "StoreName = 'South Congress' and MonthStart = DATE '2025-07-01'"), "pct1")
    a["d3_temp_ch_jan26"] = (avg_high(con, "Seattle", "2026-01-01", "2026-01-31"), "dec1")
    a["d3_iced_ch_jan26"] = (iced_share(con, "StoreName = 'Capitol Hill' and MonthStart = DATE '2026-01-01'"), "pct1")
    a["d3_temp_nl_jan26"] = (avg_high(con, "Minneapolis", "2026-01-01", "2026-01-31"), "dec1")
    a["d3_iced_nl_jan26"] = (iced_share(con, "StoreName = 'North Loop' and MonthStart = DATE '2026-01-01'"), "pct1")
    a["d3_temp_all"] = (f(one(con, "select avg(HighTempF) from weather")), "dec1")
    a["d3_seattle_stores"] = (one(con, "select count(*) from stores where City = 'Seattle'"), "int")
    a["d3_weather_cities"] = (one(con, "select count(distinct City) from stores"), "int")

    # heat bands: one row per (order date, store city) with that day's high, as in the DAX query
    bands = con.execute("""
        with cd as (
            select OrderDate, City,
                   sum(net) filter (where Temperature = 'Iced') as iced,
                   sum(net) filter (where Temperature in ('Hot', 'Iced')) as hoticed
            from s group by 1, 2),
        b as (
            select cd.*, w.HighTempF,
                   case when w.HighTempF is null then 'none'
                        when w.HighTempF < 50 then 'lt50'
                        when w.HighTempF < 65 then '50_64'
                        when w.HighTempF < 80 then '65_79'
                        else '80' end as band
            from cd left join weather w on w.Date = cd.OrderDate and w.City = cd.City)
        select band, sum(iced) / sum(hoticed), count(*) from b group by 1""").fetchall()
    for band, v, n in bands:
        a[f"d3_band_{band}"] = (v, "pct1")
        a[f"d3_band_{band}_days"] = (n, "int")

    # ---------------------------------------------------------------- Lab 3.4 · ranking, text, UDF, visual calcs
    a["d3_rank_capitol_all"] = (dense_rank(con, "StoreName", "Capitol Hill", "true"), "int")
    a["d3_rank_northloop_fy26"] = (dense_rank(con, "StoreName", "North Loop", "FY = 'FY2026'"), "int")
    a["d3_rank_lodo_fy26"] = (dense_rank(con, "StoreName", "LoDo", "FY = 'FY2026'"), "int")
    a["d3_rank_lodo_mountain_fy26"] = (dense_rank(con, "StoreName", "LoDo", "FY = 'FY2026' and Region = 'Mountain'"), "int")
    fy26_stores = con.execute("select StoreName, sum(net) v from s where FY = 'FY2026' group by 1 order by v desc").fetchall()
    a["d3_top_store_fy26"] = (fy26_stores[0][0], "text")
    a["d3_top_cafe_fy26"] = (next(r[0] for r in fy26_stores if r[0] != "Bean Club Online"), "text")
    a["d3_stores_fy26"] = (len(fy26_stores), "int")
    a["d3_stores_2024"] = (one(con, "select count(distinct StoreID) from s where Year = 2024"), "int")
    a["d3_rank_oatlatte_fy26"] = (dense_rank(con, "ProductName", "Oat Milk Latte", "FY = 'FY2026'"), "int")
    a["d3_rank_coldbrew_fy26"] = (dense_rank(con, "ProductName", "Cold Brew", "FY = 'FY2026'"), "int")

    for fy in ("FY2024", "FY2025", "FY2026"):
        a[f"d3_top_product_fy{fy[-2:]}"] = (top_products(con, f"FY = '{fy}'"), "text")
    a["d3_top_product_jul25"] = (top_products(con, "MonthStart = DATE '2025-07-01'"), "text")
    a["d3_top_product_oct25"] = (top_products(con, "MonthStart = DATE '2025-10-01'"), "text")
    a["d3_top_product_dec25"] = (top_products(con, "MonthStart = DATE '2025-12-01'"), "text")
    a["d3_top_product_online_fy26"] = (top_products(con, "FY = 'FY2026' and StoreName = 'Bean Club Online'"), "text")
    a["d3_top_product_sc_fy26"] = (top_products(con, "FY = 'FY2026' and StoreName = 'South Congress'"), "text")
    a["d3_top_product_kiosk_fy26"] = (top_products(con, "FY = 'FY2026' and StoreName = 'The Loop Kiosk'"), "text")
    kiosk = con.execute("""select ProductName, sum(net) v from s where FY = 'FY2026' and StoreName = 'The Loop Kiosk'
                           group by 1 order by v desc limit 2""").fetchall()
    a["d3_kiosk_gap"] = (float(kiosk[0][1] - kiosk[1][1]), "money2")
    a["d3_kiosk_second"] = (kiosk[1][0], "text")

    top3 = top_products(con, "FY = 'FY2026'", n=3)
    for i, (name, v) in enumerate(top3, 1):
        a[f"d3_top3_fy26_{i}"] = (name, "text")
        a[f"d3_top3_fy26_{i}_net"] = (v, "money")
    a["d3_top3_fy26_share"] = (sum(float(v) for _, v in top3) / fy26, "pct1")

    # Store Status (SWITCH(TRUE())) for FY26 vs FY25
    rows = con.execute("""
        select st.StoreName,
               sum(s.net) filter (where s.FY = 'FY2026') as cur,
               sum(s.net) filter (where s.FY = 'FY2025') as py
        from stores st left join s using (StoreID) group by 1""").fetchall()
    status = {"New": 0, "Hot streak": 0, "Steady": 0, "Flat": 0, "Cooling": 0}
    which = {}
    for name, cur, py in rows:
        if cur is None:
            continue
        if py is None:
            st = "New"
        else:
            g = (float(cur) - float(py)) / float(py)
            st = "Hot streak" if g >= 0.20 else "Steady" if g >= 0.05 else "Flat" if g >= 0 else "Cooling"
        status[st] += 1
        which.setdefault(st, []).append(name)
    for k, v in status.items():
        a[f"d3_status_{k.split()[0].lower()}"] = (v, "int")
    a["d3_status_hot_names"] = (", ".join(sorted(which.get("Hot streak", []))), "text")
    a["d3_status_cooling_names"] = (", ".join(sorted(which.get("Cooling", []))), "text")
    ch26 = net(con, "FY = 'FY2026' and StoreName = 'Capitol Hill'")
    a["d3_title_example"] = (f"Capitol Hill · FY2026 · {money0(ch26)} net sales", "text")
    a["d3_title_all"] = (f"All stores · All years · {money0(total)} net sales", "text")
    a["d3_capitol_fy26"] = (ch26, "money")
    ch25 = net(con, "FY = 'FY2025' and StoreName = 'Capitol Hill'")
    a["d3_capitol_yoy_fy26"] = ((ch26 - ch25) / ch25, "spct1")

    # visual calculations on a FY2026 month axis
    months = con.execute("""select MonthStart, sum(net) from s where FY = 'FY2026' group by 1 order by 1""").fetchall()
    vals = {str(m): float(v) for m, v in months}
    a["d3_vc_running_dec25"] = (sum(v for m, v in vals.items() if m <= "2025-12-01"), "money")
    a["d3_vc_mavg3_jun26"] = ((vals["2026-04-01"] + vals["2026-05-01"] + vals["2026-06-01"]) / 3, "money")
    a["d3_vc_mom_jun26_down"] = (vals["2026-05-01"] - vals["2026-06-01"], "money")   # June is below May by this much
    a["d3_net_may26"] = (vals["2026-05-01"], "money")

    return a


def tests(con):
    t = []
    total = net(con)
    line_net = f(one(con, "select sum(Quantity * UnitPrice - DiscountAmount) from sales"))
    t.append(("Line Net column summed == Net Sales measure", abs(line_net - total) < 0.01, f"{line_net} vs {total}"))
    parts = sum(net(con, f"Temperature = '{x}'") for x in ("Iced", "Hot", "N/A"))
    t.append(("Iced + Hot + N/A partition Net Sales", abs(parts - total) < 0.01, ""))
    t.append(("Temperature has exactly three values (Iced, Hot, N/A)",
              one(con, "select count(distinct Temperature) from products") == 3, ""))
    t.append(("Member + Guest == Net Sales",
              abs(net(con, "MemberID <> 'GUEST'") + net(con, "MemberID = 'GUEST'") - total) < 0.01, ""))
    t.append(("Channel shares sum to 100%",
              abs(sum(share(con, f"Channel = '{c}'", "true") for c in ("In-Store", "Mobile Order", "Online")) - 1) < 1e-9, ""))
    t.append(("Online sells only Whole Bean and Merch (so Iced Share is blank for Bean Club Online)",
              one(con, "select count(*) from s where Channel = 'Online' and Temperature <> 'N/A'") == 0, ""))
    t.append(("% of All Stores sums to 100% across stores",
              abs(f(one(con, f"select sum(v) from (select sum(net) / {total} v from s group by StoreID)")) - 1) < 1e-9, ""))
    t.append(("% of Category sums to 100% inside Espresso Bar",
              abs(f(one(con, """select sum(v) from (select sum(net) / (select sum(net) from s where Category = 'Espresso Bar') v
                                 from s where Category = 'Espresso Bar' group by ProductName)""")) - 1) < 1e-9, ""))
    t.append(("Data starts 1 Jan 2024, so FY2024 is a six-month fiscal year",
              one(con, "select count(distinct MonthStart) from s where FY = 'FY2024'") == 6, ""))
    t.append(("FYTD at 30 Jun 2026 == FY2026 Net Sales",
              abs(net(con, "OrderDate between DATE '2025-07-01' and DATE '2026-06-30'") - net(con, "FY = 'FY2026'")) < 0.01, ""))
    t.append(("Last order date is 30 Jun 2026 (the Has-sales guard boundary)",
              str(one(con, "select max(OrderDate) from sales")) == "2026-06-30", ""))
    t.append(("Only online lines have a ShipDate, and every online line has one",
              one(con, "select count(*) from sales where (ShipDate is null) = (Channel = 'Online')") == 0, ""))
    t.append(("ShipDate is never before OrderDate",
              one(con, "select count(*) from sales where ShipDate < OrderDate") == 0, ""))
    shipped_all = f(one(con, "select sum(Quantity*UnitPrice-DiscountAmount) from sales where ShipDate is not null"))
    t.append(("Shipped Sales over all dates == Online Sales", abs(shipped_all - net(con, "Channel = 'Online'")) < 0.01, ""))
    t.append(("Every ship date falls inside the Date table (ends 2026-12-31)",
              one(con, "select count(*) from sales where ShipDate > DATE '2026-12-31'") == 0, ""))
    t.append(("Budget grain is Store x Category x Month (unique, no product column)",
              one(con, "select count(*) from budget") ==
              one(con, "select count(*) from (select distinct StoreID, Category, MonthStart from budget)"), ""))
    t.append(("Budget months are all first-of-month dates",
              one(con, "select count(*) from budget where day(MonthStart) <> 1") == 0, ""))
    t.append(("Weather is unique per City x Date (safe for LOOKUPVALUE / TREATAS)",
              one(con, "select count(*) from weather") ==
              one(con, "select count(*) from (select distinct City, Date from weather)"), ""))
    t.append(("Every store city has weather rows",
              one(con, "select count(*) from stores where City not in (select distinct City from weather)") == 0, ""))
    t.append(("S12 is budgeted for Nov-Dec 2025 but sold nothing then",
              one(con, "select count(*) from budget where StoreID = 'S12' and MonthStart >= DATE '2025-11-01'") > 0 and
              one(con, "select count(*) from sales where StoreID = 'S12' and OrderDate >= DATE '2025-11-01'") == 0, ""))
    t.append(("LFL window excludes exactly the three stores that opened or closed inside it",
              one(con, f"select count(*) from stores where not ({LFL_RULE})") == 3, ""))
    run = net(con, "OrderDate between DATE '2025-07-01' and DATE '2025-12-31'")
    run2 = f(one(con, """select sum(v) from (select MonthStart, sum(net) v from s where FY = 'FY2026'
                         and MonthStart <= DATE '2025-12-01' group by 1)"""))
    t.append(("RUNNINGSUM at Dec 2025 on a FY2026 month axis == Net Sales FYTD at Dec 2025", abs(run - run2) < 0.01, ""))
    kiosk = con.execute("""select sum(net) v from s where FY = 'FY2026' and StoreName = 'The Loop Kiosk'
                           group by ProductName order by v desc limit 2""").fetchall()
    t.append(("FY26 is under budget and June 2026 is below May 2026 (the text says 'short' and 'down')",
              (float(one(con, "select sum(BudgetAmount) from budget b join dates d on d.Date = b.MonthStart where d.\"Fiscal Year\" = 'FY2026'"))
               > net(con, "FY = 'FY2026'")) and net(con, "MonthStart = DATE '2026-06-01'") < net(con, "MonthStart = DATE '2026-05-01'"), ""))
    t.append(("Kiosk FY26 top two products are within $1 (the near-tie the lab points out)",
              0 < float(kiosk[0][0] - kiosk[1][0]) < 1, ""))
    return t
