"""
Day 1 - Green Beans (connect & shape).

The pandas code below replays the Power Query steps from the Day 1 labs against data/raw and
asserts that the result equals data/clean. If a lab step is wrong, the build fails.
"""
from __future__ import annotations

import pandas as pd

from .common import CLEAN, RAW, one

SALES_COLS = ["OrderID", "OrderLine", "OrderDateTime", "StoreID", "Channel", "MemberID", "ProductID", "Quantity",
              "UnitPrice", "DiscountAmount", "ShipDate"]


def _folder():
    files = sorted((RAW / "sales").iterdir())
    return files


def _combine(files):
    frames = [pd.read_csv(f, dtype=str, keep_default_na=False) for f in files]
    return pd.concat(frames, ignore_index=True)


def _members_pipeline():
    """Lab 1.2 Part B, step by step (mirrors the M in the lab)."""
    raw = pd.read_csv(RAW / "loyalty_members.csv", dtype=str, keep_default_na=False)
    steps = {"raw": len(raw)}
    df = raw.drop_duplicates()                                   # Remove Rows > Remove Duplicates (all columns)
    steps["after_exact_dupes"] = len(df)
    df = df.copy()
    df["Tier"] = df["Tier"].str.strip().str.title()              # Trim + Capitalize Each Word
    name = df["Member Name"].str.split(",", n=1, expand=True)    # Split by delimiter ", " left-most
    df["LastName"] = name[0].str.strip().str.title()
    df["FirstName"] = name[1].str.strip().str.title()
    loc = df["Location"].str.split(",", n=1, expand=True)
    df["City"], df["State"] = loc[0].str.strip(), loc[1].str.strip()
    df["JoinDate"] = pd.to_datetime(df["Joined"], format="%d/%m/%Y").dt.date   # Change type using locale en-GB
    df["EmailOptIn"] = df["Email Opt-In"].str.lower().isin(["y", "yes", "true", "1"])
    df["LastUpdated"] = pd.to_datetime(df["Last Updated"])
    # Group By MemberID -> Max LastUpdated, then inner-merge back (keep the newest record)
    latest = df.groupby("Member ID", as_index=False)["LastUpdated"].max()
    df = df.merge(latest, on=["Member ID", "LastUpdated"], how="inner")
    steps["after_keep_latest"] = len(df)
    return df, steps


