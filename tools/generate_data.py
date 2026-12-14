"""
Bean Counter Coffee Co. - synthetic dataset generator.

Everything here is fictional. The generator is deterministic (fixed seed), so every
number quoted in the course can be recomputed by tools/validate.py.

Outputs
  data/raw/    the "as delivered" files students clean in Power Query (Day 1)
  data/clean/  the cleaned star-schema files (catch-up path, SQL load, validation)

Run:  .venv/bin/python tools/generate_data.py
"""
from __future__ import annotations

import csv
import math
import shutil
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np

SEED = 20261213
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
CLEAN = ROOT / "data" / "clean"
START = date(2024, 1, 1)
END = date(2026, 6, 30)          # FY26 closes on 30 June 2026
PRICE_CHANGE = date(2025, 1, 1)  # menu price increase

rng = np.random.default_rng(SEED)

# --------------------------------------------------------------------------- stores
# StoreID, StoreName, City, State, Region, StoreType, OpenDate, CloseDate, SqFt, Lat, Lon, base tickets/day
STORES = [
    ("S01", "Capitol Hill", "Seattle", "WA", "Northwest", "Flagship", "2019-03-02", "", 2400, 47.6237, -122.3190, 30),
    ("S02", "Ballard", "Seattle", "WA", "Northwest", "Neighborhood", "2020-06-13", "", 1500, 47.6687, -122.3847, 21),
    ("S03", "Pearl District", "Portland", "OR", "Northwest", "Neighborhood", "2021-04-10", "", 1600, 45.5290, -122.6840, 20),
    ("S04", "Alberta Arts", "Portland", "OR", "Northwest", "Neighborhood", "2022-08-20", "", 1300, 45.5590, -122.6440, 15),
    ("S05", "LoDo", "Denver", "CO", "Mountain", "Flagship", "2021-09-18", "", 2200, 39.7530, -104.9990, 25),
    ("S06", "Highlands", "Denver", "CO", "Mountain", "Neighborhood", "2023-02-11", "", 1400, 39.7610, -105.0110, 15),
    ("S07", "Pearl Street", "Boulder", "CO", "Mountain", "Neighborhood", "2022-05-07", "", 1500, 40.0180, -105.2790, 17),
    ("S08", "South Congress", "Austin", "TX", "South", "Flagship", "2022-03-12", "", 2300, 30.2500, -97.7490, 25),
    ("S09", "East Sixth", "Austin", "TX", "South", "Neighborhood", "2023-06-03", "", 1200, 30.2640, -97.7300, 15),
    ("S10", "Deep Ellum", "Dallas", "TX", "South", "Neighborhood", "2024-09-14", "", 1700, 32.7840, -96.7830, 19),
    ("S11", "Wicker Park", "Chicago", "IL", "Midwest", "Neighborhood", "2022-10-01", "", 1600, 41.9090, -87.6770, 19),
    ("S12", "The Loop Kiosk", "Chicago", "IL", "Midwest", "Kiosk", "2023-04-15", "2025-10-31", 400, 41.8820, -87.6290, 13),
    ("S13", "North Loop", "Minneapolis", "MN", "Midwest", "Neighborhood", "2025-04-05", "", 1500, 44.9890, -93.2770, 17),
    ("S14", "Bean Club Online", "Seattle", "WA", "Online", "Online", "2020-11-01", "", 0, None, None, 9),
]
STORE_IDX = {s[0]: i for i, s in enumerate(STORES)}

REGION_MANAGERS = [
    ("Northwest", "Avery Lindqvist", "avery.lindqvist@beancounter.example"),
    ("Mountain", "Mateo Reyes", "mateo.reyes@beancounter.example"),
    ("South", "Priya Raman", "priya.raman@beancounter.example"),
    ("Midwest", "Jordan Okafor", "jordan.okafor@beancounter.example"),
    ("Online", "Sam Whitfield", "sam.whitfield@beancounter.example"),
]

# --------------------------------------------------------------------------- weather normals
# city: (state, Jan mean high F, Jul mean high F, diurnal range F, wet-season rain prob, dry-season rain prob, wet season peaks in winter?)
CITIES = {
    "Seattle": ("WA", 48, 79, 12, 0.62, 0.12, True),
    "Portland": ("OR", 47, 82, 14, 0.60, 0.10, True),
    "Denver": ("CO", 45, 90, 28, 0.18, 0.25, False),
    "Boulder": ("CO", 46, 88, 27, 0.19, 0.27, False),
    "Austin": ("TX", 62, 97, 20, 0.22, 0.20, False),
    "Dallas": ("TX", 57, 96, 20, 0.24, 0.20, False),
    "Chicago": ("IL", 32, 84, 15, 0.33, 0.32, False),
    "Minneapolis": ("MN", 23, 83, 16, 0.27, 0.33, False),
}

