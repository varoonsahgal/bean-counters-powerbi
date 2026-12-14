---
title: "Lab 3.4 · House specials"
nav: House specials
tag: "3.4"
kicker: "Day 3 · Lab 4 of 4"
subtitle: "Every café has a specials board: who's on top, what's selling, what's hot. Build ranks, a top-product label, your first DAX function, and calculations that live on one visual."
duration: 40 min (+ stretch)
level: Core → Advanced
tools: Power BI Desktop · DAX query view · visual calculations
mac: Windows VM, or web modeling in the service (functions and visual calculations need a current Desktop or the service)
lab: true
---

!!! story "The ticket"
    *"Store managers keep asking 'where do I rank?' and 'what's my best seller?'. I'd like the store report to tell them, with a title that says which store and year they're looking at, so screenshots in emails make sense."*
    — Head of Retail Communications

!!! before "Before you start"
    - **Open** `BeanCounter_Day3.pbix`, saved at the end of Lab 3.3.
    - **You need** every measure from Labs 3.1–3.3. Part D also needs Power BI Desktop from June 2026 or later, for DAX functions.
    - **Behind?** Run the [Day 3 catch-up script](downloads/day3-measures.dax) in DAX query view and click **Update model with changes**. It already contains this lab's measures and function; build them anyway and overwrite.

## What you'll build

| Folder | Measures |
|---|---|
| `8 · Ranking & labels` | Store Rank, Product Rank, Top Product, Store Status, Report Title |
| `6 · Time` | Net Sales YoY %, rewritten with your function |
| *(model functions)* | `BC.PctChange` |

You'll also add three **visual calculations** to one matrix, and run a single DAX query that proves the whole day's work.

**Skills:** `RANKX` · ties · `TOPN` · `CONCATENATEX` · `SWITCH ( TRUE () )` · `SELECTEDVALUE` · `ISFILTERED` · `FORMAT` · user-defined functions · `RUNNINGSUM`, `MOVINGAVERAGE`, `PREVIOUS`

## Part A · Where do I rank? (10 min)

- [ ] In DAX query view, run:

```dax
DEFINE
    MEASURE '_Measures'[Store Rank] =
        IF (
            ISINSCOPE ( Stores[StoreName] ) && NOT ISBLANK ( [Net Sales] ),
            RANKX ( ALL ( Stores[StoreName] ), [Net Sales], , DESC, DENSE )
        )
    MEASURE '_Measures'[Product Rank] =
        IF (
            ISINSCOPE ( Products[ProductName] ) && NOT ISBLANK ( [Net Sales] ),
            RANKX ( ALL ( Products[ProductName] ), [Net Sales], , DESC, DENSE )
        )
EVALUATE
CALCULATETABLE (
    SUMMARIZECOLUMNS ( Stores[StoreName], "Net Sales", [Net Sales], "Store Rank", [Store Rank] ),
    'Date'[Fiscal Year] = "FY2026"
)
ORDER BY [Store Rank]
```

Read Store Rank aloud: *on a store row that has sales, rank this store's Net Sales against every store name's Net Sales, highest first.* `DENSE` means two stores tied for 3rd are followed by 4th, not 5th.

- [ ] Click **Update model with changes**. Folder `8 · Ranking & labels`, whole number.
- [ ] On a report page, build a table with `Stores[StoreName]`, `Net Sales` and `Store Rank`, plus slicers on `Date[Fiscal Year]` and `Stores[Region]`.

!!! check "Checkpoint A · the league table"
    | Question | You should see |
    |---|---|
    | Capitol Hill's rank, all years | {{ans:d3_rank_capitol_all}} |
    | LoDo's rank, FY2026 | {{ans:d3_rank_lodo_fy26}} |
    | North Loop's rank, FY2026 | {{ans:d3_rank_northloop_fy26}} |
    | Stores ranked in FY2026 / in calendar 2024 | {{ans:d3_stores_fy26}} / {{ans:d3_stores_2024}} |
    | Oat Milk Latte's product rank, FY2026 | {{ans:d3_rank_oatlatte_fy26}} |
    | Cold Brew's product rank, FY2026 | {{ans:d3_rank_coldbrew_fy26}} |

    Now select **Mountain** in the Region slicer. LoDo's rank becomes **{{ans:d3_rank_lodo_mountain_fy26}}**.

