---
title: "DAX cookbook"
nav: DAX cookbook
tag: "REF"
kicker: "Reference · DAX"
subtitle: "The DAX patterns you'll reach for again and again, sorted by the problem they solve, each with its gotcha and the lab that teaches it."
---

Every snippet uses the course model and the measure names from Day 3. Put measures in the `_Measures` table, and test them in **DAX query view** first ([testing templates](#testing-in-dax-query-view)).

**Jump to:** [Context](#evaluation-context-in-one-table) · [Base measures](#base-measures) · [Filtered](#filtered-measure) · [Ratio of total](#ratio-of-total) · [Ignore a filter](#ignore-a-filter) · [Keep a filter](#keep-a-filter) · [Time intelligence](#time-intelligence) · [Inactive](#inactive-relationship) · [TREATAS](#virtual-relationship-treatas) · [Blank below](#show-blank-below-a-level) · [Ranking](#ranking-and-top-n) · [Segments](#segmentation) · [Titles](#dynamic-titles) · [Distinct counts](#distinct-count-with-conditions) · [New vs returning](#new-vs-returning-members) · [Running total](#running-total) · [Functions](#user-defined-functions) · [Visual calcs](#visual-calculations) · [Testing](#testing-in-dax-query-view) · [Quick reference](#function-quick-reference) · [Errors](#common-errors-decoded) · [Conventions](#formatting-conventions)

## Evaluation context in one table

| | Row context | Filter context |
|---|---|---|
| **What it is** | "The current row." Lets an expression read a column's value for that row. | The set of filters active when a measure is evaluated |
| **Created by** | Calculated columns, and iterators: `SUMX`, `AVERAGEX`, `FILTER`, `ADDCOLUMNS`, `RANKX`… | Visual rows, columns and axes, slicers, the filter pane, `CALCULATE` arguments, RLS |
| **Does it filter anything?** | **No.** On its own it filters nothing. | **Yes.** It filters tables and flows across relationships from the one side to the many side. |
| **Typical mistake** | Expecting a calculated column like `= SUM ( Sales[Quantity] )` to give the row's quantity. It gives the grand total on every row. | Forgetting that each matrix cell is evaluated with *that cell's* filters, so totals aren't sums of rows |
| **Bridge** | **Context transition**: `CALCULATE`, or any measure reference (which wraps an implicit `CALCULATE`), turns the current row into filters | |

**What `CALCULATE` does, in order:**

1. Evaluates its filter arguments in the *original* context.
2. If there's a row context, performs **context transition**: the current row becomes filters.
3. Applies modifiers (`REMOVEFILTERS`, `ALL…`, `USERELATIONSHIP`, `CROSSFILTER`, `KEEPFILTERS`).
4. Applies the filter arguments. Each one **replaces** existing filters on the same columns, unless it's wrapped in `KEEPFILTERS`, which intersects instead. Explicit filters override filters that came from context transition.
5. Evaluates the expression in the new filter context.

**Taught in** [Lab 3.1 · Part B](lab-3-1.html) (row context and iterators) and [Lab 3.2 · Part A](lab-3-2.html) (context transition).

## Base measures

Everything else builds on these.

```dax
Gross Sales = SUMX ( Sales, Sales[Quantity] * Sales[UnitPrice] )
Discounts = SUM ( Sales[DiscountAmount] )
Net Sales = [Gross Sales] - [Discounts]
Units Sold = SUM ( Sales[Quantity] )
Orders = DISTINCTCOUNT ( Sales[OrderID] )
Avg Ticket = DIVIDE ( [Net Sales], [Orders] )
COGS = SUMX ( Sales, Sales[Quantity] * RELATED ( Products[UnitCost] ) )
Gross Profit = [Net Sales] - [COGS]
Gross Margin % = DIVIDE ( [Gross Profit], [Net Sales] )
```

*Read `Gross Sales` aloud:* for each sales line, multiply quantity by price, then add up the results.

!!! check "Sanity ticket"
    | Measure | All time |
    |---|---|
    | Net Sales | {{ans:core_net}} |
    | Orders | {{ans:core_orders}} |
    | Avg Ticket | {{ans:core_avg_ticket}} |
    | Gross Margin % | {{ans:core_gm}} |

**Gotchas:**

- `SUMX` with `RELATED` walks from the many side (`Sales`) to the one side (`Products`). Going the other way needs `RELATEDTABLE`.
- **Always use `DIVIDE`** for ratios. It returns blank instead of an error when the denominator is zero or blank.

**Taught in** [Lab 3.1 · Part C](lab-3-1.html).

## Filtered measure

*"Net sales, but only iced drinks."* Add a filter inside `CALCULATE`, wrapped in `KEEPFILTERS`.

```dax
Iced Sales = CALCULATE ( [Net Sales], KEEPFILTERS ( Products[Temperature] = "Iced" ) )
Hot Sales = CALCULATE ( [Net Sales], KEEPFILTERS ( Products[Temperature] = "Hot" ) )
Iced Share = DIVIDE ( [Iced Sales], [Iced Sales] + [Hot Sales] )
Online Sales = CALCULATE ( [Net Sales], KEEPFILTERS ( Sales[Channel] = "Online" ) )
Mobile Share =
DIVIDE ( CALCULATE ( [Net Sales], KEEPFILTERS ( Sales[Channel] = "Mobile Order" ) ), [Net Sales] )
```

*Read `Iced Sales` aloud:* net sales, keeping only the iced rows of whatever is already selected.

**Gotchas:**

- Without `KEEPFILTERS`, the filter *replaces* any existing filter on `Products[Temperature]`. See [Keep a filter](#keep-a-filter).
- Filter on the narrowest column you can. A filter on a whole table, `FILTER ( Products, … )`, is slower and behaves differently.

**Taught in** [Lab 3.2 · Parts B–C](lab-3-2.html).

## Ratio of total

*"What share of the chain does this store make?"* Divide by the same measure with some filters removed.

```dax
% of All Stores =
DIVIDE ( [Net Sales], CALCULATE ( [Net Sales], REMOVEFILTERS ( Stores ) ) )

% of Category =
DIVIDE ( [Net Sales], CALCULATE ( [Net Sales], REMOVEFILTERS ( Products ), VALUES ( Products[Category] ) ) )

% of Selected =
DIVIDE ( [Net Sales], CALCULATE ( [Net Sales], ALLSELECTED ( Stores ) ) )
```

*Read `% of All Stores` aloud:* this row's net sales, divided by net sales with every store filter removed.

| Want the denominator to… | Use |
|---|---|
| ignore every filter on stores, slicers included | `REMOVEFILTERS ( Stores )` (or `ALL ( Stores )`) |
| ignore products but keep the current category | `REMOVEFILTERS ( Products ), VALUES ( Products[Category] )` |
| respect the slicer, ignore the visual's own rows | `ALLSELECTED ( Stores )` |
| ignore everything except one column | `ALLEXCEPT ( Stores, Stores[Region] )` |

**Gotcha:** `REMOVEFILTERS ( Stores[StoreName] )` clears that one column only. If the visual groups by `Stores[City]`, the city filter survives, and the "total" is the city's. Remove filters from the whole table unless you mean a single column.

**Taught in** [Lab 3.2 · Part D](lab-3-2.html).

## Ignore a filter

*"Show the chain total on every row."* *"Compare each store with the chain average."*

```dax
Chain Avg Ticket = CALCULATE ( [Avg Ticket], REMOVEFILTERS ( Stores ) )

Ticket vs Chain = DIVIDE ( [Avg Ticket] - [Chain Avg Ticket], [Chain Avg Ticket] )
```

**Gotcha:** `ALL` and `REMOVEFILTERS` both clear filters inside `CALCULATE`. Only `ALL` also works as a *table function*, as in `FILTER ( ALL ( Stores ), … )`. To say "ignore", use `REMOVEFILTERS`: the name says it.

**Taught in** [Lab 3.2 · Part D](lab-3-2.html).

## Keep a filter

*"Iced sales, but blank when the user has selected Hot."* By default, a filter argument in `CALCULATE` **replaces** any existing filter on the same column. `KEEPFILTERS` **intersects** with it instead. Compare a plain version with the course's [`Iced Sales`](#filtered-measure):

```dax
Iced Sales Plain = CALCULATE ( [Net Sales], Products[Temperature] = "Iced" )
```

| Matrix row (Temperature) | `Iced Sales Plain` | `Iced Sales` (with `KEEPFILTERS`) |
|---|---|---|
| Hot | iced total (the Hot filter is replaced) | blank (Hot ∩ Iced is nothing) |
| Iced | iced total | iced total |
| N/A | iced total | blank |

**Gotcha:** neither is "right". Use `KEEPFILTERS` for "the iced part of what's on screen". Leave it off for "iced, whatever is on screen". Name it so the next person knows which.

**Taught in** [Lab 3.2 · Part B](lab-3-2.html).

## Time intelligence

**Prerequisites:** a Date table with **one row per day, no gaps, whole years**, **marked as a date table** and related to `Sales[OrderDate]`, with **Auto date/time** off. [Lab 2.1](lab-2-1.html) sets all of this up.

Sales stop on {{ans:d1_last_order_date}}, but the Date table runs to December 2026. So the course's `Net Sales PY` keeps only the dates up to the last sale before it shifts them back a year:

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

Net Sales YoY % = BC.PctChange ( [Net Sales], [Net Sales PY] )

Net Sales FYTD = TOTALYTD ( [Net Sales], 'Date'[Date], "6-30" )

Net Sales PYTD =
VAR LastSale = CALCULATE ( MAX ( Sales[OrderDate] ), REMOVEFILTERS () )
VAR DatesWithSales = FILTER ( VALUES ( 'Date'[Date] ), 'Date'[Date] <= LastSale )
RETURN
    CALCULATE ( [Net Sales FYTD], SAMEPERIODLASTYEAR ( DatesWithSales ) )

Net Sales 28D =
CALCULATE ( [Net Sales], DATESINPERIOD ( 'Date'[Date], MAX ( 'Date'[Date] ), -28, DAY ) )
```

*Read `Net Sales PY` aloud:* keep the dates in context up to the last sale, shift them back a year, and compute net sales there.

`BC.PctChange` is the course's own function, built in Lab 3.4 ([below](#user-defined-functions)). Until then, `DIVIDE ( [Net Sales YoY], [Net Sales PY] )` returns the same numbers.

!!! check "Check your measures against these"
    | Fiscal year | Net Sales | YoY % |
    |---|---|---|
    | FY2025 | {{ans:core_net_fy25}} | (half a year of history only) |
    | FY2026 | {{ans:core_net_fy26}} | {{ans:core_yoy_fy26}} |

**Gotchas:**

- The `"6-30"` argument is the fiscal **year-end**. Leave it out and `TOTALYTD` restarts on 1 January. If your locale rejects `"6-30"`, write `"30 June"`.
- **The naive version**, `CALCULATE ( [Net Sales], SAMEPERIODLASTYEAR ( 'Date'[Date] ) )`, shifts all of 2026 on a `2026` row, including months with no sales yet. Six months get compared with twelve ([Lab 3.3 · Part B](lab-3-3.html)).
- **Partial history.** Data starts in January 2024, so FY2024 has only six months. FY2025's YoY % compares twelve months with six and looks spectacular. Say so on the report, or start YoY at FY2026.
- **Future dates.** The guard keeps `Net Sales PY` and `Net Sales YoY` blank after the last sale, not −100%. `Net Sales 28D` still trails off into July.
- `DATEADD ( 'Date'[Date], -1, YEAR )` behaves like `SAMEPERIODLASTYEAR`, and can also shift by `QUARTER`, `MONTH` or `DAY`.
- **Calendar-based time intelligence** (calendars defined on the model, so functions understand fiscal and retail weeks) is **in preview** in late 2026. The course uses the classic functions above.

**Taught in** [Lab 3.3 · Parts B–E](lab-3-3.html).

## Inactive relationship

*"Sales by the date they shipped, not the date they were ordered."* The `Date → Sales[ShipDate]` relationship exists but is inactive. Switch it on for one calculation:

```dax
Shipped Sales =
CALCULATE ( [Net Sales], USERELATIONSHIP ( Sales[ShipDate], 'Date'[Date] ) )
```

*Read it aloud:* net sales, with the Date table filtering by ship date instead of order date.

!!! check "Proof it works"
    | Month | Net Sales | Shipped Sales |
    |---|---|---|
    | July 2026 | (blank: no orders) | {{ans:ref_shipped_jul26}} |

    Online orders placed at the end of June 2026 ship in July.

**Gotchas:**

- `USERELATIONSHIP` works only on a relationship that already exists in the model, and only inside `CALCULATE`.
- While it's active, the `OrderDate` relationship is off, for that calculation only.
- Microsoft's docs also warn that it can fail when row-level security is defined on a table in that relationship.

**Taught in** [Lab 3.3 · Part F](lab-3-3.html).

## Virtual relationship (TREATAS)

*"Average temperature where the selected stores are."* `Weather` isn't related to `Stores`, because City isn't unique per store (Seattle has three). `TREATAS` applies the store filter's cities to `Weather[City]` on the fly:

```dax
Avg High Temp =
CALCULATE ( AVERAGE ( Weather[HighTempF] ), TREATAS ( VALUES ( Stores[City] ), Weather[City] ) )
```

*Read it aloud:* treat the cities of the stores in context as a filter on `Weather[City]`, then average the highs.

!!! check "Spot check"
    Filter to **South Congress** (Austin) and **July 2025**: `Avg High Temp` = {{ans:ref_austin_jul25_high}} °F. Without `TREATAS` you'd get the eight-city average whatever store is selected.

**Gotchas:**

- The Date filter reaches `Weather` through its own relationship, so time slicers work as normal.
- The online shop's city is Seattle, so it borrows Seattle's weather.
- Missing city-days are left out of the average.

**Taught in** [Lab 3.3 · Part H](lab-3-3.html).

## Show blank below a level

*"Budget is planned by category and month. Don't pretend we know it per product or per day."* `Budget` relates to `Products` on Category. So a product row would show its **whole category's** budget, and a day row would show the whole month's budget on the 1st. Blank them out:

```dax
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
```

*Read `Budget Amount` aloud:* if the visual groups by product, subcategory or day, show nothing; otherwise add up the budget.

**Gotchas:**

- Guard the variance too. `[Net Sales] - BLANK()` is just `[Net Sales]`, so an unguarded `Budget Var` would report a product's whole sales as "variance".
- `ISINSCOPE` is true when the visual *groups by* that column. A **slicer** on one product doesn't group, so it slips through. Use `ISFILTERED ( Products[ProductName] )` if you need to catch slicers too.

**Taught in** [Lab 3.3 · Part G](lab-3-3.html).

## Ranking and top N

```dax
Store Rank =
IF (
    ISINSCOPE ( Stores[StoreName] ) && NOT ISBLANK ( [Net Sales] ),
    RANKX ( ALL ( Stores[StoreName] ), [Net Sales], , DESC, DENSE )
)

// variant: rank only among the stores the slicer leaves visible
Store Rank (Selected) =
IF (
    ISINSCOPE ( Stores[StoreName] ),
    RANKX ( ALLSELECTED ( Stores[StoreName] ), [Net Sales], , DESC, DENSE )
)

// variant: the newer RANK function (window-function family)
Product Rank (RANK) =
IF (
    ISINSCOPE ( Products[ProductName] ),
    RANK ( DENSE, ALLSELECTED ( Products[ProductName] ), ORDERBY ( [Net Sales], DESC ) )
)

Top Product =
IF (
    NOT ISBLANK ( [Net Sales] ),
    CONCATENATEX (
        TOPN ( 1, VALUES ( Products[ProductName] ), [Net Sales] ),
        Products[ProductName],
        " & ",
        Products[ProductName], ASC
    )
)
```

*Read `Store Rank` aloud:* on a store row with sales, rank its net sales against all stores, highest first.

!!! check "Spot check"
    In a table of stores filtered to **FY2026**, `Store Rank` = 1 is **{{ans:ref_top_store_fy26}}** with {{ans:ref_top_store_fy26_net}}.

**Gotchas:**

- `ALL` ranks against every store; `ALLSELECTED`, against the stores left in the slicer. Pick on purpose.
- Without the `ISINSCOPE` guard, the **total row** gets rank 1, because it beats every store.
- `NOT ISBLANK ( [Net Sales] )` gives closed and unopened stores no rank, instead of last place.
- `TOPN` returns **ties**, so `Top Product` may list two names. That's why it uses `CONCATENATEX`, not `MAXX`.
- For a plain "top 5" visual, the filter pane's **Top N** filter is easier.

**Taught in** [Lab 3.4 · Parts A–B](lab-3-4.html).

## Segmentation

**Static** segments, which never change with filters, belong in a column, ideally built in Power Query. In DAX:

```dax
Price Band =
SWITCH (
    TRUE (),
    Products[ListPrice] < 5, "Under $5",
    Products[ListPrice] < 15, "$5 to $15",
    "$15 and up"
)
```

**Dynamic** segments depend on the filters ("members by spend *in the selected period*"). They need a small disconnected table of bands, and a measure:

```dax
Spend Bands =
DATATABLE (
    "Band", STRING, "Min Spend", CURRENCY, "Max Spend", CURRENCY,
    {
        { "Light", 0, 50 },
        { "Regular", 50, 250 },
        { "Devoted", 250, 1000000 }
    }
)

Members in Band =
VAR _min = MIN ( 'Spend Bands'[Min Spend] )
VAR _max = MAX ( 'Spend Bands'[Max Spend] )
RETURN
    COUNTROWS (
        FILTER (
            CALCULATETABLE ( VALUES ( Sales[MemberID] ), Sales[MemberID] <> "GUEST" ),
            VAR _spend = [Net Sales]
            RETURN _spend >= _min && _spend < _max
        )
    )
```

Put `'Spend Bands'[Band]` on an axis and `Members in Band` in the values.

**Gotchas:**

- `SWITCH ( TRUE (), … )` tests conditions top to bottom and stops at the first true one, so order matters.
- Sort the `Band` column by a band-order column, or the bands sort alphabetically.

**Related:** `SWITCH ( TRUE (), … )` also drives `Store Status` in [Lab 3.4 · Part C](lab-3-4.html).

## Dynamic titles

*"The title should say what's selected."* Write a text measure, then use it as the visual's title:

1. **Format visual → General → Title**.
2. Click the **fx** button next to the title text, and pick the measure as the field value.

Lab 3.4 builds a simpler `Report Title`. This richer version lists up to three selected stores by name:

```dax
Selection Title =
VAR _storeCount = COUNTROWS ( VALUES ( Stores[StoreName] ) )
VAR _stores =
    SWITCH (
        TRUE (),
        NOT ISFILTERED ( Stores[StoreName] ), "All stores",
        _storeCount <= 3, CONCATENATEX ( VALUES ( Stores[StoreName] ), Stores[StoreName], ", ", Stores[StoreName], ASC ),
        FORMAT ( _storeCount, "0" ) & " stores"
    )
VAR _year = SELECTEDVALUE ( 'Date'[Fiscal Year], "All years" )
RETURN
    "Net Sales · " & _stores & " · " & _year
```

**Gotcha:** `SELECTEDVALUE` returns its fallback when *several* values are selected, not only when none are. `ISFILTERED` tells "nothing selected" apart from "several selected".

**Taught in** [Lab 3.4 · Part C](lab-3-4.html).

## Distinct count with conditions

```dax
Buying Members =
CALCULATE ( DISTINCTCOUNT ( Sales[MemberID] ), Sales[MemberID] <> "GUEST" )

Iced Drinkers = CALCULATE ( [Buying Members], Products[Temperature] = "Iced" )

Regulars =
COUNTROWS (
    FILTER (
        CALCULATETABLE ( VALUES ( Sales[MemberID] ), Sales[MemberID] <> "GUEST" ),
        [Orders] >= 10
    )
)
```

`Regulars` counts members with ten or more tickets in the current context. All time, that's {{ans:ref_regulars}}.

**Gotcha:** `[Orders]` inside `FILTER` is a measure reference. It triggers context transition, so it's evaluated *per member*. Write `DISTINCTCOUNT ( Sales[OrderID] )` there instead and you get the grand total for every member, and a wrong answer.

**Builds on** [Lab 3.1 · Part D](lab-3-1.html) (members) and [Lab 3.2 · Part A](lab-3-2.html) (context transition).

## New vs returning members

*"How many members bought for the first time this month?"* A member is new in a period if their first-ever purchase falls inside it.

```dax
New Members =
VAR _periodStart = MIN ( 'Date'[Date] )
RETURN
    COUNTROWS (
        FILTER (
            CALCULATETABLE ( VALUES ( Sales[MemberID] ), Sales[MemberID] <> "GUEST" ),
            CALCULATE ( MIN ( Sales[OrderDate] ), REMOVEFILTERS ( 'Date' ) ) >= _periodStart
        )
    )

Returning Members = [Buying Members] - [New Members]
```

**Gotchas:**

- `REMOVEFILTERS ( 'Date' )` looks back over all time for each member's first purchase, but other filters stay. With a store selected, "new" means *new to that store*. To mean "new to Bean Counter", remove the store filter too: `REMOVEFILTERS ( 'Date', Stores )`.
- For "joined the programme in the period", use `Members[JoinDate]` with `TREATAS ( VALUES ( 'Date'[Date] ), Members[JoinDate] )`.

**Builds on** [Lab 3.2](lab-3-2.html).

## Running total

```dax
Net Sales Running Total =
VAR _last = MAX ( 'Date'[Date] )
RETURN
    CALCULATE ( [Net Sales], FILTER ( ALL ( 'Date' ), 'Date'[Date] <= _last ) )
```

**Gotcha:** this runs from the very first date in the model. To restart every fiscal year, use `Net Sales FYTD`. For a running total on one visual only, a visual calculation is simpler ([below](#visual-calculations)).

**Related:** [Lab 3.3 · Part D](lab-3-3.html) (fiscal YTD) and [Lab 3.4 · Part E](lab-3-4.html) (`RUNNINGSUM`).

## User-defined functions

DAX **user-defined functions** became generally available in June 2026. The model needs compatibility level 1702 or later. Write the logic once, then call it from any measure. Define and test it in DAX query view:

```dax
DEFINE
    FUNCTION BC.PctChange = ( newValue, oldValue ) =>
        IF (
            NOT ISBLANK ( newValue ) && NOT ISBLANK ( oldValue ),
            DIVIDE ( newValue - oldValue, oldValue )
        )

EVALUATE
    { BC.PctChange ( 110, 100 ) }
```

The query returns `0.1`. Click the CodeLens **Update model: Add new function** above the definition to save it. Then call it like a built-in function, as `Net Sales YoY %` does in [Time intelligence](#time-intelligence).

**Gotchas:**

- Names may contain periods, so prefix your functions (`BC.`) to keep them apart from built-ins.
- The guard returns blank when either value is missing, instead of −100% for a period with no sales.
- By default, parameters are evaluated in the caller's filter context before the call, just as a `VAR` would be.
- You can declare parameter types, for example `( newValue : NUMERIC, oldValue : NUMERIC )`.
- In TMDL, a function looks like `function BC.PctChange = (newValue, oldValue) => …`.

**Taught in** [Lab 3.4 · Part D](lab-3-4.html).

## Visual calculations

Visual calculations are DAX that runs **on the visual's own result grid**, not on the model. Select a visual → **New visual calculation**, and refer to the fields on the visual by name:

```dax
Running Net Sales = RUNNINGSUM ( [Net Sales] )
Moving Avg 3M = MOVINGAVERAGE ( [Net Sales], 3 )
vs Prior Period = [Net Sales] - PREVIOUS ( [Net Sales] )
```

**Gotchas:**

- They live in that one visual and can't be reused elsewhere.
- They see only the visual. "Previous" is the previous row *on the visual*: the previous month only if the axis is months, none missing.
- No button? Check **File → Options and settings → Options → Preview features** in your version.

**Taught in** [Lab 3.4 · Part E](lab-3-4.html).

## Testing in DAX query view

DAX query view (the fourth icon on Desktop's left rail) is your test bench. Three templates cover most needs.

**1. What does a measure return, sliced one way?**

```dax
EVALUATE
    SUMMARIZECOLUMNS (
        'Date'[Fiscal Year],
        "Net Sales", [Net Sales],
        "Orders", [Orders],
        "Avg Ticket", [Avg Ticket]
    )
ORDER BY 'Date'[Fiscal Year]
```

You should get {{ans:ref_fy_rows}} rows: FY2024 ({{ans:core_net_fy24}}, six months), FY2025 ({{ans:core_net_fy25}}) and FY2026 ({{ans:core_net_fy26}}). FY2027 exists in the Date table but doesn't appear, because `SUMMARIZECOLUMNS` drops rows where every measure is blank.

**2. Try a measure before it exists.**

```dax
DEFINE
    MEASURE '_Measures'[Discount Rate] =
        DIVIDE ( [Discounts], [Gross Sales] )

EVALUATE
    SUMMARIZECOLUMNS (
        'Date'[Fiscal Year],
        TREATAS ( { "FY2025", "FY2026" }, 'Date'[Fiscal Year] ),
        "Net Sales", [Net Sales],
        "Discount Rate", [Discount Rate]
    )
```

When it's right, click the CodeLens **Update model: Add new measure** (or **Update model: Overwrite measure** if it already exists).

**3. Assert things that must always be true.**

```dax
EVALUATE
    {
        ( "Net minus (Gross minus Discounts), should be 0", [Net Sales] - ( [Gross Sales] - [Discounts] ) ),
        ( "Sales rows", COUNTROWS ( Sales ) ),
        ( "Sales lines with no product", COUNTROWS ( FILTER ( Sales, ISBLANK ( RELATED ( Products[ProductID] ) ) ) ) + 0 )
    }
```

Expect `0`, {{ans:d1_rows_clean}} and `0`. (`COUNTROWS` of an empty table is blank, not zero, hence the `+ 0`.)

DAX query view keeps its tabs with the report, so save these queries in the file. To list what's in the model, `EVALUATE INFO.VIEW.MEASURES ()` returns every measure with its expression.

## Function quick reference

| Family | Functions you'll use | For |
|---|---|---|
| **Aggregation** | `SUM`, `AVERAGE`, `MIN`, `MAX`, `COUNTROWS`, `DISTINCTCOUNT` | Adding up a column in the current filter context |
| **Iterators** | `SUMX`, `AVERAGEX`, `MAXX`, `MINX`, `COUNTX`, `CONCATENATEX`, `RANKX` | Row-by-row expressions, then aggregate |
| **Filter modifiers** | `CALCULATE`, `CALCULATETABLE`, `REMOVEFILTERS`, `ALL`, `ALLEXCEPT`, `ALLSELECTED`, `KEEPFILTERS` | Changing the filter context |
| **Table** | `FILTER`, `VALUES`, `DISTINCT`, `ADDCOLUMNS`, `SUMMARIZECOLUMNS`, `TOPN`, `DATATABLE`, `UNION`, `EXCEPT` | Building or narrowing tables |
| **Relationships** | `RELATED`, `RELATEDTABLE`, `USERELATIONSHIP`, `CROSSFILTER`, `TREATAS` | Walking, switching or faking relationships |
| **Time intelligence** | `TOTALYTD`, `DATESYTD`, `SAMEPERIODLASTYEAR`, `DATEADD`, `DATESINPERIOD`, `PARALLELPERIOD`, `ENDOFMONTH` | Shifting and accumulating periods over a marked Date table |
| **Information** | `ISINSCOPE`, `ISFILTERED`, `HASONEVALUE`, `SELECTEDVALUE`, `ISBLANK`, `USERPRINCIPALNAME` | Asking about the context, or who's looking |
| **Logical** | `IF`, `SWITCH`, `COALESCE`, `AND`, `OR`, `NOT`, `IN`, `&&` | Branching |
| **Math & text** | `DIVIDE`, `ROUND`, `FORMAT`, `CONCATENATE` / `&`, `UPPER`, `LEFT`, `CONTAINSSTRING` | Arithmetic and labels |
| **Window** | `RANK`, `ROWNUMBER`, `WINDOW`, `OFFSET`, `INDEX` with `ORDERBY` and `PARTITIONBY` | Positional calculations over a sorted table |
| **Visual calculations** | `RUNNINGSUM`, `MOVINGAVERAGE`, `PREVIOUS`, `NEXT`, `FIRST`, `LAST`, `COLLAPSE`, `EXPAND` | Calculations on a visual's grid |
| **Model metadata** | `INFO.VIEW.TABLES`, `INFO.VIEW.COLUMNS`, `INFO.VIEW.MEASURES`, `INFO.VIEW.RELATIONSHIPS` | Documenting a model from DAX query view |

## Common errors, decoded

| You see… | It means | Fix |
|---|---|---|
| *A table of multiple values was supplied where a single value was expected.* | Something that returns a table (a column reference, `VALUES`, `FILTER`) is used where one value is needed, and the context has more than one row | Aggregate it (`MAX`, `SUM`), use `SELECTEDVALUE ( col, fallback )`, or list the values with `CONCATENATEX` |
| *A single value for column … cannot be determined.* | A **measure** refers to a bare column, `Sales[Quantity]`, with no row context to pick a row | Wrap it in an aggregation or an iterator |
| *A circular dependency was detected.* | Usually two calculated columns in one table that use `CALCULATE` and so depend on each other. Or a relationship built on a calculated column that refers to the other table. | Move the column to Power Query, or limit what the transition sees with `REMOVEFILTERS` on the other column |
| *The column … either doesn't exist or doesn't have a relationship to any table available in the current context.* | `RELATED` with no relationship, or used from the one side towards the many side, or a typo | Check the relationship exists and is active, or use `RELATEDTABLE` / `LOOKUPVALUE` |
| Time-intelligence measure returns **blank** | Date table not marked, no relationship to the Date table you're filtering, or the visual uses a date column from `Sales` instead of `'Date'` | Mark the table, relate it, and always slice by `'Date'` columns |
| Totals don't equal the sum of the rows | Not an error. The total cell has *its own* filter context (all rows at once). Ratios and distinct counts never add up. | If you need sum-of-rows, iterate: `SUMX ( VALUES ( Stores[StoreName] ), [Your Measure] )` |
| Measure is **slow** | A big table iterated with a complex expression inside, `FILTER` on whole tables, or `IF` branches evaluated for millions of rows | Filter columns, not tables. Use `VAR` to compute once. Check with Performance analyzer and DAX query view ([Lab 4.4](lab-4-4.html)). |

More symptoms and fixes: [Troubleshooting](troubleshooting.html#dax).

## Formatting conventions

The course follows these. Pick a house style and stick to it.

- **Measures have no table prefix; columns always do.** `[Net Sales]` is a measure and `Sales[Quantity]` is a column, readable at a glance. Never write `Sales[Net Sales]`.
- **Measure names are business words in Title Case**, with units where it helps: `Gross Margin %`, `Net Sales 28D`. No prefixes like `m_`, and no `Measure1`.
- **One home for measures:** a `_Measures` table, grouped into **display folders** (`1 · Sales` to `8 · Ranking & labels`). Give each measure a **description**; it shows as a tooltip in the field list.
- **Name variables clearly.** The labs use plain names (`LastSale`). Some patterns here use an underscore (`_lastSale`), so variables can't be mistaken for measures. Pick one style per model.
- **Layout:** one function argument per line once a formula gets long, closing parenthesis aligned with the function name, spaces inside parentheses. DAX query view has **Format query** for messy DAX.
- **Set the format string on the measure** (currency, percentage, thousands separator), so every visual inherits it.
- **Comment the why, not the what:** `// fiscal year ends 30 June` beats `// TOTALYTD`.
- **Hide what report authors shouldn't use:** key columns, and the columns that measures already summarise.
