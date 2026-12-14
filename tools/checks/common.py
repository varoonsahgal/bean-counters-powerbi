"""
Shared helpers for the "DAX twin": a DuckDB copy of the Bean Counter semantic model.

Each tools/checks/dayN.py module exposes
    answers(con) -> dict[str, tuple[value, fmt]]   numbers quoted in the course (key -> value, format)
    tests(con)   -> list[tuple[name, bool, detail]]  integrity / equivalence checks
and optionally
    EXTRA_COLUMNS   {table: [calculated columns created in the labs]}
    EXTRA_TABLES    {table: [columns]}  (calculated / helper tables created in the labs)
    EXTRA_FUNCTIONS [DAX user-defined functions created in the labs]

The SQL in these modules is the independent "twin" of the DAX shown to students:
same filter context, written a second way, so a wrong number in a lab is caught at build time.
"""
from __future__ import annotations

from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
CLEAN = ROOT / "data" / "clean"

# The semantic model students end Day 2 with (table -> columns). Used by the DAX linter.
MODEL = {
    "Sales": ["OrderID", "OrderLine", "OrderDate", "OrderTime", "StoreID", "Channel", "MemberID", "ProductID",
              "Quantity", "UnitPrice", "DiscountAmount", "ShipDate", "Order Hour"],
    "Products": ["ProductID", "ProductName", "Category", "Subcategory", "Temperature", "IsSeasonal", "SeasonMonths",
                 "LaunchDate", "UnitCost", "ListPrice"],
    "Stores": ["StoreID", "StoreName", "City", "State", "Region", "StoreType", "OpenDate", "CloseDate", "SquareFeet",
               "Latitude", "Longitude"],
    "Members": ["MemberID", "FirstName", "LastName", "FullName", "Email", "JoinDate", "BirthYear", "Tier",
                "HomeStoreID", "City", "State", "EmailOptIn"],
    "Date": ["Date", "Year", "Quarter", "Month Number", "Month", "Year Month", "Month Start", "Weekday Number",
             "Weekday", "Is Weekend", "Fiscal Year", "Fiscal Quarter", "Fiscal Month Number"],
    "Budget": ["StoreID", "Category", "MonthStart", "BudgetAmount"],
    "Weather": ["Date", "City", "State", "HighTempF", "LowTempF", "PrecipIn"],
    "RegionManagers": ["Region", "ManagerName", "ManagerEmail"],
    "_Measures": [],
}