??? answer "Why does the rank change with the Region slicer, when the measure says ALL ( Stores[StoreName] )?"
    `ALL ( Stores[StoreName] )` removes the filter on the **store name column only**. The slicer filters `Stores[Region]`, which stays in place. So `RANKX` iterates all {{ans:d3_store_count}} names, but `[Net Sales]` is blank for every store outside Mountain, and blanks rank last. The effect is a rank *within the selected region*, which is usually what a store manager wants. For "rank in the whole company, whatever the slicer says", use `ALL ( Stores )`. To rank only among the stores left after the slicers, use `ALLSELECTED ( Stores[StoreName] )`.

!!! why "The two guards"
    - `ISINSCOPE ( Stores[StoreName] )` hides the rank on the total row, where "rank of all stores" means nothing.
    - `NOT ISBLANK ( [Net Sales] )` stops stores with no sales (North Loop in 2024, before it opened) appearing at the bottom with a rank of their own.

## Part B · What's my best seller? (8 min)

`TOPN` returns a **table**: the top *n* rows by an expression. `CONCATENATEX` turns a table into text.

- [ ] Run this query:

```dax
DEFINE
    MEASURE '_Measures'[Top Product] =
        IF (
            NOT ISBLANK ( [Net Sales] ),
            CONCATENATEX (
                TOPN ( 1, VALUES ( Products[ProductName] ), [Net Sales] ),
                Products[ProductName],
                " & ",
                Products[ProductName], ASC
            )
        )
EVALUATE
SUMMARIZECOLUMNS ( 'Date'[Fiscal Year], "Net Sales", [Net Sales], "Top Product", [Top Product] )
ORDER BY 'Date'[Fiscal Year]
```

Read it aloud: *if anything sold here, find the product with the highest Net Sales and write its name. If several tie, write them all, A to Z, joined by " & ".*

- [ ] Click **Update model with changes** (folder `8 · Ranking & labels`).
- [ ] Add `Top Product` to your store table, and build a small matrix of `Date[Year Month]` by `Top Product`.

!!! check "Checkpoint B · the specials board"
    | Context | Top Product |
    |---|---|
    | FY2024 / FY2025 / FY2026 | {{ans:d3_top_product_fy24}} / {{ans:d3_top_product_fy25}} / {{ans:d3_top_product_fy26}} |
    | July 2025 | {{ans:d3_top_product_jul25}} |
    | October 2025 | {{ans:d3_top_product_oct25}} |
    | December 2025 | {{ans:d3_top_product_dec25}} |
    | Bean Club Online, FY2026 | {{ans:d3_top_product_online_fy26}} |
    | South Congress, FY2026 | {{ans:d3_top_product_sc_fy26}} |
    | The Loop Kiosk, FY2026 | {{ans:d3_top_product_kiosk_fy26}} |

    The kiosk's {{ans:d3_top_product_kiosk_fy26}} beat {{ans:d3_kiosk_second}} by only {{ans:d3_kiosk_gap}}. With an exact tie, `TOPN` returns both rows and the measure shows both names joined by `&`, sorted A–Z.

??? why "Why the NOT ISBLANK guard?"
    For a month with no sales (say, August 2026), every product's Net Sales is blank, so every product ties for first and `TOPN` returns all of them. Without the guard you'd get a list of every product on the menu.

- [ ] `TOPN` also works as a query on its own. Run this for "top three this year":

```dax
EVALUATE
CALCULATETABLE (
    TOPN ( 3, ADDCOLUMNS ( VALUES ( Products[ProductName] ), "@Net", [Net Sales] ), [@Net] ),
    'Date'[Fiscal Year] = "FY2026"
)
ORDER BY [@Net] DESC
```