# --------------------------------------------------------------------------- products
# ProductID, ProductName, Category, Subcategory, Temperature, Season(months or ""), LaunchDate, UnitCost, ListPrice2024, popularity
PRODUCTS = [
    ("P101", "Espresso", "Espresso Bar", "Classic Espresso", "Hot", "", "", 0.55, 3.25, 3),
    ("P102", "Americano", "Espresso Bar", "Classic Espresso", "Hot", "", "", 0.60, 3.75, 8),
    ("P103", "Cappuccino", "Espresso Bar", "Milk Drinks", "Hot", "", "", 0.95, 4.75, 8),
    ("P104", "Latte", "Espresso Bar", "Milk Drinks", "Hot", "", "", 1.05, 5.00, 14),
    ("P105", "Flat White", "Espresso Bar", "Milk Drinks", "Hot", "", "", 1.00, 5.00, 6),
    ("P106", "Cortado", "Espresso Bar", "Milk Drinks", "Hot", "", "", 0.85, 4.25, 4),
    ("P107", "Mocha", "Espresso Bar", "Milk Drinks", "Hot", "", "", 1.25, 5.50, 6),
    ("P108", "Oat Milk Latte", "Espresso Bar", "Milk Drinks", "Hot", "", "", 1.35, 5.75, 8),
    ("P109", "Iced Latte", "Espresso Bar", "Iced Espresso", "Iced", "", "", 1.10, 5.25, 12),
    ("P110", "Iced Americano", "Espresso Bar", "Iced Espresso", "Iced", "", "", 0.65, 4.00, 6),
    ("P111", "Iced Mocha", "Espresso Bar", "Iced Espresso", "Iced", "", "", 1.30, 5.75, 5),
    ("P112", "Shaken Espresso", "Espresso Bar", "Iced Espresso", "Iced", "", "2024-06-01", 1.15, 5.50, 7),
    ("P113", "Maple Pecan Latte", "Espresso Bar", "Seasonal", "Hot", "9,10,11", "", 1.45, 6.25, 14),
    ("P114", "Peppermint Mocha", "Espresso Bar", "Seasonal", "Hot", "11,12", "", 1.45, 6.25, 14),
    ("P115", "Lavender Honey Latte", "Espresso Bar", "Seasonal", "Iced", "3,4,5", "", 1.40, 6.00, 10),
    ("P201", "Drip Coffee", "Brewed & Tea", "Brewed Coffee", "Hot", "", "", 0.35, 2.95, 14),
    ("P202", "Pour Over", "Brewed & Tea", "Brewed Coffee", "Hot", "", "", 0.80, 4.50, 4),
    ("P203", "Cold Brew", "Brewed & Tea", "Cold Coffee", "Iced", "", "", 0.70, 4.75, 10),
    ("P204", "Nitro Cold Brew", "Brewed & Tea", "Cold Coffee", "Iced", "", "", 0.90, 5.25, 5),
    ("P205", "Chai Latte", "Brewed & Tea", "Tea", "Hot", "", "", 0.95, 4.95, 7),
    ("P206", "Matcha Latte", "Brewed & Tea", "Tea", "Hot", "", "", 1.30, 5.50, 5),
    ("P207", "Iced Tea", "Brewed & Tea", "Tea", "Iced", "", "", 0.40, 3.50, 6),
    ("P208", "Hot Tea", "Brewed & Tea", "Tea", "Hot", "", "", 0.35, 3.00, 4),
    ("P301", "Butter Croissant", "Bakery", "Pastry", "N/A", "", "", 0.90, 3.75, 10),
    ("P302", "Almond Croissant", "Bakery", "Pastry", "N/A", "", "", 1.20, 4.50, 7),
    ("P303", "Blueberry Muffin", "Bakery", "Pastry", "N/A", "", "", 0.80, 3.50, 7),
    ("P304", "Cinnamon Roll", "Bakery", "Pastry", "N/A", "", "", 1.00, 4.25, 5),
    ("P305", "Banana Bread", "Bakery", "Loaf & Bars", "N/A", "", "", 0.70, 3.75, 5),
    ("P306", "Gluten-Free Brownie", "Bakery", "Loaf & Bars", "N/A", "", "", 0.95, 4.00, 3),
    ("P307", "Breakfast Sandwich", "Bakery", "Savory", "N/A", "", "", 2.10, 7.50, 9),
    ("P308", "Avocado Toast", "Bakery", "Savory", "N/A", "", "2025-03-01", 2.40, 8.50, 6),
    ("P401", "House Blend 12oz", "Whole Bean", "Blends", "N/A", "", "", 5.20, 15.00, 10),
    ("P402", "Espresso Roast 12oz", "Whole Bean", "Blends", "N/A", "", "", 5.40, 16.00, 7),
    ("P403", "Decaf Blend 12oz", "Whole Bean", "Blends", "N/A", "", "", 5.60, 16.00, 3),
    ("P404", "Ethiopia Yirgacheffe 12oz", "Whole Bean", "Single Origin", "N/A", "", "", 7.10, 19.50, 5),
    ("P405", "Colombia Huila 12oz", "Whole Bean", "Single Origin", "N/A", "", "", 6.60, 18.50, 5),
    ("P406", "Holiday Blend 12oz", "Whole Bean", "Seasonal", "N/A", "11,12", "", 6.00, 17.50, 12),
    ("P501", "Ceramic Mug", "Merch", "Drinkware", "N/A", "", "", 4.50, 16.00, 6),
    ("P502", "Travel Tumbler", "Merch", "Drinkware", "N/A", "", "", 8.00, 28.00, 5),
    ("P503", "Pour Over Kit", "Merch", "Brewing Gear", "N/A", "", "", 12.00, 38.00, 3),
    ("P504", "Canvas Tote", "Merch", "Apparel & Bags", "N/A", "", "", 3.50, 18.00, 3),
    ("P505", "Gift Box Sampler", "Merch", "Gifts", "N/A", "", "", 14.00, 42.00, 2),
]
CATEGORIES = ["Espresso Bar", "Brewed & Tea", "Bakery", "Whole Bean", "Merch"]


