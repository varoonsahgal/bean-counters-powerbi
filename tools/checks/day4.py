"""
Day 4 - The Pour (visualize).

Every number a Day 4 checkpoint quotes: the FY26 executive page, the drill-through and tooltip pages,
the metric switcher, the "heat check" scatter and the critique-and-redesign exercise.

The SQL is the twin of the DAX the report runs. Measure definitions assumed (Day 3 canonical):
  Net Sales YoY %   = DIVIDE ( [Net Sales] - [Net Sales PY], [Net Sales PY] )   (PY = same period last year)
  Budget Var %      = DIVIDE ( [Net Sales] - [Budget Amount], [Budget Amount] )
  Iced Share        = DIVIDE ( [Iced Sales], [Hot Sales] + [Iced Sales] )        (Net Sales by Products[Temperature])
  Mobile Share      = DIVIDE ( Net Sales where Sales[Channel] = "Mobile Order", [Net Sales] )
  Avg High Temp     = AVERAGE ( Weather[HighTempF] ) with TREATAS ( VALUES ( Stores[City] ), Weather[City] )
"""
from __future__ import annotations

import json

from .common import ROOT, one

THEME = ROOT / "site" / "downloads" / "bean-counter-theme.json"


def _contrast(a: str, b: str) -> float:
    """WCAG 2 contrast ratio between two hex colours."""
    def lum(h):
        h = h.lstrip("#")
        rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
        return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)

FY26, FY25 = "FY2026", "FY2025"
EXTRA_TABLES = {
    # field parameters built in Lab 4.3 (Modeling > New parameter > Fields)
    "Metric": ["Metric", "Metric Fields", "Metric Order"],
    "Breakdown": ["Breakdown", "Breakdown Fields", "Breakdown Order"],
}


def _hour_label(h: int) -> str:
    return "12 pm" if h == 12 else (f"{h} am" if h < 12 else f"{h - 12} pm")


def _store_yoy(con):
    return con.execute(f"""
        select StoreID, StoreName, Region, OpenDate, CloseDate,
               sum(net) filter (where FY = '{FY26}') as n26,
               sum(net) filter (where FY = '{FY25}') as n25
        from s group by all order by StoreID""").fetchall()


def _store_budget(con):
    return con.execute(f"""
        with a as (select StoreID, StoreName, sum(net) as n from s where FY = '{FY26}' group by all),
             b as (select b.StoreID, sum(b.BudgetAmount) as bud from budget b
                   join dates d on d.Date = b.MonthStart where d."Fiscal Year" = '{FY26}' group by 1)
        select b.StoreID, a.StoreName, coalesce(a.n, 0) as n, b.bud,
               (coalesce(a.n, 0) - b.bud) / b.bud as var
        from b left join a using (StoreID) order by var desc""").fetchall()


def _hourly(con, where="true"):
    return con.execute(f"""select OrderHour, sum(net) from s where FY = '{FY26}' and {where}
                           group by 1 order by 1""").fetchall()


def _morning_share(con, where="true"):
    rows = _hourly(con, where)
    tot = sum(float(n) for _, n in rows)
    return sum(float(n) for h, n in rows if h < 11) / tot


CITY_MONTH = """
    with sm as (select City, MonthStart,
                       sum(net) filter (where Temperature = 'Iced') as iced,
                       sum(net) filter (where Temperature = 'Hot')  as hot
                from s group by all),
         wm as (select City, date_trunc('month', Date)::DATE as MonthStart, avg(HighTempF) as hi
                from weather group by all)
    select City, MonthStart, hi, iced / (coalesce(iced, 0) + coalesce(hot, 0)) as share
    from sm join wm using (City, MonthStart)
    where coalesce(iced, 0) + coalesce(hot, 0) > 0"""

CITY_DAY = """
    with sd as (select City, OrderDate as Date,
                       coalesce(sum(net) filter (where Temperature = 'Iced'), 0) as iced,
                       coalesce(sum(net) filter (where Temperature = 'Hot'), 0)  as hot
                from s group by all)
    select sd.*, w.HighTempF as hi,
           case when w.HighTempF is null then null
                when w.HighTempF < 50 then 1 when w.HighTempF < 65 then 2
                when w.HighTempF < 80 then 3 else 4 end as band
    from sd left join weather w using (City, Date)
    where iced + hot > 0"""