!!! check "Checkpoint B2 · top three, FY2026"
    | # | Product | Net Sales |
    |---|---|---|
    | 1 | {{ans:d3_top3_fy26_1}} | {{ans:d3_top3_fy26_1_net}} |
    | 2 | {{ans:d3_top3_fy26_2}} | {{ans:d3_top3_fy26_2_net}} |
    | 3 | {{ans:d3_top3_fy26_3}} | {{ans:d3_top3_fy26_3_net}} |

    Together, {{ans:d3_top3_fy26_share}} of FY2026 net sales.

## Part C · Labels that write themselves (7 min)

`SWITCH ( TRUE (), … )` checks conditions in order and returns the result for the first one that's true. It's DAX's readable answer to nested `IF`s.

- [ ] Run this query:

```dax
DEFINE
    MEASURE '_Measures'[Store Status] =
        VAR Growth = [Net Sales YoY %]
        RETURN
            SWITCH (
                TRUE (),
                ISBLANK ( [Net Sales] ), BLANK (),
                ISBLANK ( Growth ), "New",
                Growth >= 0.20, "Hot streak",
                Growth >= 0.05, "Steady",
                Growth >= 0, "Flat",
                "Cooling"
            )
    MEASURE '_Measures'[Report Title] =
        VAR StoreCount = COUNTROWS ( VALUES ( Stores[StoreName] ) )
        VAR StoreLabel =
            SWITCH (
                TRUE (),
                NOT ISFILTERED ( Stores ), "All stores",
                StoreCount = 1, SELECTEDVALUE ( Stores[StoreName] ),
                FORMAT ( StoreCount, "0" ) & " stores"
            )
        VAR YearLabel = SELECTEDVALUE ( 'Date'[Fiscal Year], "All years" )
        RETURN
            StoreLabel & " · " & YearLabel & " · " & FORMAT ( [Net Sales], "$#,0" ) & " net sales"
EVALUATE
CALCULATETABLE (
    SUMMARIZECOLUMNS ( Stores[StoreName], "YoY %", [Net Sales YoY %], "Store Status", [Store Status] ),
    'Date'[Fiscal Year] = "FY2026"
)
```

- [ ] Click **Update model with changes** (folder `8 · Ranking & labels`).
- [ ] Add `Store Status` to the store table.
- [ ] Add a **card** with `Report Title`. In the card's format pane, turn off the category label so only the text shows.
- [ ] Click a store in the table and pick a fiscal year in the slicer. The title changes to match.

!!! check "Checkpoint C · status board and title"
    | Store Status, FY2026 | Stores |
    |---|---|
    | Hot streak (≥ 20%) | {{ans:d3_status_hot}}: {{ans:d3_status_hot_names}} |
    | Steady (5–20%) | {{ans:d3_status_steady}} |
    | Flat (0–5%) | {{ans:d3_status_flat}} |
    | Cooling (< 0%) | {{ans:d3_status_cooling}}: {{ans:d3_status_cooling_names}} |

    | Selection | Report Title |
    |---|---|
    | nothing selected | `{{ans:d3_title_all}}` |
    | Capitol Hill, FY2026 | `{{ans:d3_title_example}}` |

    Look at who's on a "Hot streak": the two stores that opened partway through FY2025, so their prior year is short. A label is only as smart as the measure under it. That's the LFL lesson from Lab 3.2 again.

!!! tip "Titles from measures"
    Most visuals let you bind their **title** to a measure: in the format pane, **Title → Text → fx** (conditional formatting), then pick `Report Title`. Day 4 uses this so every screenshot explains itself.

## Part D · Your first DAX function (7 min)

You've written "percent change, but blank if either side is blank" once. Next week someone will need it for orders, members and margin. Write it once as a **user-defined function**, then call it everywhere.

- [ ] Open a new query tab in DAX query view and paste:

```dax
DEFINE
    FUNCTION BC.PctChange = ( newValue, oldValue ) =>
        IF (
            NOT ISBLANK ( newValue ) && NOT ISBLANK ( oldValue ),
            DIVIDE ( newValue - oldValue, oldValue )
        )
    MEASURE '_Measures'[Net Sales YoY %] = BC.PctChange ( [Net Sales], [Net Sales PY] )
EVALUATE
SUMMARIZECOLUMNS ( 'Date'[Fiscal Year], "Net Sales", [Net Sales], "YoY %", [Net Sales YoY %] )
ORDER BY 'Date'[Fiscal Year]
```

- [ ] Run it. Above `FUNCTION`, CodeLens offers **Update model: Add new function**. Above the measure it offers **Update model: Overwrite measure**.
- [ ] Click **Update model with changes** to do both at once.
- [ ] Find `BC.PctChange` in the Model explorer (Model view). The measure that uses it keeps its format string.

!!! check "Checkpoint D · same answer, reusable logic"
    | Check | You should see |
    |---|---|
    | Net Sales YoY %, FY2026 | {{ans:core_yoy_fy26}} (unchanged) |
    | Net Sales YoY %, FY2026, Capitol Hill | {{ans:d3_capitol_yoy_fy26}} |
    | Net Sales YoY %, FY2024 | blank (no prior year in the data) |

!!! note "About DAX functions"
    - **Generally available since June 2026.** Functions need a model at **compatibility level 1702** or later. If Desktop reports that your model is too old for functions, follow its prompt to upgrade.
    - **Parameters** can have optional type hints (for example `newValue : NUMERIC`) and a passing mode. By default, values are evaluated once, before the call; you can instead ask for an expression to be evaluated inside the function. We left the hints off to keep the first function minimal.
    - **Names** may contain periods. Use a prefix (`BC.`) so your functions can't collide with built-in functions or with function libraries you import later.
    - **Where they live:** in the model, alongside tables and measures, so they're saved in the `.pbix`, appear in TMDL (Day 5) and travel with the semantic model.

## Part E · Calculations on a visual (5 min)

Some calculations only make sense on one visual: "running total down *this* table", "change from the row above". **Visual calculations** are DAX that runs on the visual's own grid, after the model has done its work.

- [ ] Build a **matrix** with `Date[Year Month]` on rows and `Net Sales` in values. In the Filters pane, set `Date[Fiscal Year]` to **FY2026**.
- [ ] Select the matrix and choose **New visual calculation** on the Home ribbon. The visual calculation editor opens with a formula bar.
- [ ] Add these three, one at a time:

```dax
Running Net = RUNNINGSUM ( [Net Sales] )
```

```dax
Moving Avg 3M = MOVINGAVERAGE ( [Net Sales], 3 )
```

```dax
vs Prev Month = IF ( NOT ISBLANK ( PREVIOUS ( [Net Sales] ) ), [Net Sales] - PREVIOUS ( [Net Sales] ) )
```

!!! check "Checkpoint E · the visual does the arithmetic"
    | Row | Visual calculation | You should see |
    |---|---|---|
    | 2025-12 | Running Net | {{ans:d3_vc_running_dec25}} (= Net Sales FYTD for December) |
    | 2026-06 | Moving Avg 3M | {{ans:d3_vc_mavg3_jun26}} |
    | 2026-06 | vs Prev Month | −{{ans:d3_vc_mom_jun26_down}} (May was {{ans:d3_net_may26}}) |

!!! why "Visual calculation or measure?"
    `[Net Sales]` inside a visual calculation means *the Net Sales value in this cell of the visual*. Other visuals can't reuse a visual calculation, and it depends on the visual's sort order and axis. That's fine for presentation arithmetic like running totals and moving averages. Anything the business would call a definition (FYTD, YoY, budget variance) belongs in the model as a measure, where every report gets the same answer.

## Part F · The proof query (3 min)

One query shows your instructor, or your future self, that the day's work hangs together.

- [ ] Run it:

```dax
EVALUATE
SUMMARIZECOLUMNS (
    'Date'[Fiscal Year],
    "Net Sales", [Net Sales],
    "YoY %", [Net Sales YoY %],
    "Iced Share", [Iced Share],
    "Budget Var %", [Budget Var %],
    "Top Product", [Top Product]
)
ORDER BY 'Date'[Fiscal Year]
```