def round_to(x: float, step: float) -> float:
    return round(round(x / step) * step, 2)


def price_2025(p) -> float:
    cat, base = p[2], p[8]
    if cat == "Whole Bean":
        return round_to(base * 1.08, 0.50)
    if cat == "Merch":
        return base
    return round_to(base * 1.06, 0.05)


PRICE = {p[0]: (p[8], price_2025(p)) for p in PRODUCTS}

# --------------------------------------------------------------------------- names (fictional members)
FIRST = """Olivia Liam Emma Noah Ava Elijah Sophia James Isabella Lucas Mia Mateo Amelia Ethan Harper Levi Evelyn
Aiden Abigail Daniel Emily Henry Ella Jackson Luna Sebastian Camila Jack Gianna Owen Aria Samuel Scarlett Wyatt
Chloe Leo Penelope Julian Layla Ezra Riley Gabriel Zoey Isaac Nora Lincoln Lily Anthony Eleanor Hudson Hannah
Dylan Lillian Thomas Addison Charles Aubrey Christopher Ellie Jaxon Stella Maverick Natalie Josiah Zoe Isaiah
Leah Andrew Hazel Elias Violet Joshua Aurora Nathan Savannah Caleb Audrey Ryan Brooklyn Adrian Bella Miles Claire
Eli Skylar Nolan Lucy Christian Paisley Aaron Everly Cameron Anna Ezekiel Caroline Colton Nova Luca Genesis Landon
Emilia Hunter Kennedy Jonathan Maya Santiago Willow Axel Kinsley Easton Naomi Cooper Aaliyah Jeremiah Elena Angel
Sarah Roman Ariana Connor Allison Jameson Gabriella Robert Alice Greyson Madelyn Jordan Cora Ian Ruby Carter Eva
Priya Arjun Wei Mei Hiroshi Yuki Fatima Omar Aisha Kwame Amara Chidi Zainab Diego Lucia Rafael Sofia Ana Marco
Ingrid Lars Astrid Tomas Freya Mohammed Leila Ravi Anika Tariq Nia Kofi Mariana Joaquin Valentina""".split()
LAST = """Smith Johnson Williams Brown Jones Garcia Miller Davis Rodriguez Martinez Hernandez Lopez Gonzalez Wilson
Anderson Thomas Taylor Moore Jackson Martin Lee Perez Thompson White Harris Sanchez Clark Ramirez Lewis Robinson
Walker Young Allen King Wright Scott Torres Nguyen Hill Flores Green Adams Nelson Baker Hall Rivera Campbell
Mitchell Carter Roberts Gomez Phillips Evans Turner Diaz Parker Cruz Edwards Collins Reyes Stewart Morris Morales
Murphy Cook Rogers Gutierrez Ortiz Morgan Cooper Peterson Bailey Reed Kelly Howard Ramos Kim Cox Ward Richardson
Watson Brooks Chavez Wood James Bennett Gray Mendoza Ruiz Hughes Price Alvarez Castillo Sanders Patel Myers Long
Ross Foster Jimenez Powell Jenkins Perry Russell Sullivan Bell Coleman Butler Henderson Barnes Gonzales Fisher
Vasquez Simmons Romero Jordan Patterson Alexander Hamilton Graham Reynolds Griffin Wallace Moreno West Cole Hayes
Bryant Herrera Gibson Ellis Tran Medina Aguilar Stevens Murray Ford Castro Marshall Owens Harrison Fernandez
Woods Washington Kennedy Wells Vargas Henry Chen Freeman Webb Tucker Guzman Burns Crawford Olson Simpson
Porter Hunter Gordon Mendez Silva Shaw Snyder Mason Dixon Munoz Hunt Hicks Holmes Palmer Wagner Black Robertson
Boyd Rose Stone Salazar Fox Warren Mills Meyer Rice Schmidt Garza Daniels Ferguson Nichols Stephens Soto Weaver
Ryan Gardner Payne Grant Dunn Kelley Spencer Hawkins Arnold Pierce Vazquez Hansen Peters Santos Hart Bradley
Knight Elliott Cunningham Duncan Armstrong Hudson Carroll Lane Riley Andrews Alvarado Ray Delgado Berry Perkins
Hoffman Johnston Matthews Pena Richards Contreras Willis Carpenter Lawrence Sandoval Okafor Lindqvist Nakamura
Haddad Mensah Kowalski Novak Ivanova Rossi Bianchi Dubois Muller Jansen Larsen Nilsson Park Choi Singh Kaur""".split()


