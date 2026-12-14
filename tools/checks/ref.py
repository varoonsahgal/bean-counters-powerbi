"""
Reference pages (data dictionary, DAX cookbook, M cheat sheet, troubleshooting, glossary).

answers(): the figures quoted on data.md and ref-dax.md, recomputed from data/clean.
tests():   every factual claim the data dictionary makes about the files (keys, grains, coverage,
           store dates, pricing rules, traps) is asserted here, so the dictionary can't drift from the data.
"""
from __future__ import annotations

import csv

from .common import CLEAN, RAW, one

# Calculated column / disconnected table used by the segmentation patterns in ref-dax.md
EXTRA_COLUMNS = {"Products": ["Price Band"]}
EXTRA_TABLES = {"Spend Bands": ["Band", "Min Spend", "Max Spend"]}

# The store list printed on data.md (StoreID, name, city, region, type, open, close)
STORES_ON_PAGE = [
    ("S01", "Capitol Hill", "Seattle", "Northwest", "Flagship", "2019-03-02", ""),
    ("S02", "Ballard", "Seattle", "Northwest", "Neighborhood", "2020-06-13", ""),
    ("S03", "Pearl District", "Portland", "Northwest", "Neighborhood", "2021-04-10", ""),
    ("S04", "Alberta Arts", "Portland", "Northwest", "Neighborhood", "2022-08-20", ""),
    ("S05", "LoDo", "Denver", "Mountain", "Flagship", "2021-09-18", ""),
    ("S06", "Highlands", "Denver", "Mountain", "Neighborhood", "2023-02-11", ""),
    ("S07", "Pearl Street", "Boulder", "Mountain", "Neighborhood", "2022-05-07", ""),
    ("S08", "South Congress", "Austin", "South", "Flagship", "2022-03-12", ""),
    ("S09", "East Sixth", "Austin", "South", "Neighborhood", "2023-06-03", ""),
    ("S10", "Deep Ellum", "Dallas", "South", "Neighborhood", "2024-09-14", ""),
    ("S11", "Wicker Park", "Chicago", "Midwest", "Neighborhood", "2022-10-01", ""),
    ("S12", "The Loop Kiosk", "Chicago", "Midwest", "Kiosk", "2023-04-15", "2025-10-31"),
    ("S13", "North Loop", "Minneapolis", "Midwest", "Neighborhood", "2025-04-05", ""),
    ("S14", "Bean Club Online", "Seattle", "Online", "Online", "2020-11-01", ""),
]

ICED_SQL = """
    select sum(net) filter (where Temperature = 'Iced') / sum(net) filter (where Temperature in ('Hot', 'Iced'))
    from s join weather w on w.Date = s.OrderDate and w.City = s.City
    where s.Temperature in ('Hot', 'Iced') and {cond}
"""