def connect() -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    c = CLEAN.as_posix()
    con.execute(f"""
        create table sales as select * from read_csv('{c}/sales.csv', header=true, columns={{
            'OrderID':'VARCHAR','OrderLine':'INTEGER','OrderDate':'DATE','OrderTime':'TIME','StoreID':'VARCHAR',
            'Channel':'VARCHAR','MemberID':'VARCHAR','ProductID':'VARCHAR','Quantity':'INTEGER',
            'UnitPrice':'DECIMAL(10,2)','DiscountAmount':'DECIMAL(10,2)','ShipDate':'DATE'}});
        create table products as select * from read_csv('{c}/products.csv', header=true, columns={{
            'ProductID':'VARCHAR','ProductName':'VARCHAR','Category':'VARCHAR','Subcategory':'VARCHAR',
            'Temperature':'VARCHAR','IsSeasonal':'VARCHAR','SeasonMonths':'VARCHAR','LaunchDate':'DATE',
            'UnitCost':'DECIMAL(10,2)','ListPrice':'DECIMAL(10,2)'}});
        create table stores as select * from read_csv('{c}/stores.csv', header=true, columns={{
            'StoreID':'VARCHAR','StoreName':'VARCHAR','City':'VARCHAR','State':'VARCHAR','Region':'VARCHAR',
            'StoreType':'VARCHAR','OpenDate':'DATE','CloseDate':'DATE','SquareFeet':'INTEGER',
            'Latitude':'DOUBLE','Longitude':'DOUBLE'}});
        create table members as select *, FirstName || ' ' || LastName as FullName
            from read_csv('{c}/members.csv', header=true, columns={{
            'MemberID':'VARCHAR','FirstName':'VARCHAR','LastName':'VARCHAR','Email':'VARCHAR','JoinDate':'DATE',
            'BirthYear':'INTEGER','Tier':'VARCHAR','HomeStoreID':'VARCHAR','City':'VARCHAR','State':'VARCHAR',
            'EmailOptIn':'BOOLEAN'}});
        create table budget as select * from read_csv('{c}/budget.csv', header=true, columns={{
            'StoreID':'VARCHAR','Category':'VARCHAR','MonthStart':'DATE','BudgetAmount':'DECIMAL(12,2)'}});
        create table weather as select * from read_csv('{c}/weather.csv', header=true, columns={{
            'Date':'DATE','City':'VARCHAR','State':'VARCHAR','HighTempF':'INTEGER','LowTempF':'INTEGER',
            'PrecipIn':'DECIMAL(6,2)'}});
        create table region_managers as select * from read_csv('{c}/region_managers.csv', header=true);

        -- the Date table students build in Day 2 (2024-01-01 .. 2026-12-31, fiscal year starts 1 July)
        create table dates as
        select d::DATE as Date,
               year(d) as Year,
               'Q' || quarter(d) as Quarter,
               month(d) as "Month Number",
               strftime(d, '%b') as Month,
               strftime(d, '%Y-%m') as "Year Month",
               date_trunc('month', d)::DATE as "Month Start",
               isodow(d) as "Weekday Number",
               strftime(d, '%a') as Weekday,
               isodow(d) >= 6 as "Is Weekend",
               'FY' || (year(d) + case when month(d) >= 7 then 1 else 0 end) as "Fiscal Year",
               'FQ' || (((month(d) + 5) % 12) // 3 + 1) as "Fiscal Quarter",
               ((month(d) + 5) % 12) + 1 as "Fiscal Month Number"
        from range(DATE '2024-01-01', DATE '2027-01-01', INTERVAL 1 DAY) t(d);

        -- convenience: one row per sales line with the base measures' ingredients
        create view s as
        select sl.*, (sl.Quantity * sl.UnitPrice) as gross, (sl.Quantity * sl.UnitPrice - sl.DiscountAmount) as net,
               sl.Quantity * p.UnitCost as cogs, p.ProductName, p.Category, p.Subcategory, p.Temperature,
               st.StoreName, st.City, st.Region, st.StoreType, st.OpenDate, st.CloseDate,
               d.Year, d."Fiscal Year" as FY, d."Month Start" as MonthStart, d.Quarter, d."Is Weekend" as IsWeekend,
               hour(sl.OrderTime) as OrderHour
        from sales sl
        join products p using (ProductID)
        join stores st using (StoreID)
        join dates d on d.Date = sl.OrderDate;
    """)
    return con


def one(con, sql: str):
    """Run a query that returns a single value."""
    row = con.execute(sql).fetchone()
    return None if row is None else row[0]


# ---------------------------------------------------------------- formatting
def fmt_value(value, fmt: str) -> str:
    if value is None:
        return "(blank)"
    v = float(value) if fmt not in ("text",) else value
    if fmt == "money":       # $1,234,567
        return f"${v:,.0f}"
    if fmt == "money2":      # $12.34
        return f"${v:,.2f}"
    if fmt == "moneyk":      # $1.23M / $456.7K
        return f"${v/1e6:,.2f}M" if abs(v) >= 1e6 else f"${v/1e3:,.1f}K"
    if fmt == "int":         # 1,234
        return f"{v:,.0f}"
    if fmt == "dec1":
        return f"{v:,.1f}"
    if fmt == "dec2":
        return f"{v:,.2f}"
    if fmt == "pct1":        # 12.3%
        return f"{v*100:,.1f}%"
    if fmt == "pct0":
        return f"{v*100:,.0f}%"
    if fmt == "spct1":       # +12.3% / -4.5%
        return f"{v*100:+,.1f}%"
    if fmt == "text":
        return str(value)
    raise ValueError(f"unknown format {fmt}")