def daterange(a: date, b: date):
    d = a
    while d <= b:
        yield d
        d += timedelta(days=1)


def thanksgiving(y: int) -> date:
    d = date(y, 11, 1)
    while d.weekday() != 3:
        d += timedelta(days=1)
    return d + timedelta(days=21)


CLOSED_DAYS = {thanksgiving(2024), thanksgiving(2025), date(2024, 12, 25), date(2025, 12, 25)}


def iso(d: date | None) -> str:
    return d.isoformat() if d else ""


# =========================================================================== weather
def make_weather():
    rows = []
    for city, (st, jan, jul, rngF, wet_p, dry_p, winter_wet) in CITIES.items():
        mid, amp = (jan + jul) / 2, (jul - jan) / 2
        anomaly = 0.0
        for d in daterange(START, END):
            doy = d.timetuple().tm_yday
            seasonal = mid + amp * math.cos(2 * math.pi * (doy - 201) / 365.25)
            anomaly = 0.7 * anomaly + rng.normal(0, 4.2)
            high = round(seasonal + anomaly)
            low = round(high - rngF - rng.normal(0, 3))
            winterness = (math.cos(2 * math.pi * (doy - 15) / 365.25) + 1) / 2  # 1 in mid-Jan
            p_rain = (dry_p + (wet_p - dry_p) * winterness) if winter_wet else (wet_p + (dry_p - wet_p) * winterness)
            precip = 0.0
            if rng.random() < p_rain:
                precip = round(float(rng.exponential(0.22)), 2)
            rows.append([d, city, st, high, low, precip])
    return rows


# =========================================================================== members
def make_members():
    n = 5000
    store_ids = [s[0] for s in STORES]
    weights = np.array([s[11] for s in STORES], dtype=float)
    weights[STORE_IDX["S14"]] *= 1.6
    weights /= weights.sum()
    used_emails = set()
    members = []
    for i in range(n):
        sid = store_ids[rng.choice(len(store_ids), p=weights)]
        s = STORES[STORE_IDX[sid]]
        open_d = date.fromisoformat(s[6])
        earliest = max(open_d, date(2020, 1, 1))
        if rng.random() < 0.32 and earliest < START:
            jd = earliest + timedelta(days=int(rng.integers(0, (START - earliest).days)))
        else:
            lo = max(earliest, START)
            span = (END - lo).days
            # skew toward later dates: loyalty programme growing
            jd = lo + timedelta(days=int(span * (rng.random() ** 0.8)))
        fn = FIRST[int(rng.integers(len(FIRST)))]
        ln = LAST[int(rng.integers(len(LAST)))]
        base = f"{fn}.{ln}".lower()
        k = int(rng.integers(1, 999))
        while f"{base}{k}" in used_emails:
            k += 1
        used_emails.add(f"{base}{k}")
        email = f"{base}{k}@example.com"
        by = int(rng.integers(1952, 2007)) if rng.random() > 0.06 else None
        r = rng.random()
        tier = "Bean" if r < 0.70 else ("Gold" if r < 0.93 else "Reserve")
        if sid == "S14":
            city = list(CITIES)[int(rng.integers(len(CITIES)))]
            state = CITIES[city][0]
        else:
            city, state = s[2], s[3]
        optin = bool(rng.random() < 0.58)
        upd = datetime.combine(jd, datetime.min.time()) + timedelta(
            days=int(rng.integers(0, max(1, (END - jd).days))), minutes=int(rng.integers(0, 1440)))
        members.append(dict(MemberID=f"M{10001 + i}", FirstName=fn, LastName=ln, Email=email, JoinDate=jd,
                            BirthYear=by, Tier=tier, HomeStoreID=sid, City=city, State=state,
                            EmailOptIn=optin, LastUpdated=upd))
    members.sort(key=lambda m: m["JoinDate"])
    for i, m in enumerate(members):           # IDs ascend with join date, like a real system
        m["MemberID"] = f"M{10001 + i}"
    return members