!!! check "Checkpoint F · the whole day on one ticket"
    | Fiscal Year | Net Sales | YoY % | Iced Share | Budget Var % | Top Product |
    |---|---|---|---|---|---|
    | FY2024 | {{ans:core_net_fy24}} | | {{ans:d3_iced_share_fy24}} | {{ans:d3_budget_var_pct_fy24}} | {{ans:d3_top_product_fy24}} |
    | FY2025 | {{ans:core_net_fy25}} | {{ans:d3_yoy_fy25}} | {{ans:d3_iced_share_fy25}} | {{ans:d3_budget_var_pct_fy25}} | {{ans:d3_top_product_fy25}} |
    | FY2026 | {{ans:core_net_fy26}} | {{ans:core_yoy_fy26}} | {{ans:d3_iced_share_fy26}} | {{ans:d3_budget_var_pct_fy26}} | {{ans:d3_top_product_fy26}} |

    No FY2027 row: every measure is blank there, including the guarded ones, so `SUMMARIZECOLUMNS` leaves it out. If an FY2027 row appears, one of your measures isn't guarded. Top Product is the usual suspect.

??? instructor "Teaching notes"
    - Timebox Part A. The Region-slicer question is the real lesson, and it's worth five minutes of discussion.
    - People love `Report Title`. Use it to preview Day 4's "every visual explains itself" principle.
    - If Desktop in the room is older than June 2026, Part D won't work. Demo it from the instructor machine, and have everyone keep the Lab 3.3 version of Net Sales YoY %.
    - Visual calculations: emphasise *presentation vs definition*. Someone will ask "why not do everything this way?". Answer: you can't reuse it, and you can't test it in DAX query view.

## Stretch goals

1. **More functions.** Write `BC.SafeShare = ( part, whole ) => DIVIDE ( part, whole )` and rewrite `Iced Share` and `Member Share` to call it. Then think about whether a two-line function earns its keep.
2. **RANK, the window function.** Rewrite Store Rank with `RANK ( DENSE, ALLSELECTED ( Stores[StoreName] ), ORDERBY ( [Net Sales], DESC ) )` and compare its behaviour with the Region slicer.
3. **Top product's share.** Write a measure returning the top product's share of the current Net Sales, using `TOPN` inside `CALCULATE` as a filter.

## The full Day 3 script

This is the same file as [day3-measures.dax](downloads/day3-measures.dax): every Day 3 measure in its final form, plus the function and the proof query. To catch up, paste it into DAX query view and click **Update model with changes**.