def answers(con):
    a = {}
    files = _folder()
    csvs = [f for f in files if f.suffix == ".csv"]
    good = [f for f in csvs if "Copy" not in f.name]
    a["d1_folder_files"] = (len(files), "int")
    a["d1_csv_files"] = (len(csvs), "int")
    a["d1_monthly_files"] = (len(good), "int")

    all_rows = _combine(csvs)
    good_rows = _combine(good)
    copy_rows = len(all_rows) - len(good_rows)
    a["d1_rows_with_copy"] = (len(all_rows), "int")
    a["d1_rows_clean"] = (len(good_rows), "int")
    a["d1_copy_rows"] = (copy_rows, "int")

    def net(df):
        return (df["Quantity"].astype(int) * df["UnitPrice"].astype(float) - df["DiscountAmount"].astype(float)).sum()

    a["d1_net_with_copy"] = (net(all_rows), "money")
    a["d1_net_clean"] = (net(good_rows), "money")
    a["d1_phantom_net"] = (net(all_rows) - net(good_rows), "money")
    a["d1_qty_clean"] = (good_rows["Quantity"].astype(int).sum(), "int")
    a["d1_guest_lines"] = ((good_rows["MemberID"] == "").sum(), "int")
    a["d1_online_lines"] = ((good_rows["Channel"] == "Online").sum(), "int")
    a["d1_distinct_orders"] = (good_rows["OrderID"].nunique(), "int")
    dt = pd.to_datetime(good_rows["OrderDateTime"])
    a["d1_distinct_datetimes"] = (dt.nunique(), "int")
    a["d1_distinct_dates"] = (dt.dt.date.nunique(), "int")
    a["d1_distinct_times"] = (dt.dt.time.nunique(), "int")
    a["d1_first_order_date"] = (dt.min().date().isoformat(), "text")
    a["d1_last_order_date"] = (dt.max().date().isoformat(), "text")

    # products
    p = pd.read_csv(RAW / "products.csv", dtype=str, keep_default_na=False)
    a["d1_products"] = (len(p), "int")
    a["d1_categories_raw"] = (p["Category"].nunique(), "int")
    a["d1_categories_trimmed"] = (p["Category"].str.strip().nunique(), "int")
    price = p["List Price"].str.replace("$", "", regex=False).astype(float)
    a["d1_avg_list_price"] = (price.mean(), "money2")
    a["d1_max_list_price"] = (price.max(), "money2")

    # members
    m, steps = _members_pipeline()
    a["d1_members_raw"] = (steps["raw"], "int")
    a["d1_members_after_exact"] = (steps["after_exact_dupes"], "int")
    a["d1_members_exact_dupes"] = (steps["raw"] - steps["after_exact_dupes"], "int")
    a["d1_members_final"] = (steps["after_keep_latest"], "int")
    a["d1_members_stale"] = (steps["after_exact_dupes"] - steps["after_keep_latest"], "int")
    raw_tiers = pd.read_csv(RAW / "loyalty_members.csv", dtype=str, keep_default_na=False)["Tier"]
    a["d1_tier_variants_raw"] = (raw_tiers.nunique(), "int")
    for t in ("Bean", "Gold", "Reserve"):
        a[f"d1_tier_{t.lower()}"] = ((m["Tier"] == t).sum(), "int")
    a["d1_optin_pct"] = (m["EmailOptIn"].mean(), "pct1")
    a["d1_members_blank_birthyear"] = ((m["Birth Year"] == "").sum(), "int")
    a["d1_join_example"] = ("13/03/2024 = 13 March 2024", "text")
    # Lab 1.2, Part C: a member listed twice (after exact de-dupe), with a stale @example.net row
    dd = pd.read_csv(RAW / "loyalty_members.csv", dtype=str, keep_default_na=False).drop_duplicates()
    counts = dd["Member ID"].value_counts()
    stale_net = set(dd.loc[dd["Email"].str.endswith("@example.net"), "Member ID"])
    a["d1_dupe_example"] = (min(i for i in counts[counts > 1].index if i in stale_net), "text")

    # budget
    b = pd.read_csv(RAW / "budget_wide.csv", dtype=str, keep_default_na=False)
    month_cols = [c for c in b.columns if c[:2] == "20"]
    a["d1_budget_rows_raw"] = (len(b), "int")
    a["d1_budget_month_cols"] = (len(month_cols), "int")
    body = b[~b["StoreID"].str.startswith("Notes")]
    long = body.melt(id_vars=["StoreID", "Category"], value_vars=month_cols, var_name="Month", value_name="Amt")
    long = long[long["Amt"] != ""]
    a["d1_budget_rows_long"] = (len(long), "int")
    a["d1_budget_total"] = (long["Amt"].astype(float).sum(), "money")
    a["d1_budget_grid_cells"] = (len(body) * len(month_cols), "int")

    # weather
    w = pd.read_csv(RAW / "weather.csv", dtype=str, keep_default_na=False)
    a["d1_weather_rows"] = (len(w), "int")
    a["d1_weather_expected"] = (8 * 912, "int")
    a["d1_weather_gaps"] = (8 * 912 - len(w), "int")
    a["d1_weather_trace"] = ((w["PrecipIn"] == "T").sum(), "int")
    a["d1_weather_cities"] = (w["City"].nunique(), "int")
    return a