# =========================================================================== sales
DOW = {0: 0.95, 1: 0.93, 2: 0.95, 3: 0.98, 4: 1.08, 5: 1.18, 6: 1.05}
DOW_KIOSK = {0: 1.15, 1: 1.15, 2: 1.15, 3: 1.15, 4: 1.10, 5: 0.35, 6: 0.25}

PROD = {p[0]: p for p in PRODUCTS}


def available(pid: str, d: date) -> bool:
    p = PROD[pid]
    if p[6] and d < date.fromisoformat(p[6]):
        return False
    if p[5]:
        return d.month in [int(x) for x in p[5].split(",")]
    return True


def make_sales(members, weather_lookup):
    # member pools by home store, ordered by join date
    pools = defaultdict(list)
    for m in members:
        pools[m["HomeStoreID"]].append(m)
    all_members = members
    join_ord = np.array([m["JoinDate"].toordinal() for m in all_members])
    pool_ord = {k: np.array([m["JoinDate"].toordinal() for m in v]) for k, v in pools.items()}
    tier_disc = {"Bean": 0.0, "Gold": 0.05, "Reserve": 0.10}

    by_cat = defaultdict(list)
    for p in PRODUCTS:
        by_cat[p[2]].append(p[0])

    tickets = []  # (datetime, sid, channel, member_id, tier)
    for d in daterange(START, END):
        t_years = (d - START).days / 365.25
        growth = 1 + 0.09 * t_years
        month_f = {1: 0.92, 2: 0.94, 3: 0.99, 4: 1.0, 5: 1.02, 6: 1.01, 7: 0.98, 8: 0.98, 9: 1.02,
                   10: 1.03, 11: 1.05, 12: 1.10}[d.month]
        if date(2025, 1, 1) <= d <= date(2025, 2, 28):
            growth *= 0.96   # traffic dip after the price increase
        mobile_share = 0.15 + 0.17 * min(1.0, (d - START).days / (END - START).days)
        for s in STORES:
            sid, stype = s[0], s[5]
            open_d = date.fromisoformat(s[6])
            close_d = date.fromisoformat(s[7]) if s[7] else None
            if d < open_d or (close_d and d > close_d):
                continue
            if stype != "Online" and d in CLOSED_DAYS:
                continue
            ramp = 1.0
            age = (d - open_d).days
            if age < 75:
                ramp = 0.55 + 0.45 * age / 75
            dow = (DOW_KIOSK if stype == "Kiosk" else DOW)[d.weekday()]
            if stype == "Online":
                dow = 1.0
                month_f2 = {11: 1.6, 12: 2.1}.get(d.month, 1.0)
            else:
                month_f2 = month_f
            lam = s[11] * dow * month_f2 * growth * ramp
            n = int(rng.poisson(lam))
            for _ in range(n):
                if stype == "Online":
                    sec = int(rng.integers(0, 86400))
                    channel = "Online"
                else:
                    lo, hi = (6.5, 15.0) if stype == "Kiosk" else (6.0, 19.0)
                    h = -1.0
                    while not (lo <= h < hi):        # resample (no pile-up at opening time)
                        r = rng.random()
                        if r < 0.5:
                            h = rng.normal(8.1, 1.0)
                        elif r < 0.75:
                            h = rng.normal(12.3, 1.1)
                        else:
                            h = rng.normal(15.4, 1.3)
                    sec = int(h * 3600)
                    channel = "Mobile Order" if rng.random() < mobile_share else "In-Store"
                ts = datetime.combine(d, datetime.min.time()) + timedelta(seconds=sec)
                p_member = {"Online": 1.0, "Mobile Order": 0.95, "In-Store": 0.45}[channel]
                mid, tier = "", ""
                if rng.random() < p_member:
                    dord = d.toordinal()
                    if sid in pool_ord and rng.random() < 0.85:
                        k = int(np.searchsorted(pool_ord[sid], dord, side="right"))
                        if k > 0:
                            m = pools[sid][int(rng.integers(0, k))]
                            mid, tier = m["MemberID"], m["Tier"]
                    if not mid:
                        k = int(np.searchsorted(join_ord, dord, side="right"))
                        if k > 0:
                            m = all_members[int(rng.integers(0, k))]
                            mid, tier = m["MemberID"], m["Tier"]
                tickets.append((ts, sid, channel, mid, tier))
    tickets.sort(key=lambda t: t[0])

    lines = []
    for i, (ts, sid, channel, mid, tier) in enumerate(tickets):
        oid = f"BC{10000001 + i}"
        d = ts.date()
        city = STORES[STORE_IDX[sid]][2]
        temp = weather_lookup.get((d, city), 65)
        p_iced = 0.12 + 0.68 / (1 + math.exp(-(temp - 74) / 6.5))
        if channel == "Online":
            n_lines = int(rng.choice([1, 2, 3], p=[0.62, 0.28, 0.10]))
        else:
            n_lines = int(rng.choice([1, 2, 3, 4], p=[0.58, 0.31, 0.09, 0.02]))
        chosen = set()
        for ln in range(1, n_lines + 1):
            if channel == "Online":
                cat_p = {"Whole Bean": 0.74, "Merch": 0.26}
                if d.month in (11, 12):
                    cat_p = {"Whole Bean": 0.62, "Merch": 0.38}
            elif ln == 1:
                cat_p = {"Espresso Bar": 0.62, "Brewed & Tea": 0.31, "Bakery": 0.05, "Whole Bean": 0.015, "Merch": 0.005}
            else:
                cat_p = {"Espresso Bar": 0.24, "Brewed & Tea": 0.15, "Bakery": 0.52, "Whole Bean": 0.055, "Merch": 0.035}
                if d.month in (11, 12):
                    cat_p = {"Espresso Bar": 0.23, "Brewed & Tea": 0.13, "Bakery": 0.46, "Whole Bean": 0.11, "Merch": 0.07}
            cats = list(cat_p)
            cat = cats[int(rng.choice(len(cats), p=np.array(list(cat_p.values())) / sum(cat_p.values())))]
            cands = [pid for pid in by_cat[cat] if available(pid, d) and pid not in chosen]
            if not cands:
                continue
            w = []
            for pid in cands:
                p = PROD[pid]
                wt = p[9]
                if p[4] == "Iced":
                    wt *= p_iced * 2
                elif p[4] == "Hot":
                    wt *= (1 - p_iced) * 2
                if pid == "P108":            # oat milk keeps growing
                    wt *= 0.7 + 0.6 * (d - START).days / (END - START).days
                if pid == "P308" and d < date(2025, 5, 1):
                    wt *= 0.6
                w.append(wt)
            w = np.array(w) / sum(w)
            pid = cands[int(rng.choice(len(cands), p=w))]
            chosen.add(pid)
            cat = PROD[pid][2]
            q = 1
            r = rng.random()
            if cat == "Bakery" and r < 0.14:
                q = 2
            elif cat in ("Espresso Bar", "Brewed & Tea") and r < 0.07:
                q = 2
            elif cat == "Whole Bean" and r < 0.12:
                q = 2
            if r < 0.006:
                q = 3
            price = PRICE[pid][1] if d >= PRICE_CHANGE else PRICE[pid][0]
            disc = 0.0
            if mid:
                disc = round(q * price * tier_disc[tier], 2)
                if cat in ("Espresso Bar", "Brewed & Tea") and rng.random() < 0.03:
                    disc = round(price, 2)  # loyalty reward: one free drink
            ship = ""
            if channel == "Online":
                ship = iso(d + timedelta(days=int(rng.choice([1, 2, 3, 4], p=[0.4, 0.35, 0.2, 0.05]))))
            lines.append([oid, ln, ts, sid, channel, mid, pid, q, f"{price:.2f}", f"{disc:.2f}", ship])
    return lines