def answers(con):
    a = {}
    rows = lambda t: one(con, f"select count(*) from {t}")  # noqa: E731
    a["ref_rows_stores"] = (rows("stores"), "int")
    a["ref_rows_members"] = (rows("members"), "int")
    a["ref_rows_regions"] = (rows("region_managers"), "int")
    a["ref_rows_dates"] = (rows("dates"), "int")
    a["ref_cities"] = (one(con, "select count(distinct City) from stores"), "int")

    # Sales
    a["ref_order_lines_max"] = (one(con, "select max(OrderLine) from sales"), "int")
    a["ref_qty_max"] = (one(con, "select max(Quantity) from sales"), "int")
    for ch, key in (("In-Store", "instore"), ("Mobile Order", "mobile"), ("Online", "online")):
        a[f"ref_lines_{key}"] = (one(con, f"select count(*) from sales where Channel = '{ch}'"), "int")
        a[f"ref_orders_{key}"] = (one(con, f"select count(distinct OrderID) from sales where Channel = '{ch}'"), "int")
    a["ref_member_line_share"] = (one(con, "select avg((MemberID <> 'GUEST')::int) from sales"), "pct1")
    a["ref_discount_lines"] = (one(con, "select count(*) from sales where DiscountAmount > 0"), "int")
    a["ref_discount_max"] = (one(con, "select max(DiscountAmount) from sales"), "money2")
    a["ref_ship_last"] = (one(con, "select max(ShipDate) from sales").isoformat(), "text")
    a["ref_ship_after_fy"] = (one(con, "select count(*) from sales where ShipDate > DATE '2026-06-30'"), "int")
    a["ref_ship_days_max"] = (one(con, "select max(datediff('day', OrderDate, ShipDate)) from sales"), "int")
    a["ref_closed_days"] = (one(con, """
        select count(*) from dates d where d.Date between DATE '2024-01-01' and DATE '2026-06-30'
        and not exists (select 1 from sales x where x.OrderDate = d.Date and x.StoreID <> 'S14')"""), "int")
    a["ref_sales_days"] = (one(con, "select count(distinct OrderDate) from sales"), "int")

    def mobile_share(month):
        return one(con, f"""select count(distinct OrderID) filter (where Channel = 'Mobile Order') * 1.0
                             / count(distinct OrderID) from sales
                             where Channel <> 'Online' and strftime(OrderDate, '%Y-%m') = '{month}'""")
    a["ref_mobile_share_first"] = (mobile_share("2024-01"), "pct0")
    a["ref_mobile_share_last"] = (mobile_share("2026-06"), "pct0")
    a["ref_online_dec_ratio"] = (one(con, """
        select (select count(distinct OrderID) from sales where Channel = 'Online' and strftime(OrderDate, '%Y-%m') = '2025-12')
             / ((select count(distinct OrderID) from sales where Channel = 'Online'
                 and OrderDate between DATE '2025-01-01' and DATE '2025-10-31') / 10.0)"""), "dec1")
    a["ref_subcategories"] = (one(con, "select count(distinct Subcategory) from products"), "int")

    # Products and pricing
    for cat in ("Espresso Bar", "Brewed & Tea", "Bakery", "Whole Bean", "Merch"):
        key = cat.split()[0].lower()
        a[f"ref_products_{key}"] = (one(con, f"select count(*) from products where Category = '{cat}'"), "int")
    a["ref_products_seasonal"] = (one(con, "select count(*) from products where IsSeasonal = 'Yes'"), "int")
    a["ref_products_launched"] = (one(con, "select count(*) from products where LaunchDate is not null"), "int")
    a["ref_products_sold_2024"] = (one(con, "select count(distinct ProductID) from sales where OrderDate < DATE '2025-01-01'"), "int")
    def rise(cond):
        return one(con, f"""
        select avg(p.ListPrice / x.p24 - 1) from products p
        join (select ProductID, max(UnitPrice) p24 from sales where OrderDate < DATE '2025-01-01' group by 1) x
        using (ProductID) where {cond}""")
    a["ref_price_rise_drinks"] = (rise("p.Category in ('Espresso Bar', 'Brewed & Tea', 'Bakery')"), "pct0")
    a["ref_price_rise_bean"] = (rise("p.Category = 'Whole Bean'"), "pct0")

    # Members
    a["ref_member_join_first"] = (one(con, "select min(JoinDate) from members").isoformat(), "text")
    a["ref_member_join_last"] = (one(con, "select max(JoinDate) from members").isoformat(), "text")
    a["ref_member_birth_min"] = (one(con, "select min(BirthYear) from members"), "text")
    a["ref_member_birth_max"] = (one(con, "select max(BirthYear) from members"), "text")
    a["ref_members_buying"] = (one(con, """select count(*) from members m where MemberID <> 'GUEST'
                                           and exists (select 1 from sales x where x.MemberID = m.MemberID)"""), "int")

    # Budget
    a["ref_budget_months"] = (one(con, "select count(distinct MonthStart) from budget"), "int")
    a["ref_budget_stores"] = (one(con, "select count(distinct StoreID) from budget"), "int")

    # Weather link
    a["ref_iced_cold"] = (one(con, ICED_SQL.format(cond="w.HighTempF < 50")), "pct0")
    a["ref_iced_hot"] = (one(con, ICED_SQL.format(cond="w.HighTempF >= 80")), "pct0")

    # ref-dax: expected results quoted next to the cookbook patterns
    a["ref_fy_rows"] = (one(con, "select count(distinct FY) from s"), "int")
    a["ref_shipped_jul26"] = (one(con, "select sum(net) from s where ShipDate between DATE '2026-07-01' and DATE '2026-07-31'"), "money2")
    a["ref_austin_jul25_high"] = (one(con, """select avg(HighTempF) from weather
                                              where City = 'Austin' and Date between DATE '2025-07-01' and DATE '2025-07-31'"""), "dec1")
    top = con.execute("select StoreName, sum(net) from s where FY = 'FY2026' group by 1 order by 2 desc limit 1").fetchone()
    a["ref_top_store_fy26"] = (top[0], "text")
    a["ref_top_store_fy26_net"] = (top[1], "money")
    a["ref_regulars"] = (one(con, """select count(*) from (select MemberID from sales where MemberID <> 'GUEST'
                                     group by 1 having count(distinct OrderID) >= 10)"""), "int")
    return a