def tests(con):
    t = []
    good = [f for f in _folder() if f.suffix == ".csv" and "Copy" not in f.name]
    rows = _combine(good)
    clean = pd.read_csv(CLEAN / "sales.csv", dtype=str, keep_default_na=False)
    t.append(("Lab 1.1: filtered folder combine == clean sales row count", len(rows) == len(clean),
              f"{len(rows)} vs {len(clean)}"))
    dt = pd.to_datetime(rows["OrderDateTime"])
    same = (dt.dt.strftime("%Y-%m-%d").values == clean["OrderDate"].values).all() and \
           (dt.dt.strftime("%H:%M:%S").values == clean["OrderTime"].values).all()
    t.append(("Lab 1.1: splitting OrderDateTime reproduces OrderDate + OrderTime", bool(same), ""))
    guest_ok = ((rows["MemberID"].replace("", "GUEST")).values == clean["MemberID"].values).all()
    t.append(("Lab 1.1: replacing blank MemberID with GUEST reproduces clean MemberID", bool(guest_ok), ""))

    m, steps = _members_pipeline()
    cm = pd.read_csv(CLEAN / "members.csv", dtype=str, keep_default_na=False)
    cm = cm[cm["MemberID"] != "GUEST"]
    t.append(("Lab 1.2: keep-latest dedupe yields one row per member", m["Member ID"].is_unique,
              f"{len(m)} rows, {m['Member ID'].nunique()} unique"))
    mm = m.set_index("Member ID").sort_index()
    cm = cm.set_index("MemberID").sort_index()
    t.append(("Lab 1.2: cleaned members match clean file (ids)", list(mm.index) == list(cm.index), ""))
    t.append(("Lab 1.2: cleaned tiers match clean file", (mm["Tier"].values == cm["Tier"].values).all(), ""))
    t.append(("Lab 1.2: cleaned emails (newest record) match clean file",
              (mm["Email"].values == cm["Email"].values).all(), ""))
    t.append(("Lab 1.2: proper-cased names match clean file",
              (mm["FirstName"].values == cm["FirstName"].values).all() and
              (mm["LastName"].values == cm["LastName"].values).all(), ""))
    t.append(("Lab 1.2: en-GB JoinDate parse matches clean file",
              ([d.isoformat() for d in mm["JoinDate"]] == list(cm["JoinDate"].values)), ""))
    t.append(("Lab 1.2: opt-in mapping matches clean file",
              (mm["EmailOptIn"].map({True: "TRUE", False: "FALSE"}).values == cm["EmailOptIn"].values).all(), ""))

    b = pd.read_csv(RAW / "budget_wide.csv", dtype=str, keep_default_na=False)
    month_cols = [c for c in b.columns if c[:2] == "20"]
    body = b[~b["StoreID"].str.startswith("Notes")]
    long = body.melt(id_vars=["StoreID", "Category"], value_vars=month_cols, var_name="Month", value_name="Amt")
    long = long[long["Amt"] != ""]
    cb = pd.read_csv(CLEAN / "budget.csv", dtype=str)
    t.append(("Lab 1.3: unpivoted budget row count == clean budget", len(long) == len(cb), f"{len(long)} vs {len(cb)}"))
    t.append(("Lab 1.3: unpivoted budget total == clean budget total",
              abs(long["Amt"].astype(float).sum() - cb["BudgetAmount"].astype(float).sum()) < 0.5, ""))
    # the Total column really is the row total (so removing it loses nothing)
    tot_ok = all(abs(sum(float(x) for x in r[month_cols] if x) - float(r["Total"])) < 0.5 for _, r in body.iterrows())
    t.append(("Lab 1.3: budget Total column equals the sum of month columns", tot_ok, ""))

    # model-level referential integrity (Day 2 depends on it)
    t.append(("Every sales ProductID exists in Products", one(con, "select count(*) from sales where ProductID not in (select ProductID from products)") == 0, ""))
    t.append(("Every sales StoreID exists in Stores", one(con, "select count(*) from sales where StoreID not in (select StoreID from stores)") == 0, ""))
    t.append(("Every sales MemberID exists in Members (incl. GUEST)", one(con, "select count(*) from sales where MemberID not in (select MemberID from members)") == 0, ""))
    t.append(("No order is placed before the member joined", one(con, """
        select count(*) from sales s join members m using (MemberID)
        where m.MemberID <> 'GUEST' and s.OrderDate < m.JoinDate""") == 0, ""))
    t.append(("No sales at a store before it opened or after it closed", one(con, """
        select count(*) from sales s join stores st using (StoreID)
        where s.OrderDate < st.OpenDate or (st.CloseDate is not null and s.OrderDate > st.CloseDate)""") == 0, ""))
    t.append(("Seasonal products only sell in season", one(con, """
        select count(*) from sales s join products p using (ProductID)
        where p.SeasonMonths is not null and p.SeasonMonths <> ''
          and not list_contains(string_split(p.SeasonMonths, '/'), month(s.OrderDate)::VARCHAR)""") == 0, ""))
    t.append(("Every order date falls inside the Date table", one(con, "select count(*) from sales where OrderDate not in (select Date from dates)") == 0, ""))
    t.append(("Ship dates reach past 30 Jun 2026 (Date table must run to 31 Dec 2026)",
              one(con, "select max(ShipDate) from sales") > __import__('datetime').date(2026, 6, 30), ""))
    return t