# =========================================================================== writers
def wcsv(path: Path, header, rows, delimiter=","):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=delimiter)
        w.writerow(header)
        w.writerows(rows)


def main():
    for p in (RAW, CLEAN):
        if p.exists():
            shutil.rmtree(p)
        p.mkdir(parents=True)

    # ---- weather
    weather = make_weather()
    wlookup = {(r[0], r[1]): r[3] for r in weather}

    # ---- members
    members = make_members()

    # ---- sales
    lines = make_sales(members, wlookup)

    # ================= CLEAN files
    wcsv(CLEAN / "stores.csv",
         ["StoreID", "StoreName", "City", "State", "Region", "StoreType", "OpenDate", "CloseDate", "SquareFeet",
          "Latitude", "Longitude"],
         [[s[0], s[1], s[2], s[3], s[4], s[5], s[6], s[7], s[8] or "", s[9] if s[9] is not None else "",
           s[10] if s[10] is not None else ""] for s in STORES])
    wcsv(CLEAN / "region_managers.csv", ["Region", "ManagerName", "ManagerEmail"], REGION_MANAGERS)
    wcsv(CLEAN / "products.csv",
         ["ProductID", "ProductName", "Category", "Subcategory", "Temperature", "IsSeasonal", "SeasonMonths",
          "LaunchDate", "UnitCost", "ListPrice"],
         [[p[0], p[1], p[2], p[3], p[4], "Yes" if p[5] else "No", p[5].replace(",", "/"), p[6], f"{p[7]:.2f}",
           f"{PRICE[p[0]][1]:.2f}"] for p in PRODUCTS])
    wcsv(CLEAN / "members.csv",
         ["MemberID", "FirstName", "LastName", "Email", "JoinDate", "BirthYear", "Tier", "HomeStoreID", "City",
          "State", "EmailOptIn"],
         [[m["MemberID"], m["FirstName"], m["LastName"], m["Email"], iso(m["JoinDate"]),
           m["BirthYear"] or "", m["Tier"], m["HomeStoreID"], m["City"], m["State"],
           "TRUE" if m["EmailOptIn"] else "FALSE"] for m in members]
         + [["GUEST", "Guest", "Customer", "", "", "", "Guest", "", "", "", "FALSE"]])
    wcsv(CLEAN / "sales.csv",
         ["OrderID", "OrderLine", "OrderDate", "OrderTime", "StoreID", "Channel", "MemberID", "ProductID",
          "Quantity", "UnitPrice", "DiscountAmount", "ShipDate"],
         [[l[0], l[1], l[2].date().isoformat(), l[2].strftime("%H:%M:%S"), l[3], l[4], l[5] or "GUEST", l[6],
           l[7], l[8], l[9], l[10]] for l in lines])

    # ---- budget (monthly x store x category) from actuals with planning error
    actual = defaultdict(float)
    for l in lines:
        d = l[2].date()
        key = (l[3], PROD[l[6]][2], date(d.year, d.month, 1))
        actual[key] += l[7] * float(l[8]) - float(l[9])
    months = []
    m = START
    while m <= END:
        months.append(m)
        m = date(m.year + (m.month == 12), m.month % 12 + 1, 1)
    budget_rows = []
    for s in STORES:
        sid = s[0]
        cats = ["Whole Bean", "Merch"] if s[5] == "Online" else CATEGORIES
        open_d = date.fromisoformat(s[6])
        bias = rng.normal(1.03, 0.04)
        for cat in cats:
            for mo in months:
                if mo < date(open_d.year, open_d.month, 1):
                    continue
                if sid == "S12" and mo > date(2025, 12, 1):
                    continue  # finance planned the kiosk through Dec 2025 only
                base = actual.get((sid, cat, mo), 0.0)
                if base == 0.0 and sid == "S12":
                    # kiosk closed 31 Oct 2025 but finance still budgeted Nov/Dec
                    prev = actual.get((sid, cat, date(2025, 10, 1)), 0.0)
                    base = prev
                if base == 0.0:
                    continue
                amt = round_to(base * bias * rng.normal(1.0, 0.06), 100)
                budget_rows.append([sid, cat, mo, amt])
    wcsv(CLEAN / "budget.csv", ["StoreID", "Category", "MonthStart", "BudgetAmount"],
         [[r[0], r[1], iso(r[2]), f"{r[3]:.0f}"] for r in budget_rows])

    # ================= RAW files (deliberately messy)
    # 1) sales: one CSV per month, combined datetime, blank MemberID for guests
    sales_dir = RAW / "sales"
    by_month = defaultdict(list)
    for l in lines:
        by_month[(l[2].year, l[2].month)].append(
            [l[0], l[1], l[2].strftime("%Y-%m-%d %H:%M:%S"), l[3], l[4], l[5], l[6], l[7], l[8], l[9], l[10]])
    hdr = ["OrderID", "OrderLine", "OrderDateTime", "StoreID", "Channel", "MemberID", "ProductID", "Quantity",
           "UnitPrice", "DiscountAmount", "ShipDate"]
    for (y, mo), rows in sorted(by_month.items()):
        wcsv(sales_dir / f"sales_{y}_{mo:02d}.csv", hdr, rows)
    # trap: someone saved a copy of March 2025 into the folder
    shutil.copy(sales_dir / "sales_2025_03.csv", sales_dir / "sales_2025_03 - Copy.csv")
    (sales_dir / "README.txt").write_text(
        "Exported nightly from the point-of-sale system. One file per calendar month.\n"
        "Do not edit files in this folder.\n", encoding="utf-8")

    # 2) products: price as text with a dollar sign, stray spaces in some categories
    prow = []
    for i, p in enumerate(PRODUCTS):
        cat = p[2] + (" " if p[0] in ("P303", "P306", "P402", "P504") else "")
        prow.append([p[0], p[1], cat, p[3], p[4], p[5].replace(",", "/"), p[6], f"{p[7]:.2f}",
                     f"${PRICE[p[0]][1]:.2f}"])
    wcsv(RAW / "products.csv",
         ["Product ID", "Product Name", "Category", "Subcategory", "Temperature", "Season Months", "Launch Date",
          "Unit Cost", "List Price"], prow)

    # 3) loyalty members: messy CRM export
    def messy_name(m):
        r = rng.random()
        if r < 0.4:
            return f"{m['LastName'].upper()}, {m['FirstName']}"
        if r < 0.7:
            return f"{m['LastName'].lower()}, {m['FirstName'].lower()}"
        return f"{m['LastName']}, {m['FirstName']}"

    def messy_tier(t):
        return [t, t.lower(), t.upper(), f" {t}", f"{t} "][int(rng.integers(0, 5))]

    def messy_optin(b):
        opts = ["Y", "yes", "TRUE", "1"] if b else ["N", "no", "FALSE", "0"]
        return opts[int(rng.integers(0, 4))]

    def raw_row(m, email=None, tier=None, upd=None):
        return [m["MemberID"], messy_name(m), email or m["Email"], m["JoinDate"].strftime("%d/%m/%Y"),
                m["BirthYear"] or "", messy_tier(tier or m["Tier"]), m["HomeStoreID"], f"{m['City']}, {m['State']}",
                messy_optin(m["EmailOptIn"]), (upd or m["LastUpdated"]).strftime("%Y-%m-%d %H:%M")]

    raw_members = [raw_row(m) for m in members]
    # stale versions of 120 members (older email / lower tier) that must lose to the newer record
    stale_idx = rng.choice(len(members), size=120, replace=False)
    for i in stale_idx:
        m = members[int(i)]
        old_tier = {"Reserve": "Gold", "Gold": "Bean", "Bean": "Bean"}[m["Tier"]]
        old_upd = datetime.combine(m["JoinDate"], datetime.min.time()) + timedelta(hours=9)
        if old_upd >= m["LastUpdated"]:
            old_upd = m["LastUpdated"] - timedelta(days=30)
        old_email = m["Email"].replace("@example.com", "@example.net")
        raw_members.append(raw_row(m, email=old_email, tier=old_tier, upd=old_upd))
    # 30 exact duplicates (export ran twice for one batch)
    dup_idx = rng.choice(len(raw_members), size=30, replace=False)
    raw_members += [list(raw_members[int(i)]) for i in dup_idx]
    order = rng.permutation(len(raw_members))
    raw_members = [raw_members[int(i)] for i in order]
    wcsv(RAW / "loyalty_members.csv",
         ["Member ID", "Member Name", "Email", "Joined", "Birth Year", "Tier", "Home Store", "Location",
          "Email Opt-In", "Last Updated"], raw_members)

    # 4) budget: wide finance sheet (months as columns) with a Total column and a notes row
    month_labels = [f"{mo.year}-{mo.month:02d}" for mo in months]
    grid = defaultdict(dict)
    for sid, cat, mo, amt in budget_rows:
        grid[(sid, cat)][mo] = amt
    brows = []
    for (sid, cat), vals in sorted(grid.items(), key=lambda kv: (kv[0][0], CATEGORIES.index(kv[0][1]))):
        row = [sid, cat] + [f"{vals[mo]:.0f}" if mo in vals else "" for mo in months]
        row.append(f"{sum(vals.values()):.0f}")
        brows.append(row)
    brows.append(["Notes: Budget v3 approved by Finance on 2023-11-28. 2026 figures are the reforecast."] +
                 [""] * (len(months) + 2))
    wcsv(RAW / "budget_wide.csv", ["StoreID", "Category"] + month_labels + ["Total"], brows)

    # 5) stores and managers ship clean
    shutil.copy(CLEAN / "stores.csv", RAW / "stores.csv")
    shutil.copy(CLEAN / "region_managers.csv", RAW / "region_managers.csv")

    # 6) weather: a few sensor gaps, 'T' for trace precipitation
    wrows = []
    for r in weather:
        if rng.random() < 0.004:
            continue  # sensor gap: the day is missing
        p = f"{r[5]:.2f}"
        if 0 < r[5] < 0.03:
            p = "T"
        wrows.append([iso(r[0]), r[1], r[2], r[3], r[4], p])
    wcsv(RAW / "weather.csv", ["Date", "City", "State", "HighTempF", "LowTempF", "PrecipIn"], wrows)
    # clean weather = the raw file after Day 1 cleaning: gaps stay missing, trace ('T') becomes 0
    wcsv(CLEAN / "weather.csv", ["Date", "City", "State", "HighTempF", "LowTempF", "PrecipIn"],
         [r[:5] + ["0.00" if r[5] == "T" else r[5]] for r in wrows])

    print(f"stores {len(STORES)} | products {len(PRODUCTS)} | members {len(members)} "
          f"(raw rows {len(raw_members)}) | order lines {len(lines)} | weather {len(weather)} "
          f"| budget rows {len(budget_rows)}")


if __name__ == "__main__":
    main()