def answers(con):
    a = {}

    # ---------------------------------------------------------------- Lab 4.1 exec overview
    ch = {c: (float(n), float(o)) for c, n, o in con.execute(
        f"select Channel, sum(net), count(distinct OrderID) from s where FY = '{FY26}' group by 1").fetchall()}
    tot = sum(n for n, _ in ch.values())
    a["d4_fy26_mobile_net"] = (ch["Mobile Order"][0], "money")
    a["d4_fy26_mobile_share"] = (ch["Mobile Order"][0] / tot, "pct1")
    a["d4_fy26_online_share"] = (ch["Online"][0] / tot, "pct1")
    a["d4_fy26_instore_share"] = (ch["In-Store"][0] / tot, "pct1")
    a["d4_ticket_online"] = (ch["Online"][0] / ch["Online"][1], "money2")
    a["d4_ticket_instore"] = (ch["In-Store"][0] / ch["In-Store"][1], "money2")
    a["d4_ticket_mobile"] = (ch["Mobile Order"][0] / ch["Mobile Order"][1], "money2")

    months = con.execute(f"""
        with m as (select MonthStart, sum(net) as n from s group by 1)
        select a.MonthStart, a.n, b.n from m a left join m b on b.MonthStart = a.MonthStart - interval 1 year
        join dates d on d.Date = a.MonthStart where d."Fiscal Year" = '{FY26}' order by 1""").fetchall()
    peak = max(months, key=lambda r: r[1])
    low = min(months, key=lambda r: r[1])
    a["d4_peak_month"] = (peak[0].strftime("%b %Y"), "text")
    a["d4_peak_month_net"] = (peak[1], "money")
    a["d4_low_month"] = (low[0].strftime("%b %Y"), "text")
    a["d4_low_month_net"] = (low[1], "money")
    a["d4_jul_yoy"] = ((float(months[0][1]) - float(months[0][2])) / float(months[0][2]), "spct1")
    a["d4_jun_yoy"] = ((float(months[-1][1]) - float(months[-1][2])) / float(months[-1][2]), "spct1")
    a["d4_months_below_py"] = (sum(1 for _, n, p in months if n < p), "int")

    yo = [(sid, name, reg, od, cd, float(n26 or 0), float(n25 or 0)) for sid, name, reg, od, cd, n26, n25 in _store_yoy(con)]
    yoy = [(name, (n26 - n25) / n25) for sid, name, reg, od, cd, n26, n25 in yo if n25]
    best, worst = max(yoy, key=lambda r: r[1]), min(yoy, key=lambda r: r[1])
    a["d4_best_yoy_store"], a["d4_best_yoy"] = (best[0], "text"), (best[1], "spct1")
    a["d4_worst_yoy_store"], a["d4_worst_yoy"] = (worst[0], "text"), (worst[1], "spct1")
    # like-for-like: open for all of FY25 and FY26 (opened before 1 Jul 2024, never closed)
    import datetime as _dt
    lfl = [(name, (n26 - n25) / n25) for sid, name, reg, od, cd, n26, n25 in yo
           if od < _dt.date(2024, 7, 1) and cd is None]
    lb, lw = max(lfl, key=lambda r: r[1]), min(lfl, key=lambda r: r[1])
    a["d4_lfl_store_count"] = (len(lfl), "int")
    a["d4_lfl_best_store"], a["d4_lfl_best_yoy"] = (lb[0], "text"), (lb[1], "spct1")
    a["d4_lfl_worst_store"], a["d4_lfl_worst_yoy"] = (lw[0], "text"), (lw[1], "spct1")
    s10 = next(r for r in yo if r[0] == "S10")
    a["d4_s10_yoy"] = ((s10[5] - s10[6]) / s10[6], "spct1")

    reg = con.execute(f"""select Region, sum(net) filter (where FY = '{FY26}'), sum(net) filter (where FY = '{FY25}')
                          from s group by 1""").fetchall()
    ry = sorted(((r, (float(x) - float(y)) / float(y)) for r, x, y in reg), key=lambda r: -r[1])
    a["d4_region_best"], a["d4_region_best_yoy"] = (ry[0][0], "text"), (ry[0][1], "spct1")
    a["d4_region_low"], a["d4_region_low_yoy"] = (ry[-1][0], "text"), (ry[-1][1], "spct1")

    sb = _store_budget(con)
    a["d4_budget_store_count"] = (len(sb), "int")
    a["d4_stores_over_budget"] = (sum(1 for r in sb if r[4] >= 0), "int")
    a["d4_stores_within5"] = (sum(1 for r in sb if -0.05 <= r[4] < 0), "int")
    a["d4_stores_below5"] = (sum(1 for r in sb if r[4] < -0.05), "int")
    a["d4_over_budget_store"], a["d4_over_budget_var"] = (sb[0][1], "text"), (sb[0][4], "spct1")
    worst_b = sb[-1]
    a["d4_worst_budget_store"], a["d4_worst_budget_var"] = (worst_b[1], "text"), (worst_b[4], "spct1")
    bud = float(one(con, f"""select sum(BudgetAmount) from budget b join dates d on d.Date = b.MonthStart
                             where d."Fiscal Year" = '{FY26}'"""))
    net26 = float(one(con, f"select sum(net) from s where FY = '{FY26}'"))
    a["d4_fy26_budget"] = (bud, "money")
    a["d4_fy26_budget_short"] = (bud - net26, "money")    # quoted as a shortfall, so positive
    a["d4_fy26_budget_var_pct"] = ((net26 - bud) / bud, "spct1")

    # ---------------------------------------------------------------- Lab 4.2 drill-through & tooltip
    r = con.execute(f"""select sum(net), count(distinct OrderID), sum(cogs),
                               sum(net) filter (where Temperature = 'Iced'),
                               sum(net) filter (where Temperature in ('Hot', 'Iced')),
                               sum(net) filter (where Channel = 'Mobile Order')
                        from s where FY = '{FY26}' and StoreID = 'S01'""").fetchone()
    n, o, cogs, iced, hi, mob = [float(x) for x in r]
    a["d4_s01_net"] = (n, "money")
    a["d4_s01_orders"] = (o, "int")
    a["d4_s01_ticket"] = (n / o, "money2")
    a["d4_s01_gm"] = ((n - cogs) / n, "pct1")
    a["d4_s01_iced"] = (iced / hi, "pct1")
    a["d4_s01_mobile"] = (mob / n, "pct1")
    tp = con.execute(f"""select ProductName, sum(net) from s where FY = '{FY26}' and StoreID = 'S01'
                         group by 1 order by 2 desc limit 2""").fetchall()
    a["d4_s01_top_product"], a["d4_s01_top_product_net"] = (tp[0][0], "text"), (tp[0][1], "money")
    a["d4_s01_second_product"] = (tp[1][0], "text")
    tp14 = con.execute(f"""select ProductName from s where FY = '{FY26}' and StoreID = 'S14'
                           group by 1 order by sum(net) desc limit 1""").fetchone()
    a["d4_s14_top_product"] = (tp14[0], "text")
    s08 = con.execute(f"""select sum(net) filter (where Temperature = 'Iced') / sum(net) filter (where Temperature in ('Hot','Iced'))
                          from s where FY = '{FY26}' and StoreID = 'S08'""").fetchone()[0]
    a["d4_s08_iced"] = (s08, "pct1")

    hours = _hourly(con)
    htot = sum(float(x) for _, x in hours)
    ph = max(hours, key=lambda r: r[1])
    a["d4_peak_hour"] = (_hour_label(ph[0]), "text")
    a["d4_peak_hour_share"] = (float(ph[1]) / htot, "pct1")
    a["d4_seven_eight_share"] = (sum(float(x) for h, x in hours if h in (7, 8)) / htot, "pct1")
    a["d4_morning_share"] = (_morning_share(con), "pct1")
    a["d4_s01_morning"] = (_morning_share(con, "StoreID = 'S01'"), "pct1")
    a["d4_s12_morning"] = (_morning_share(con, "StoreID = 'S12'"), "pct1")
    a["d4_s14_morning"] = (_morning_share(con, "StoreID = 'S14'"), "pct1")
    a["d4_uniform_morning"] = (11 / 24, "pct1")
    for sid in ("S01", "S12"):
        hrs = _hourly(con, f"StoreID = '{sid}'")
        a[f"d4_{sid.lower()}_peak"] = (_hour_label(max(hrs, key=lambda r: r[1])[0]), "text")

    q25 = con.execute("select Quarter, sum(net) from s where Year = 2025 group by 1 order by 1").fetchall()
    bq = max(q25, key=lambda r: r[1])
    a["d4_2025_best_q"], a["d4_2025_best_q_net"] = (bq[0], "text"), (bq[1], "money")
    a["d4_2025_q1_net"] = (q25[0][1], "money")
    fq = con.execute(f"""select d."Fiscal Quarter", sum(net) from s join dates d on d.Date = s.OrderDate
                         where FY = '{FY26}' group by 1 order by 1""").fetchall()
    bfq = max(fq, key=lambda r: r[1])
    a["d4_fy26_best_fq"], a["d4_fy26_best_fq_net"] = (bfq[0], "text"), (bfq[1], "money")

    # ---------------------------------------------------------------- Lab 4.3 switchers & heat check
    for temp, key in (("Hot", "hot"), ("Iced", "iced")):
        p = con.execute(f"""select ProductName, sum(net) from s where FY = '{FY26}' and Temperature = '{temp}'
                            group by 1 order by 2 desc limit 1""").fetchone()
        a[f"d4_top_{key}_product"], a[f"d4_top_{key}_product_net"] = (p[0], "text"), (p[1], "money")
    cats = con.execute(f"""select Category, (sum(net) - sum(cogs)) / sum(net) as gm from s where FY = '{FY26}'
                           group by 1 order by gm desc""").fetchall()
    a["d4_gm_top_cat"], a["d4_gm_top"] = (cats[0][0], "text"), (cats[0][1], "pct1")
    a["d4_gm_low_cat"], a["d4_gm_low"] = (cats[-1][0], "text"), (cats[-1][1], "pct1")

    cm = con.execute(CITY_MONTH).fetchall()
    stats = con.execute(f"select count(*), corr(hi, share), regr_slope(share, hi) from ({CITY_MONTH})").fetchone()
    a["d4_heat_points"] = (stats[0], "int")
    a["d4_heat_r"] = (stats[1], "dec2")
    a["d4_heat_slope_pts"] = (stats[2] * 100, "dec1")
    a["d4_heat_slope_10f"] = (stats[2] * 1000, "dec1")   # percentage points per +10 °F
    top = max(cm, key=lambda r: r[3])
    bot = min(cm, key=lambda r: r[3])
    a["d4_heat_top"] = (f"{top[0]}, {top[1].strftime('%b %Y')}", "text")
    a["d4_heat_top_share"] = (top[3], "pct1")
    a["d4_heat_top_temp"] = (top[2], "dec1")
    a["d4_heat_bottom"] = (f"{bot[0]}, {bot[1].strftime('%b %Y')}", "text")
    a["d4_heat_bottom_share"] = (bot[3], "pct1")
    a["d4_heat_bottom_temp"] = (bot[2], "dec1")
    a["d4_heat_cities"] = (len({r[0] for r in cm}), "int")

    bands = {b: (int(n), float(i), float(h)) for b, n, i, h in con.execute(
        f"select band, count(*), sum(iced), sum(hot) from ({CITY_DAY}) where band is not null group by 1").fetchall()}
    for b, key in ((1, "lt50"), (2, "50_64"), (3, "65_79"), (4, "80p")):
        n, i, h = bands[b]
        a[f"d4_band_{key}"] = (i / (i + h), "pct1")
        a[f"d4_band_{key}_days"] = (n, "int")
    a["d4_band_citydays"] = (sum(v[0] for v in bands.values()), "int")
    a["d4_citydays_no_weather"] = (one(con, f"select count(*) from ({CITY_DAY}) where hi is null"), "int")
    a["d4_band_ratio"] = (a["d4_band_80p"][0] / a["d4_band_lt50"][0], "dec1")

    city = con.execute("""select City, sum(net) filter (where Temperature = 'Iced') /
                                 sum(net) filter (where Temperature in ('Hot','Iced')) as sh
                          from s group by 1 having sh is not null order by sh desc""").fetchall()
    a["d4_city_top_iced"], a["d4_city_top_iced_share"] = (city[0][0], "text"), (city[0][1], "pct1")
    a["d4_city_low_iced"], a["d4_city_low_iced_share"] = (city[-1][0], "text"), (city[-1][1], "pct1")

    # ---------------------------------------------------------------- Lab 4.4 critique & redesign
    shares = con.execute(f"""select StoreName, sum(net) / sum(sum(net)) over () as p from s where FY = '{FY26}'
                             group by 1 order by p""").fetchall()
    a["d4_pie_slices"] = (len(shares), "int")
    a["d4_pie_smallest"], a["d4_pie_smallest_share"] = (shares[0][0], "text"), (shares[0][1], "pct1")
    a["d4_pie_largest"], a["d4_pie_largest_share"] = (shares[-1][0], "text"), (shares[-1][1], "pct1")
    mid = [p for _, p in shares if 0.05 <= p < 0.08]
    a["d4_pie_mid_count"] = (len(mid), "int")
    a["d4_pie_mid_lo"], a["d4_pie_mid_hi"] = (min(mid), "pct1"), (max(mid), "pct1")
    gm_hi, gm_lo = float(cats[0][1]), float(cats[-1][1])
    base = 0.65
    a["d4_trunc_ratio_visual"] = ((gm_hi - base) / (gm_lo - base), "dec1")
    a["d4_trunc_ratio_true"] = (gm_hi / gm_lo, "dec2")

    # accessibility audit: contrast of the course theme (read from the theme file itself)
    th = json.loads(THEME.read_text())
    page_bg = th["backgroundLight"]
    a["d4_contrast_ink"] = (_contrast(th["foreground"], th["background"]), "dec1")
    a["d4_contrast_label"] = (_contrast(th["textClasses"]["label"]["color"], th["background"]), "dec1")
    a["d4_contrast_copper_visual"] = (_contrast(th["dataColors"][0], th["background"]), "dec2")
    a["d4_contrast_copper_page"] = (_contrast(th["dataColors"][0], page_bg), "dec2")
    a["d4_contrast_neutral"] = (_contrast(th["neutral"], th["background"]), "dec1")
    return a


