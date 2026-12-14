---
title: "Lab 3.3 · The roast log"
nav: The roast log
tag: "3.3"
kicker: "Day 3 · Lab 3 of 4"
subtitle: "Every roaster logs this batch against last year's. Build year-over-year, fiscal year-to-date and rolling measures that stay honest at the data's edges, then reach ship dates, budget and weather."
duration: 70 min
level: Core → Advanced
tools: Power BI Desktop · DAX query view
mac: Windows VM, or web modeling in the service
lab: true
---

!!! story "The ticket"
    *"For the board pack I need FY2026 against last year, fiscal year-to-date by month, a rolling four-week trend for the ops team, how online looks by the day orders actually ship, where we landed against budget by region, and something on the weather. Last year's pack said we fell off a cliff in 2026. We didn't."*
    — Finance Director

!!! before "Before you start"
    - **Open** `BeanCounter_Day3.pbix`, saved at the end of Lab 3.2.
    - **You need** Net Sales, Online Sales and Iced Share from Labs 3.1–3.2, plus the Day 2 relationships to `Budget` and `Weather` and the inactive one on `Sales[ShipDate]`.
    - **Behind?** Run the [Day 3 catch-up script](downloads/day3-measures.dax) in DAX query view and click **Update model with changes**. It holds the final version of every Day 3 measure, so this lab overwrites a few as you go. Missing relationships? See the [Day 2 wrap](day2.html#wrap-and-catch-up).

## What you'll build

| Folder | Measures |
|---|---|
| `6 · Time` | Net Sales PY, Net Sales YoY, Net Sales YoY %, Net Sales FYTD, Net Sales PYTD, Net Sales 28D, Shipped Sales |
| `7 · Budget & weather` | Budget Amount, Budget Var, Budget Var %, Avg High Temp |

**Skills:** `SAMEPERIODLASTYEAR` · `TOTALYTD` with a fiscal year end · `DATESINPERIOD` · guarding against partial periods · `USERELATIONSHIP` · measures at a different grain (`ISINSCOPE`) · virtual relationships (`TREATAS`) · custom format strings

## Part A · Check the calendar (5 min)

On a bad date table, time intelligence returns wrong numbers without any error. Thirty seconds of checking saves an afternoon.

- [ ] In Model view, select `Date`. Open **Table tools → Mark as date table**: it should show the table is already marked, with `Date` as the date column.
- [ ] Check that `Date[Date]` is type *Date*.
- [ ] Confirm the relationships: `Date[Date]` → `Sales[OrderDate]` **active**, `Date[Date]` → `Sales[ShipDate]` **inactive** (dashed line), `Date[Date]` → `Budget[MonthStart]`, `Date[Date]` → `Weather[Date]`.
- [ ] In DAX query view, run:

```dax
EVALUATE
ROW (
    "First date", MIN ( 'Date'[Date] ),
    "Last date", MAX ( 'Date'[Date] ),
    "Days", COUNTROWS ( 'Date' ),
    "Last sale", MAX ( Sales[OrderDate] ),
    "Last ship", MAX ( Sales[ShipDate] )
)
```

!!! check "Checkpoint A · know your edges"
    | Item | You should see |
    |---|---|
    | First date / last date | 2024-01-01 / 2026-12-31 |
    | Last sale | {{ans:d1_last_order_date}} |
    | Last ship | {{ans:d3_last_ship}} |

    The calendar runs six months past the last sale. That's normal, because calendars should cover whole years. It's also what trips up the next part.

## Part B · Last year, the naive way (10 min)

- [ ] Run this query. **Don't** add the measure to the model yet:

```dax
DEFINE
    MEASURE '_Measures'[Net Sales PY] = CALCULATE ( [Net Sales], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )
    MEASURE '_Measures'[Net Sales YoY %] = DIVIDE ( [Net Sales] - [Net Sales PY], [Net Sales PY] )
EVALUATE
SUMMARIZECOLUMNS (
    'Date'[Year],
    "Net Sales", [Net Sales],
    "Net Sales PY", [Net Sales PY],
    "YoY %", [Net Sales YoY %]
)
ORDER BY 'Date'[Year]
```

!!! check "Checkpoint B · the cliff that wasn't"
    | Year | Net Sales | Net Sales PY | YoY % |
    |---|---|---|---|
    | 2024 | {{ans:core_net_2024}} | | |
    | 2025 | {{ans:core_net_2025}} | {{ans:core_net_2024}} | {{ans:d3_yoy_2025}} |
    | 2026 | {{ans:core_net_2026}} | {{ans:core_net_2025}} | **{{ans:d3_naive_yoy_2026}}** |

    That's last year's board pack: a {{ans:d3_naive_yoy_2026}} "collapse" in 2026.

??? answer "What went wrong?"
    At the *Year = 2026* level, the filter context holds every date of 2026, including July to December, which haven't happened yet. `SAMEPERIODLASTYEAR` shifts **all** of them back a year. So the measure compares **six months** of 2026 sales with **twelve months** of 2025. The function works fine. The question it was asked was wrong.

    Put `Date[Year Month]` on the rows and you'll also see Net Sales PY showing values for July–December 2026, months that have no sales at all.

## Part C · Only compare dates that have sales (15 min)

The fix: before shifting the dates back a year, keep only the dates up to the last sale.

- [ ] Run the corrected versions:

```dax
DEFINE
    MEASURE '_Measures'[Net Sales PY] =
        VAR LastSale = CALCULATE ( MAX ( Sales[OrderDate] ), REMOVEFILTERS () )
        VAR DatesWithSales = FILTER ( VALUES ( 'Date'[Date] ), 'Date'[Date] <= LastSale )
        RETURN
            CALCULATE ( [Net Sales], SAMEPERIODLASTYEAR ( DatesWithSales ) )
    MEASURE '_Measures'[Net Sales YoY] =
        VAR Cur = [Net Sales]
        VAR Prev = [Net Sales PY]
        RETURN
            IF ( NOT ISBLANK ( Cur ) && NOT ISBLANK ( Prev ), Cur - Prev )
    MEASURE '_Measures'[Net Sales YoY %] = DIVIDE ( [Net Sales YoY], [Net Sales PY] )
EVALUATE
SUMMARIZECOLUMNS (
    'Date'[Year],
    "Net Sales", [Net Sales],
    "Net Sales PY", [Net Sales PY],
    "YoY %", [Net Sales YoY %]
)
ORDER BY 'Date'[Year]
```

Read Net Sales PY aloud: *find the company's last sale date; keep the visible dates up to it; shift those dates back a year; sum Net Sales there.* Net Sales YoY adds one more guard: no difference unless both years have sales.

- [ ] Change `'Date'[Year]` to `'Date'[Fiscal Year]` (in both places) and run again.

!!! check "Checkpoint C · honest growth"
    | Period | Net Sales | Net Sales PY | YoY % |
    |---|---|---|---|
    | 2026 (Jan–Jun) | {{ans:core_net_2026}} | {{ans:d3_py_2026_fixed}} | **{{ans:d3_yoy_2026_h1}}** |
    | FY2025 | {{ans:core_net_fy25}} | {{ans:d3_py_fy25}} | {{ans:d3_yoy_fy25}} |
    | FY2026 | {{ans:core_net_fy26}} | {{ans:core_net_fy25}} | **{{ans:core_yoy_fy26}}** |

    2026 now compares January–June with January–June. FY2026 is a complete fiscal year, so it was right all along, and it's the headline number for the board: **{{ans:core_yoy_fy26}}**, or {{ans:d3_yoy_fy26_amt}}.

!!! pitfall "Look hard at FY2025's growth"
    {{ans:d3_yoy_fy25}} is arithmetically correct and completely misleading. The data starts in January 2024, so FY2024 holds only six months (Jan–Jun 2024). The DAX did its job; the data doesn't cover a full prior year. Before quoting any growth rate, ask: **does the comparison period have the same coverage?** If it doesn't, say so on the page, or don't show the number.

- [ ] Click **Update model with changes**. Put the three measures in folder `6 · Time`.
- [ ] Format Net Sales PY and Net Sales YoY as currency (0 decimals). For Net Sales YoY %, choose **Custom** format and enter `+0.0%;-0.0%;0.0%` so growth shows a sign.

??? why "Why `REMOVEFILTERS ()` inside LastSale?"
    You want the **company's** last sale date, whatever the visual is filtered to. With no arguments, `REMOVEFILTERS ()` clears every filter for that one inner calculation. Without it, a matrix row for March 2025 would compute "last sale in March 2025", and the guard would mean nothing.

## Part D · Fiscal year to date (10 min)

- [ ] Run this query:

```dax
DEFINE
    MEASURE '_Measures'[Net Sales FYTD] = TOTALYTD ( [Net Sales], 'Date'[Date], "6-30" )
    MEASURE '_Measures'[Net Sales PYTD] =
        VAR LastSale = CALCULATE ( MAX ( Sales[OrderDate] ), REMOVEFILTERS () )
        VAR DatesWithSales = FILTER ( VALUES ( 'Date'[Date] ), 'Date'[Date] <= LastSale )
        RETURN
            CALCULATE ( [Net Sales FYTD], SAMEPERIODLASTYEAR ( DatesWithSales ) )
EVALUATE
CALCULATETABLE (
    SUMMARIZECOLUMNS (
        'Date'[Year Month],
        "Net Sales", [Net Sales],
        "FYTD", [Net Sales FYTD],
        "PYTD", [Net Sales PYTD]
    ),
    'Date'[Fiscal Year] = "FY2026"
)
ORDER BY 'Date'[Year Month]
```

Read Net Sales FYTD aloud: *Net Sales from the most recent 1 July up to the last visible date.* The `"6-30"` tells `TOTALYTD` that the year ends on 30 June, so the running total restarts every 1 July. Net Sales PYTD reuses the guard from Part C.

!!! check "Checkpoint D · the fiscal year so far"
    | Year Month | FYTD | PYTD |
    |---|---|---|
    | 2025-12 (half year) | {{ans:d3_fytd_dec25}} | {{ans:d3_pytd_dec25}} |
    | 2026-03 | {{ans:d3_fytd_mar26}} | |
    | 2026-06 (year end) | {{ans:core_net_fy26}} | {{ans:core_net_fy25}} |

    The first half of FY2026 was {{ans:d3_fytd_growth_dec25}} ahead of the first half of FY2025, and FYTD at June equals the full fiscal year. FYTD blank or equal to Net Sales on every row? See [Troubleshooting](troubleshooting.html#ti-blank).

!!! tip "The year-end text is read in your locale"
    `"6-30"` means 30 June to US-English Desktop. If your locale rejects it, spell the month out (`"30 June"`). When you move to calendar-based time intelligence (preview), you won't pass a year end at all: the fiscal calendar defines it.

- [ ] Click **Update model with changes**. Folder `6 · Time`, currency.

## Part E · Rolling 28 days (5 min)

Calendar months have different lengths and different numbers of weekends. Ops teams prefer a rolling window of whole weeks.

- [ ] Run this query:

```dax
DEFINE
    MEASURE '_Measures'[Net Sales 28D] =
        CALCULATE ( [Net Sales], DATESINPERIOD ( 'Date'[Date], MAX ( 'Date'[Date] ), -28, DAY ) )
EVALUATE
SUMMARIZECOLUMNS (
    'Date'[Date],
    FILTER ( ALL ( 'Date'[Date] ), 'Date'[Date] IN { DATE ( 2025, 6, 30 ), DATE ( 2026, 6, 30 ) } ),
    "Net Sales 28D", [Net Sales 28D]
)
```

Read it aloud: *Net Sales over the 28 days ending on the last date visible here.*

!!! check "Checkpoint E · four weeks to 30 June"
    | 28 days ending | Net Sales 28D |
    |---|---|
    | 30 Jun 2025 | {{ans:d3_28d_jun25}} |
    | 30 Jun 2026 | {{ans:d3_28d_jun26}} |

    For comparison, the whole of June 2026 was {{ans:d3_net_jun26}}.

- [ ] Click **Update model with changes**. Folder `6 · Time`, currency.

On a monthly visual, the 28-day value covers the 28 days ending on the **last day of the month** (`MAX ( 'Date'[Date] )`). It's most useful on a daily line chart.

## Part F · By the day it ships (5 min)

Online orders ship a few days after they're placed (at most {{ans:d3_max_ship_lag}} days). The warehouse wants sales by **ship date**, which is the inactive relationship from Day 2.

- [ ] Run this query:

```dax
DEFINE
    MEASURE '_Measures'[Shipped Sales] =
        CALCULATE ( [Net Sales], USERELATIONSHIP ( Sales[ShipDate], 'Date'[Date] ) )
EVALUATE
SUMMARIZECOLUMNS (
    'Date'[Year Month],
    FILTER ( ALL ( 'Date'[Year Month] ), 'Date'[Year Month] IN { "2026-06", "2026-07" } ),
    "Online Sales", [Online Sales],
    "Shipped Sales", [Shipped Sales]
)
```

Read it aloud: *Net Sales, with `Sales` joined to the calendar by ShipDate instead of OrderDate, for this one measure.*

!!! check "Checkpoint F · June and the July tail"
    | Month | Online Sales (by order date) | Shipped Sales (by ship date) |
    |---|---|---|
    | 2026-06 | {{ans:d3_online_jun26_order}} | {{ans:d3_shipped_jun26}} |
    | 2026-07 | | {{ans:d3_shipped_jul26}} |

    July 2026 shows {{ans:d3_shipped_jul26}} shipped across {{ans:d3_shipped_jul26_lines}} lines, though nothing was *sold* in July. They're late-June orders that shipped on 1–3 July. That's why the Day 2 date table runs past the last sale: if it stopped on 30 June, those rows would have no date to land on.

!!! note "Shipped Sales only ever shows online"
    Only online lines have a `ShipDate`. In-store and mobile lines have it blank, so they never match a date when the ship-date relationship is active. Over all dates, Shipped Sales equals Online Sales exactly.

- [ ] Click **Update model with changes**. Folder `6 · Time`, currency.

## Part G · Budget (15 min)

The budget is set per **store × category × month**, with no product in it. That level of detail is its **grain**. On Day 2 you related it to `Products` on Category (many-to-many, Products filters Budget), to `Stores`, and to `Date[Date]` through `MonthStart`.

- [ ] Start with the naive measure, and look at it at product level:

```dax
DEFINE
    MEASURE '_Measures'[Budget Amount] = SUM ( Budget[BudgetAmount] )
EVALUATE
CALCULATETABLE (
    SUMMARIZECOLUMNS (
        Products[Category],
        Products[ProductName],
        "Net Sales", [Net Sales],
        "Budget Amount", [Budget Amount]
    ),
    'Date'[Fiscal Year] = "FY2026",
    Products[Category] = "Espresso Bar"
)
```

!!! check "Checkpoint G1 · a latte with a half-million budget"
    | Product (FY2026) | Net Sales | Budget Amount |
    |---|---|---|
    | Latte | {{ans:d3_latte_net_fy26}} | {{ans:d3_budget_espresso_fy26}} |
    | *every Espresso Bar product* | *its own sales* | {{ans:d3_budget_espresso_fy26}} |

    Every product shows the whole category's budget, because filtering one product filters `Budget` to that product's **category**. The relationship isn't broken. The question asks for more detail than the budget holds.

- [ ] Guard it, so the budget shows only at levels where it means something, and add the variances:

```dax
DEFINE
    MEASURE '_Measures'[Budget Amount] =
        IF (
            ISINSCOPE ( Products[ProductName] )
                || ISINSCOPE ( Products[Subcategory] )
                || ISINSCOPE ( 'Date'[Date] ),
            BLANK (),
            SUM ( Budget[BudgetAmount] )
        )
    MEASURE '_Measures'[Budget Var] =
        VAR Bud = [Budget Amount]
        RETURN
            IF ( NOT ISBLANK ( Bud ), [Net Sales] - Bud )
    MEASURE '_Measures'[Budget Var %] = DIVIDE ( [Budget Var], [Budget Amount] )
EVALUATE
CALCULATETABLE (
    SUMMARIZECOLUMNS (
        Stores[Region],
        "Net Sales", [Net Sales],
        "Budget Amount", [Budget Amount],
        "Budget Var", [Budget Var],
        "Budget Var %", [Budget Var %]
    ),
    'Date'[Fiscal Year] = "FY2026"
)
```

Read Budget Amount aloud: *if this visual groups by product, subcategory or day, show nothing; otherwise add up the budget.* Budget Var stays blank wherever the budget is blank.

!!! check "Checkpoint G2 · FY2026 against budget"
    | Region | Budget Var % |
    |---|---|
    | Northwest | {{ans:d3_bvar_pct_northwest}} |
    | Mountain | {{ans:d3_bvar_pct_mountain}} |
    | South | {{ans:d3_bvar_pct_south}} |
    | Midwest | {{ans:d3_bvar_pct_midwest}} |
    | Online | {{ans:d3_bvar_pct_online}} |
    | **Company** | **{{ans:d3_budget_var_pct_fy26}}** |

    The FY2026 budget was {{ans:d3_budget_fy26}}, and Net Sales came in {{ans:d3_budget_short_fy26}} short. Every region missed. **{{ans:d3_bvar_best_region}}** came closest and **{{ans:d3_bvar_worst_region}}** missed by the most. Growth of {{ans:core_yoy_fy26}} *and* a budget miss can both be true: the budget assumed more growth.

- [ ] Click **Update model with changes**. Folder `7 · Budget & weather`. Currency for Budget Amount and Budget Var, and `+0.0%;-0.0%;0.0%` for Budget Var %.
- [ ] On a report page, build a matrix with `Products[Category]` and `Products[ProductName]` on rows and the budget measures in values. Category rows show a budget; product rows are blank.

!!! why "Why guard Subcategory and Date too?"
    Anything finer than the budget's grain (store × **category** × **month**) falls into the same trap. A Subcategory row would repeat its whole category's budget. A day-level visual would pile the month's entire budget onto the 1st. `ISINSCOPE` is true only when a visual *groups by* that column, so monthly, quarterly and yearly totals still show.

!!! note "A ghost in the budget"
    The Loop Kiosk closed on 31 October 2025, but its budget runs to December: {{ans:d3_s12_ghost_budget}} for November–December 2025 with no sales against it. `Budget Var` shows that as a full miss, because BLANK minus the budget is minus the budget. Whether that's right is a business question: should a closed store's budget be removed? You'll meet it again in the capstone.

??? why "ISINSCOPE only catches the product *rows*"
    `ISINSCOPE ( Products[ProductName] )` is true when the visual **groups by** product name. Put product name in a *slicer* instead, or put `Products[Temperature]` on the rows, and the category budget leaks through again. Stretch goal 2 has a guard that handles every Products attribute.

## Part H · The weather (5 min)

`Weather` has one row per **city** per day. It's related to `Date`, but not to `Stores`: a city has several stores (Seattle has {{ans:d3_seattle_stores}}), so a relationship on City would be many-to-many. Instead, a measure can **apply the stores' cities as a filter** on `Weather`, as if there were a relationship.

- [ ] Run this query:

```dax
DEFINE
    MEASURE '_Measures'[Avg High Temp] =
        CALCULATE ( AVERAGE ( Weather[HighTempF] ), TREATAS ( VALUES ( Stores[City] ), Weather[City] ) )
EVALUATE
SUMMARIZECOLUMNS (
    Stores[StoreName],
    'Date'[Year Month],
    FILTER ( ALL ( 'Date'[Year Month] ), 'Date'[Year Month] IN { "2025-07", "2026-01" } ),
    FILTER ( ALL ( Stores[StoreName] ), Stores[StoreName] IN { "South Congress", "Capitol Hill", "North Loop" } ),
    "Avg High Temp", [Avg High Temp],
    "Iced Share", [Iced Share]
)
ORDER BY Stores[StoreName], 'Date'[Year Month]
```

Read Avg High Temp aloud: *take the cities of the stores visible here, filter `Weather[City]` to those cities, then average the daily highs.*

!!! check "Checkpoint H · it does follow the weather"
    | Store | Month | Avg High Temp (°F) | Iced Share |
    |---|---|---|---|
    | South Congress (Austin) | 2025-07 | {{ans:d3_temp_sc_jul25}} | {{ans:d3_iced_sc_jul25}} |
    | Capitol Hill (Seattle) | 2026-01 | {{ans:d3_temp_ch_jan26}} | {{ans:d3_iced_ch_jan26}} |
    | North Loop (Minneapolis) | 2026-01 | {{ans:d3_temp_nl_jan26}} | {{ans:d3_iced_nl_jan26}} |

    With no store filter, Avg High Temp averages all {{ans:d3_weather_cities}} cities: {{ans:d3_temp_all}}°F.

- [ ] Click **Update model with changes**. Folder `7 · Budget & weather`, decimal with 1 place.

!!! pitfall "Mind the gaps"
    On Day 1 you found {{ans:d1_weather_gaps}} missing city-days in the weather feed. `AVERAGE` ignores missing rows, which is what you want for a temperature. A *sum* (total rainfall, say) would undercount those months without any warning. The {{ans:d1_weather_trace}} trace (`T`) values you turned into 0.00 affect precipitation only, not temperature.

??? solution "All Lab 3.3 measures, final versions"
    ```dax
    Net Sales PY =
    VAR LastSale = CALCULATE ( MAX ( Sales[OrderDate] ), REMOVEFILTERS () )
    VAR DatesWithSales = FILTER ( VALUES ( 'Date'[Date] ), 'Date'[Date] <= LastSale )
    RETURN
        CALCULATE ( [Net Sales], SAMEPERIODLASTYEAR ( DatesWithSales ) )

    Net Sales YoY =
    VAR Cur = [Net Sales]
    VAR Prev = [Net Sales PY]
    RETURN
        IF ( NOT ISBLANK ( Cur ) && NOT ISBLANK ( Prev ), Cur - Prev )

    Net Sales YoY % = DIVIDE ( [Net Sales YoY], [Net Sales PY] )

    Net Sales FYTD = TOTALYTD ( [Net Sales], 'Date'[Date], "6-30" )

    Net Sales PYTD =
    VAR LastSale = CALCULATE ( MAX ( Sales[OrderDate] ), REMOVEFILTERS () )
    VAR DatesWithSales = FILTER ( VALUES ( 'Date'[Date] ), 'Date'[Date] <= LastSale )
    RETURN
        CALCULATE ( [Net Sales FYTD], SAMEPERIODLASTYEAR ( DatesWithSales ) )

    Net Sales 28D = CALCULATE ( [Net Sales], DATESINPERIOD ( 'Date'[Date], MAX ( 'Date'[Date] ), -28, DAY ) )

    Shipped Sales = CALCULATE ( [Net Sales], USERELATIONSHIP ( Sales[ShipDate], 'Date'[Date] ) )

    Budget Amount =
    IF (
        ISINSCOPE ( Products[ProductName] )
            || ISINSCOPE ( Products[Subcategory] )
            || ISINSCOPE ( 'Date'[Date] ),
        BLANK (),
        SUM ( Budget[BudgetAmount] )
    )

    Budget Var =
    VAR Bud = [Budget Amount]
    RETURN
        IF ( NOT ISBLANK ( Bud ), [Net Sales] - Bud )

    Budget Var % = DIVIDE ( [Budget Var], [Budget Amount] )

    Avg High Temp = CALCULATE ( AVERAGE ( Weather[HighTempF] ), TREATAS ( VALUES ( Stores[City] ), Weather[City] ) )
    ```

??? instructor "Teaching notes"
    - Show Checkpoint B on the projector *before* anyone writes the fix, and ask the room to diagnose it. Someone always says "the function is broken". It isn't.
    - FY2025's growth figure is the best five-minute data-literacy discussion of the week. Ask: "Would you put this number on a slide?"
    - Some people ask why not hide July–December 2026 with a report filter. That works for one report. A guard in the measure works for every report built on the model.
    - If the budget relationship from Day 2 is missing or bidirectional, Part G gives different numbers. Have the Day 2 catch-up ready.

## Stretch goals

1. **Heat bands.** Run this query to group every store-day by that day's high temperature and compute iced share per band. It uses `ADDCOLUMNS` with context transition, `LOOKUPVALUE` across an unrelated table, and `GROUPBY`:

    ```dax
    EVALUATE
    VAR CityDays =
        ADDCOLUMNS (
            SUMMARIZE ( Sales, Sales[OrderDate], Stores[City] ),
            "@High", LOOKUPVALUE ( Weather[HighTempF], Weather[Date], Sales[OrderDate], Weather[City], Stores[City] ),
            "@Iced", [Iced Sales],
            "@HotIced", [Iced Sales] + [Hot Sales]
        )
    VAR Banded =
        ADDCOLUMNS (
            CityDays,
            "@Band",
                SWITCH (
                    TRUE (),
                    ISBLANK ( [@High] ), "0 · no reading",
                    [@High] < 50, "1 · under 50°F",
                    [@High] < 65, "2 · 50–64°F",
                    [@High] < 80, "3 · 65–79°F",
                    "4 · 80°F and up"
                )
        )
    RETURN
        GROUPBY (
            Banded,
            [@Band],
            "City-days", SUMX ( CURRENTGROUP (), 1 ),
            "Iced Share", DIVIDE ( SUMX ( CURRENTGROUP (), [@Iced] ), SUMX ( CURRENTGROUP (), [@HotIced] ) )
        )
    ORDER BY [@Band]
    ```

    | Band | City-days | Iced Share |
    |---|---|---|
    | under 50°F | {{ans:d3_band_lt50_days}} | {{ans:d3_band_lt50}} |
    | 50–64°F | {{ans:d3_band_50_64_days}} | {{ans:d3_band_50_64}} |
    | 65–79°F | {{ans:d3_band_65_79_days}} | {{ans:d3_band_65_79}} |
    | 80°F and up | {{ans:d3_band_80_days}} | {{ans:d3_band_80}} |
    | no reading | {{ans:d3_band_none_days}} | {{ans:d3_band_none}} |

    Day 4 turns this relationship into a scatter chart.

2. **A guard for the budget's grain.** Replace the `ISINSCOPE` test with one that blanks the budget whenever fewer products are visible than the visible categories contain:

    ```dax
    Budget Amount Safe =
    VAR VisibleProducts = COUNTROWS ( Products )
    VAR ProductsInCategories =
        CALCULATE ( COUNTROWS ( Products ), REMOVEFILTERS ( Products ), VALUES ( Products[Category] ) )
    RETURN
        IF ( VisibleProducts = ProductsInCategories, SUM ( Budget[BudgetAmount] ) )
    ```

    Test it with a `Products[Temperature]` slicer. Why does Iced make the budget disappear?

3. **Month over month.** Write `Net Sales PM` with `DATEADD ( …, -1, MONTH )`, applying the same last-sale guard as Net Sales PY.

## What just happened

- **Time intelligence is only as honest as its edges.** You guarded "last year" so it compares only dates that have sales. Check the comparison period's coverage before you quote growth.
- **`TOTALYTD` with `"6-30"`** gives a fiscal year to date, and `DATESINPERIOD` a rolling window. Both reshape the dates in the filter context.
- **`USERELATIONSHIP`** switched on an inactive relationship for one measure. The calendar's extra days gave the July shipments somewhere to land.
- **Grain matters.** The budget lives at store × category × month, and the measure refuses to answer below that level.
- **`TREATAS`** let `Stores` filter `Weather` with no relationship at all.

**Next:** [Lab 3.4 · House specials](lab-3-4.html): ranks, self-writing labels and your first DAX function, built on these measures.