??? solution "Show the full script"
    ```dax
    // Bean Counters · Day 3 catch-up script
    // Every Day 3 measure (canonical names) plus the BC.PctChange function.
    //
    // How to use
    //   1. Open your Day 2 model. It needs Sales, Products, Stores, Members, Date (marked as a date table),
    //      Budget, Weather, the relationships from Lab 2.1 / 2.2, and a _Measures table.
    //   2. Desktop: DAX query view -> paste this whole script -> Run. The query at the bottom should return
    //      FY2024, FY2025 and FY2026.
    //   3. Click "Update model with changes" above DEFINE. Everything below is added to (or overwrites) the model.
    //   4. Set formats and display folders (Lab 3.1, Part E). A script can't set those.
    DEFINE
        // ---------------------------------------------------------------- function (Lab 3.4)
        FUNCTION BC.PctChange = ( newValue, oldValue ) =>
            IF (
                NOT ISBLANK ( newValue ) && NOT ISBLANK ( oldValue ),
                DIVIDE ( newValue - oldValue, oldValue )
            )

        // ---------------------------------------------------------------- 1 · Sales / 2 · Margin (Lab 3.1)
        MEASURE '_Measures'[Gross Sales] = SUMX ( Sales, Sales[Quantity] * Sales[UnitPrice] )
        MEASURE '_Measures'[Discounts] = SUM ( Sales[DiscountAmount] )
        MEASURE '_Measures'[Net Sales] = [Gross Sales] - [Discounts]
        MEASURE '_Measures'[Units Sold] = SUM ( Sales[Quantity] )
        MEASURE '_Measures'[Orders] = DISTINCTCOUNT ( Sales[OrderID] )
        MEASURE '_Measures'[Avg Ticket] = DIVIDE ( [Net Sales], [Orders] )
        MEASURE '_Measures'[Items per Order] = DIVIDE ( [Units Sold], [Orders] )
        MEASURE '_Measures'[COGS] = SUMX ( Sales, Sales[Quantity] * RELATED ( Products[UnitCost] ) )
        MEASURE '_Measures'[Gross Profit] = [Net Sales] - [COGS]
        MEASURE '_Measures'[Gross Margin %] = DIVIDE ( [Gross Profit], [Net Sales] )

        // ---------------------------------------------------------------- 3 · Customers / 4 · Mix (Lab 3.2)
        MEASURE '_Measures'[Member Sales] = CALCULATE ( [Net Sales], KEEPFILTERS ( Sales[MemberID] <> "GUEST" ) )
        MEASURE '_Measures'[Member Share] = DIVIDE ( [Member Sales], [Net Sales] )
        MEASURE '_Measures'[Iced Sales] = CALCULATE ( [Net Sales], KEEPFILTERS ( Products[Temperature] = "Iced" ) )
        MEASURE '_Measures'[Hot Sales] = CALCULATE ( [Net Sales], KEEPFILTERS ( Products[Temperature] = "Hot" ) )
        MEASURE '_Measures'[Iced Share] = DIVIDE ( [Iced Sales], [Iced Sales] + [Hot Sales] )
        MEASURE '_Measures'[Mobile Share] =
            DIVIDE ( CALCULATE ( [Net Sales], KEEPFILTERS ( Sales[Channel] = "Mobile Order" ) ), [Net Sales] )
        MEASURE '_Measures'[Online Sales] = CALCULATE ( [Net Sales], KEEPFILTERS ( Sales[Channel] = "Online" ) )

        // ---------------------------------------------------------------- 5 · Share of total (Lab 3.2)
        MEASURE '_Measures'[% of All Stores] =
            DIVIDE ( [Net Sales], CALCULATE ( [Net Sales], REMOVEFILTERS ( Stores ) ) )
        MEASURE '_Measures'[% of Category] =
            DIVIDE ( [Net Sales], CALCULATE ( [Net Sales], REMOVEFILTERS ( Products ), VALUES ( Products[Category] ) ) )
        MEASURE '_Measures'[% of Selected] =
            DIVIDE ( [Net Sales], CALCULATE ( [Net Sales], ALLSELECTED ( Stores ) ) )
        MEASURE '_Measures'[LFL Net Sales] =
            VAR WindowStart = DATE ( 2024, 7, 1 )
            VAR WindowEnd = DATE ( 2026, 6, 30 )
            VAR LFLStores =
                FILTER (
                    Stores,
                    Stores[OpenDate] <= WindowStart
                        && ( ISBLANK ( Stores[CloseDate] ) || Stores[CloseDate] >= WindowEnd )
                )
            RETURN
                CALCULATE ( [Net Sales], LFLStores )

        // ---------------------------------------------------------------- 6 · Time (Lab 3.3; YoY % from Lab 3.4)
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
        MEASURE '_Measures'[Net Sales YoY %] = BC.PctChange ( [Net Sales], [Net Sales PY] )
        MEASURE '_Measures'[Net Sales FYTD] = TOTALYTD ( [Net Sales], 'Date'[Date], "6-30" )
        MEASURE '_Measures'[Net Sales PYTD] =
            VAR LastSale = CALCULATE ( MAX ( Sales[OrderDate] ), REMOVEFILTERS () )
            VAR DatesWithSales = FILTER ( VALUES ( 'Date'[Date] ), 'Date'[Date] <= LastSale )
            RETURN
                CALCULATE ( [Net Sales FYTD], SAMEPERIODLASTYEAR ( DatesWithSales ) )
        MEASURE '_Measures'[Net Sales 28D] =
            CALCULATE ( [Net Sales], DATESINPERIOD ( 'Date'[Date], MAX ( 'Date'[Date] ), -28, DAY ) )
        MEASURE '_Measures'[Shipped Sales] =
            CALCULATE ( [Net Sales], USERELATIONSHIP ( Sales[ShipDate], 'Date'[Date] ) )

        // ---------------------------------------------------------------- 7 · Budget & weather (Lab 3.3)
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
        MEASURE '_Measures'[Avg High Temp] =
            CALCULATE ( AVERAGE ( Weather[HighTempF] ), TREATAS ( VALUES ( Stores[City] ), Weather[City] ) )

        // ---------------------------------------------------------------- 8 · Ranking & labels (Lab 3.4)
        MEASURE '_Measures'[Store Rank] =
            IF (
                ISINSCOPE ( Stores[StoreName] ) && NOT ISBLANK ( [Net Sales] ),
                RANKX ( ALL ( Stores[StoreName] ), [Net Sales], , DESC, DENSE )
            )
        MEASURE '_Measures'[Product Rank] =
            IF (
                ISINSCOPE ( Products[ProductName] ) && NOT ISBLANK ( [Net Sales] ),
                RANKX ( ALL ( Products[ProductName] ), [Net Sales], , DESC, DENSE )
            )
        MEASURE '_Measures'[Top Product] =
            IF (
                NOT ISBLANK ( [Net Sales] ),
                CONCATENATEX (
                    TOPN ( 1, VALUES ( Products[ProductName] ), [Net Sales] ),
                    Products[ProductName],
                    " & ",
                    Products[ProductName], ASC
                )
            )
        MEASURE '_Measures'[Store Status] =
            VAR Growth = [Net Sales YoY %]
            RETURN
                SWITCH (
                    TRUE (),
                    ISBLANK ( [Net Sales] ), BLANK (),
                    ISBLANK ( Growth ), "New",
                    Growth >= 0.20, "Hot streak",
                    Growth >= 0.05, "Steady",
                    Growth >= 0, "Flat",
                    "Cooling"
                )
        MEASURE '_Measures'[Report Title] =
            VAR StoreCount = COUNTROWS ( VALUES ( Stores[StoreName] ) )
            VAR StoreLabel =
                SWITCH (
                    TRUE (),
                    NOT ISFILTERED ( Stores ), "All stores",
                    StoreCount = 1, SELECTEDVALUE ( Stores[StoreName] ),
                    FORMAT ( StoreCount, "0" ) & " stores"
                )
            VAR YearLabel = SELECTEDVALUE ( 'Date'[Fiscal Year], "All years" )
            RETURN
                StoreLabel & " · " & YearLabel & " · " & FORMAT ( [Net Sales], "$#,0" ) & " net sales"

    // ---------------------------------------------------------------- smoke test
    EVALUATE
    SUMMARIZECOLUMNS (
        'Date'[Fiscal Year],
        "Net Sales", [Net Sales],
        "YoY %", [Net Sales YoY %],
        "Iced Share", [Iced Share],
        "Budget Var %", [Budget Var %],
        "Top Product", [Top Product]
    )
    ORDER BY 'Date'[Fiscal Year]
    ```

## What just happened

- **Ranks follow the slicers.** `ALL` on one column removes only that column's filter, so a Region slicer turns a company rank into a regional one.
- **`TOPN` + `CONCATENATEX`** turned a table into a label, with a guard for empty periods and a rule for ties.
- **Text measures** (`SWITCH ( TRUE () )`, `SELECTEDVALUE`, `FORMAT`) let the report describe its own context, so screenshots explain themselves.
- **A DAX function** packaged logic once for every measure that needs it.
- **Visual calculations** handled presentation arithmetic on one visual without adding anything to the model.

**Next:** [Day 4 · The Pour](day4.html), where these measures go onto report pages people will use.