def tests(con):
    t = []
    net26 = float(one(con, f"select sum(net) from s where FY = '{FY26}'"))
    by_store = sum(float(r[5] or 0) for r in _store_yoy(con))
    t.append(("Store rows of the exec matrix add up to the FY26 card", abs(by_store - net26) < 0.01, f"{by_store:.2f}"))
    sb = _store_budget(con)
    t.append(("Every store with an FY26 budget lands in exactly one formatting band",
              sum(1 for r in sb if r[4] >= 0) + sum(1 for r in sb if -0.05 <= r[4] < 0) + sum(1 for r in sb if r[4] < -0.05)
              == len(sb) == 14, f"{len(sb)} stores"))
    hours = _hourly(con)
    t.append(("Order Hour covers 0-23 and the tooltip's hourly bars sum to the FY26 card",
              [h for h, _ in hours] == list(range(24)) and abs(sum(float(n) for _, n in hours) - net26) < 0.01, ""))
    t.append(("Only Bean Club Online (S14) has Online-channel sales, and it sells no drinks (heat check unaffected)",
              one(con, "select count(distinct StoreID) from s where Channel = 'Online'") == 1
              and one(con, "select min(StoreID) from s where Channel = 'Online'") == "S14"
              and one(con, "select count(*) from s where StoreID = 'S14' and Temperature in ('Hot','Iced')") == 0, ""))
    t.append(("Every FY26 month beat the same month of FY25 (the line chart claim)",
              one(con, f"""with m as (select MonthStart, sum(net) n from s group by 1)
                          select count(*) from m a join m b on b.MonthStart = a.MonthStart - interval 1 year
                          join dates d on d.Date = a.MonthStart
                          where d."Fiscal Year" = '{FY26}' and a.n < b.n""") == 0, ""))
    banded = one(con, f"select count(*) from ({CITY_DAY}) where band is not null")
    nowx = one(con, f"select count(*) from ({CITY_DAY}) where hi is null")
    total = one(con, f"select count(*) from ({CITY_DAY})")
    t.append(("Temperature bands + city-days without weather == all city-days with drink sales",
              banded + nowx == total, f"{banded}+{nowx}={total}"))
    t.append(("Heat-check scatter has no city-month with drink sales but no weather",
              one(con, """select count(*) from (select distinct City, MonthStart from s where Temperature in ('Hot','Iced')) x
                          where not exists (select 1 from weather w where w.City = x.City
                                            and date_trunc('month', w.Date) = x.MonthStart)""") == 0, ""))
    t.append(("Temperature/iced-share relationship is strong and positive (r > 0.8)",
              one(con, f"select corr(hi, share) from ({CITY_MONTH})") > 0.8, ""))
    t.append(("Bands rise monotonically: colder days never have a higher iced share",
              [r[0] for r in con.execute(f"""select sum(iced)/sum(iced+hot) from ({CITY_DAY})
                                             where band is not null group by band order by band""").fetchall()]
              == sorted(r[0] for r in con.execute(f"""select sum(iced)/sum(iced+hot) from ({CITY_DAY})
                                                     where band is not null group by band""").fetchall()), ""))
    th = json.loads(THEME.read_text())
    texts = [c["color"] for c in th["textClasses"].values()] + [th["foreground"], th["foregroundNeutralSecondary"],
                                                                th["foregroundNeutralTertiary"]]
    worst = min(_contrast(c, bg) for c in texts for bg in (th["background"], th["backgroundLight"]))
    t.append(("Theme: every text colour reaches 4.5:1 on both backgrounds (WCAG AA)", worst >= 4.5, f"min {worst:.2f}"))
    worst_s = min(_contrast(th[k], th["background"]) for k in ("good", "neutral", "bad"))
    t.append(("Theme: sentiment colours reach 3:1 against the visual background (WCAG non-text contrast)",
              worst_s >= 3, f"min {worst_s:.2f}"))
    return t