def _csv_rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def tests(con):
    t = []
    q = lambda sql: one(con, sql)  # noqa: E731

    # keys and grains
    t.append(("Sales grain: (OrderID, OrderLine) is unique",
              q("select count(*) - count(distinct (OrderID, OrderLine)) from sales") == 0, ""))
    t.append(("Dimension keys are unique (Products, Stores, Members, RegionManagers, Date)",
              all(q(f"select count(*) - count(distinct {k}) from {tb}") == 0 for tb, k in
                  (("products", "ProductID"), ("stores", "StoreID"), ("members", "MemberID"),
                   ("region_managers", "Region"), ("dates", "Date"))), ""))
    t.append(("Budget grain: (StoreID, Category, MonthStart) is unique",
              q("select count(*) - count(distinct (StoreID, Category, MonthStart)) from budget") == 0, ""))
    t.append(("Weather grain: (Date, City) is unique",
              q("select count(*) - count(distinct (Date, City)) from weather") == 0, ""))
    t.append(("Category is not unique in Products (so Products-Budget is many-to-many)",
              q("select count(*) > count(distinct Category) from products"), ""))
    t.append(("Every Budget category exists in Products",
              q("select count(*) from budget b where not exists (select 1 from products p where p.Category = b.Category)") == 0, ""))
    t.append(("Every Budget MonthStart is the 1st of a month",
              q("select count(*) from budget where day(MonthStart) <> 1") == 0, ""))
    t.append(("Every store Region has exactly one manager",
              q("select count(*) from stores s where (select count(*) from region_managers r where r.Region = s.Region) <> 1") == 0, ""))
    t.append(("Every store city has weather; weather has 8 cities",
              q("select count(*) from stores s where not exists (select 1 from weather w where w.City = s.City)") == 0
              and q("select count(distinct City) from weather") == 8, ""))
    t.append(("Sales MemberID: GUEST for walk-ins, never blank; the GUEST row exists in Members",
              q("select count(*) from sales where MemberID is null or MemberID = ''") == 0
              and q("select count(*) from members where MemberID = 'GUEST' and Tier = 'Guest'") == 1, ""))

    # coverage
    t.append(("Date table is contiguous 2024-01-01..2026-12-31 and covers every OrderDate and ShipDate",
              q("select count(*) from dates") == q("select datediff('day', DATE '2024-01-01', DATE '2026-12-31') + 1")
              and q("select min(Date) from dates").isoformat() == "2024-01-01"
              and q("select count(*) from sales where OrderDate not between DATE '2024-01-01' and DATE '2026-12-31' "
                    "or ShipDate > DATE '2026-12-31'") == 0, ""))
    t.append(("Sales run 2024-01-01..2026-06-30 and every calendar day has sales (Online never closes)",
              (q("select min(OrderDate) from sales").isoformat(), q("select max(OrderDate) from sales").isoformat(),
               q("select count(distinct OrderDate) from sales")) == ("2024-01-01", "2026-06-30", 912), ""))
    t.append(("Physical stores closed only on Thanksgiving and Christmas Day",
              sorted(str(r[0]) for r in con.execute("""
                  select d.Date from dates d where d.Date between DATE '2024-01-01' and DATE '2026-06-30'
                  and not exists (select 1 from sales x where x.OrderDate = d.Date and x.StoreID <> 'S14')""").fetchall())
              == ["2024-11-28", "2024-12-25", "2025-11-27", "2025-12-25"], ""))
    t.append(("Weather covers the same 912 days (with gaps); clean weather = raw rows",
              q("select min(Date) from weather").isoformat() == "2024-01-01"
              and q("select max(Date) from weather").isoformat() == "2026-06-30"
              and len(_csv_rows(RAW / "weather.csv")) == q("select count(*) from weather"), ""))

    # channels and shipping
    t.append(("Online orders are all S14 and S14 sells only Online",
              q("select count(*) from sales where (Channel = 'Online') <> (StoreID = 'S14')") == 0, ""))
    t.append(("ShipDate is filled exactly for Online lines, 1-4 days after the order",
              q("select count(*) from sales where (ShipDate is not null) <> (Channel = 'Online')") == 0
              and q("select min(datediff('day', OrderDate, ShipDate)) from sales") == 1
              and q("select max(datediff('day', OrderDate, ShipDate)) from sales") == 4, ""))
    t.append(("Online sells only Whole Bean and Merch; budget for S14 is only those two categories",
              q("select count(*) from s where StoreID = 'S14' and Category not in ('Whole Bean', 'Merch')") == 0
              and q("select count(*) from budget where StoreID = 'S14' and Category not in ('Whole Bean', 'Merch')") == 0, ""))

    # pricing and discounts
    t.append(("From 2025-01-01 every UnitPrice equals the product's ListPrice",
              q("select count(*) from sales x join products p using (ProductID) "
                "where x.OrderDate >= DATE '2025-01-01' and x.UnitPrice <> p.ListPrice") == 0, ""))
    t.append(("Merch prices did not change on 2025-01-01",
              q("select count(*) from sales x join products p using (ProductID) "
                "where p.Category = 'Merch' and x.UnitPrice <> p.ListPrice") == 0, ""))
    t.append(("Each product has one price per period (before / after the increase)",
              q("select max(c) from (select ProductID, OrderDate >= DATE '2025-01-01' as after, count(distinct UnitPrice) c "
                "from sales group by 1, 2)") == 1, ""))
    t.append(("Guests never get a discount; 0 <= DiscountAmount <= line value",
              q("select count(*) from sales where MemberID = 'GUEST' and DiscountAmount > 0") == 0
              and q("select count(*) from sales where DiscountAmount < 0 or DiscountAmount > Quantity * UnitPrice") == 0, ""))
    t.append(("Member discounts are tier % (Bean 0, Gold 5, Reserve 10) or one free drink",
              q("""select count(*) from sales x join members m using (MemberID) where m.MemberID <> 'GUEST'
                   and x.DiscountAmount <> x.UnitPrice
                   and abs(x.DiscountAmount - x.Quantity * x.UnitPrice *
                       case m.Tier when 'Gold' then 0.05 when 'Reserve' then 0.10 else 0 end) > 0.0101""") == 0,
              "to the cent (half-cent rounding either way)"))

    # products
    t.append(("Seasonal products sell only in their SeasonMonths; launch products not before LaunchDate",
              q("""select count(*) from sales x join products p using (ProductID)
                   where (p.IsSeasonal = 'Yes' and not list_contains(string_split(p.SeasonMonths, '/'), month(x.OrderDate)::varchar))
                      or (p.LaunchDate is not null and x.OrderDate < p.LaunchDate)""") == 0, ""))
    t.append(("Temperature is Hot/Iced only for drinks, N/A otherwise",
              q("select count(*) from products where (Temperature in ('Hot', 'Iced')) <> "
                "(Category in ('Espresso Bar', 'Brewed & Tea'))") == 0, ""))

    # stores as printed on the page
    page = [tuple(r) for r in STORES_ON_PAGE]
    data = [(r["StoreID"], r["StoreName"], r["City"], r["Region"], r["StoreType"], r["OpenDate"], r["CloseDate"])
            for r in _csv_rows(CLEAN / "stores.csv")]
    t.append(("Store table on data.md matches stores.csv", page == data, ""))
    t.append(("Examples on data.md: kiosk is 400 sq ft; Iced Latte costs 1.10 and lists at 5.55; Austin 2025-07-14 was 100/80",
              q("select SquareFeet from stores where StoreID = 'S12'") == 400
              and q("select UnitCost::varchar || '/' || ListPrice::varchar from products where ProductID = 'P109'") == "1.10/5.55"
              and q("select HighTempF || '/' || LowTempF from weather where City = 'Austin' and Date = DATE '2025-07-14'") == "100/80",
              ""))
    t.append(("Budget exists only while a store is planned: S10 from Sep 2024, S13 from Apr 2025, S12 to Dec 2025",
              [str(x) for x in con.execute("""select min(MonthStart), max(MonthStart) from budget where StoreID = 'S10'
                    union all select min(MonthStart), max(MonthStart) from budget where StoreID = 'S13'
                    union all select min(MonthStart), max(MonthStart) from budget where StoreID = 'S12'""").fetchall()]
              == ["(datetime.date(2024, 9, 1), datetime.date(2026, 6, 1))",
                  "(datetime.date(2025, 4, 1), datetime.date(2026, 6, 1))",
                  "(datetime.date(2024, 1, 1), datetime.date(2025, 12, 1))"], ""))
    t.append(("Member IDs ascend with JoinDate",
              q("""select count(*) from (select JoinDate, lag(JoinDate) over (order by MemberID) prev
                   from members where MemberID <> 'GUEST') where JoinDate < prev""") == 0, ""))

    t.append(("ref-dax: July 2026 has shipped sales but no orders; Date table covers it",
              q("select count(*) from sales where OrderDate >= DATE '2026-07-01'") == 0
              and q("select count(*) from sales where ShipDate >= DATE '2026-07-01'") > 0, ""))
    t.append(("ref-dax: Store Rank 1 in FY2026 is unique (no tie at the top)",
              q("""select count(*) from (select StoreName, sum(net) n from s where FY = 'FY2026' group by 1)
                   where n = (select max(n) from (select sum(net) n from s where FY = 'FY2026' group by StoreName))""") == 1, ""))

    # raw-file traps described on data.md
    raw_p = _csv_rows(RAW / "products.csv")
    t.append(("Raw products: every List Price starts with $; 4 categories carry trailing spaces",
              all(r["List Price"].startswith("$") for r in raw_p)
              and sorted(r["Product ID"] for r in raw_p if r["Category"] != r["Category"].strip())
              == ["P303", "P306", "P402", "P504"], ""))
    raw_b = _csv_rows(RAW / "budget_wide.csv")
    t.append(("Raw budget: 30 month columns + Total; last row is a Notes row",
              sum(c[:2] == "20" for c in raw_b[0]) == 30 and "Total" in raw_b[0]
              and raw_b[-1]["StoreID"].startswith("Notes"), ""))
    raw_m = _csv_rows(RAW / "loyalty_members.csv")
    opt = {r["Email Opt-In"] for r in raw_m}
    t.append(("Raw members: names 'LAST, First'; opt-in spelled several ways; dd/mm/yyyy dates",
              all("," in r["Member Name"] for r in raw_m)
              and {"Y", "yes", "TRUE", "1"} <= opt
              and any(int(r["Joined"][:2]) > 12 for r in raw_m), ""))
    raw_w = _csv_rows(RAW / "weather.csv")
    t.append(("Raw weather: PrecipIn uses 'T' for trace amounts",
              sum(r["PrecipIn"] == "T" for r in raw_w) > 0, ""))
    return t
