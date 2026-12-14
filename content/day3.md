---
title: "Day 3 · The Grind"
nav: Day 3 overview
tag: "D3"
kicker: "Day 3 · DAX · Medium roast"
subtitle: "Grind too coarse and the coffee is thin; too fine and it chokes. Today you learn how DAX thinks, then write the measures every report this week uses."
duration: 6.5 hours
---

## Today at a glance

<ul class="agenda">
<li><span class="t">09:00 – 09:40</span><span class="a"><a href="#how-dax-thinks">How DAX thinks</a></span><span class="d">Measures vs calculated columns, row context, iterators, filter context</span></li>
<li><span class="t">09:40 – 10:00</span><span class="a"><a href="#dax-query-view-your-test-bench">DAX query view: your test bench</a></span><span class="d">EVALUATE, DEFINE MEASURE and CodeLens. You'll prove every number before you put it on a page.</span></li>
<li><span class="t">10:00 – 11:00</span><span class="a"><a href="lab-3-1.html">Lab 3.1 · First pull</a></span><span class="d">A column vs a measure, the core sales measures, members and baskets, formats and folders</span></li>
<li class="brk"><span class="t">11:00 – 11:15</span><span class="a">Break</span></li>
<li><span class="t">11:15 – 11:50</span><span class="a"><a href="#calculate-the-context-changer">CALCULATE: the context changer</a></span><span class="d">Filter arguments, REMOVEFILTERS, ALLSELECTED, KEEPFILTERS, context transition</span></li>
<li><span class="t">11:50 – 12:30</span><span class="a"><a href="lab-3-2.html">Lab 3.2 · Dialing in</a> (Parts A–C)</span><span class="d">The column that lied, iced vs hot, channels and members</span></li>
<li class="brk"><span class="t">12:30 – 13:15</span><span class="a">Lunch</span></li>
<li><span class="t">13:15 – 13:50</span><span class="a"><a href="lab-3-2.html#part-d-shares-of-a-total-20-min">Lab 3.2 · Dialing in</a> (Parts D–E)</span><span class="d">Shares of a total, like-for-like stores</span></li>
<li><span class="t">13:50 – 14:20</span><span class="a"><a href="#time-intelligence">Time intelligence</a></span><span class="d">What a date table must be, fiscal years, the partial-period trap</span></li>
<li><span class="t">14:20 – 15:30</span><span class="a"><a href="lab-3-3.html">Lab 3.3 · The roast log</a></span><span class="d">Last year, fiscal YTD, rolling 28 days, ship dates, budget and weather</span></li>
<li class="brk"><span class="t">15:30 – 15:45</span><span class="a">Break</span></li>
<li><span class="t">15:45 – 15:55</span><span class="a"><a href="#ranking-functions-and-visual-calculations">Ranking, functions and visual calculations</a></span><span class="d">RANKX, TOPN, user-defined functions, calculations that live on a visual</span></li>
<li><span class="t">15:55 – 16:35</span><span class="a"><a href="lab-3-4.html">Lab 3.4 · House specials</a></span><span class="d">Store and product ranks, top product, labels, your first DAX function, visual calculations</span></li>
<li><span class="t">16:35 – 16:45</span><span class="a"><a href="#knowledge-check">Knowledge check &amp; wrap</a></span></li>
</ul>

By the end of today you can:

- choose between a measure and a calculated column, and say what each costs ([Lab 3.1](lab-3-1.html))
- prove a measure in DAX query view before it reaches a report ([Lab 3.1](lab-3-1.html), then every lab)
- predict what an iterator such as `SUMX` does, and spot context transition when it happens ([Lab 3.2](lab-3-2.html))
- use `CALCULATE` to replace, keep and remove filters, and pick the right denominator for a share ([Lab 3.2](lab-3-2.html))
- build year-over-year, fiscal year-to-date and rolling measures that stay honest at the edges of your data ([Lab 3.3](lab-3-3.html))
- reach a table through an inactive relationship (`USERELATIONSHIP`) or no relationship at all (`TREATAS`) ([Lab 3.3](lab-3-3.html))
- rank, write self-updating labels, and package repeated logic as a DAX function ([Lab 3.4](lab-3-4.html))

## How DAX thinks

DAX (Data Analysis Expressions) is the formula language of the semantic model: the tables, relationships and measures behind every report. It looks like Excel formulas, which helps on day one and hurts on day two. Excel formulas point at **cells**. DAX formulas work on **tables and columns**, and the result depends on **where the formula is evaluated**.

### Measures vs calculated columns

You can write DAX in two places, and the choice matters more than any function you'll learn today.

| | Calculated column | Measure |
|---|---|---|
| Computed | At refresh, once per row | At query time, once per cell of a visual |
| Stored | Yes, in the model (costs memory) | No, only the formula is stored |
| Reacts to slicers and filters | No. The value is fixed after refresh. | Yes. That's the point. |
| Evaluated in | **Row context** (one row at a time) | **Filter context** (whatever the visual and slicers select) |
| Good for | Slicing and grouping by a value, like a price band or "is weekend" | Every number you aggregate: totals, ratios, comparisons |

The rule of thumb: **if you'll put it on an axis, slicer or filter, it might be a column. If you'll put it in the Values well, it's a measure.** And if it can be done in Power Query, a column belongs there instead (Day 1's upstream rule).

!!! pitfall "Implicit measures"
    Drag a numeric column like `Sales[Quantity]` into a visual and Power BI creates *Sum of Quantity* for you. That's an **implicit measure**. It works, but you can't reuse it, rename it in one place or format it consistently. It also breaks features like calculation groups. In Lab 3.1 you'll write **explicit** measures and hide the raw numeric columns, so report authors use your definitions and not their own.

### Row context and iterators

A **row context** means "the current row". A calculated column has one automatically. So do **iterators**, the functions ending in **X** (`SUMX`, `AVERAGEX`, `MAXX`, `COUNTX`, `RANKX`…), which walk a table one row at a time.

```dax
Gross Sales = SUMX ( Sales, Sales[Quantity] * Sales[UnitPrice] )
```

Read it aloud: *for each row of `Sales` (in the current filter context), multiply quantity by price, then add up the results.* `SUM ( Sales[Quantity] ) * SUM ( Sales[UnitPrice] )` would multiply two totals instead, which gives a different and wrong number.

Inside a row context you can follow a relationship **towards the one side** with `RELATED`:

```dax
COGS = SUMX ( Sales, Sales[Quantity] * RELATED ( Products[UnitCost] ) )
```

!!! why "Row context does not filter anything"
    This is the single most important sentence of the day. A row context lets you *read* the current row's values. It does **not** filter other tables. A calculated column in `Stores` that says `SUMX ( Sales, … )` sees *all* sales on every row, not that store's sales. You'll watch this happen in Lab 3.2, Part A, and fix it with context transition.

### Filter context

Every cell in a visual is computed under a **filter context**: the filters from the visual's rows and columns, slicers, page and report filters, and anything `CALCULATE` adds. Filters land on dimension tables and **flow along relationships** from the one side to the many side, into the fact table. The measure then aggregates only the fact rows that survive.

<figure class="diagram">
<svg viewBox="0 0 760 300" role="img" aria-label="Four dimension tables, Date, Products, Stores and Members, each carry a filter. The filters flow along relationships into the Sales fact table, and the measure aggregates only the rows that match all four filters.">
<defs><marker id="ar3" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--copper)"/></marker></defs>
<rect x="20" y="20" width="200" height="74" rx="12" fill="var(--surface)" stroke="var(--line-2)"/>
<text x="120" y="44" text-anchor="middle" font-weight="700" font-size="13" fill="var(--ink)">Date</text>
<rect x="44" y="56" width="152" height="24" rx="12" fill="var(--surface-2)" stroke="var(--copper)"/>
<text x="120" y="72" text-anchor="middle" font-family="var(--font-mono)" font-size="11" fill="var(--copper)">Fiscal Year = FY2026</text>
<rect x="540" y="20" width="200" height="74" rx="12" fill="var(--surface)" stroke="var(--line-2)"/>
<text x="640" y="44" text-anchor="middle" font-weight="700" font-size="13" fill="var(--ink)">Products</text>
<rect x="564" y="56" width="152" height="24" rx="12" fill="var(--surface-2)" stroke="var(--copper)"/>
<text x="640" y="72" text-anchor="middle" font-family="var(--font-mono)" font-size="11" fill="var(--copper)">Temperature = Iced</text>
<rect x="20" y="206" width="200" height="74" rx="12" fill="var(--surface)" stroke="var(--line-2)"/>
<text x="120" y="230" text-anchor="middle" font-weight="700" font-size="13" fill="var(--ink)">Stores</text>
<rect x="44" y="242" width="152" height="24" rx="12" fill="var(--surface-2)" stroke="var(--copper)"/>
<text x="120" y="258" text-anchor="middle" font-family="var(--font-mono)" font-size="11" fill="var(--copper)">Region = South</text>
<rect x="540" y="206" width="200" height="74" rx="12" fill="var(--surface)" stroke="var(--line-2)"/>
<text x="640" y="230" text-anchor="middle" font-weight="700" font-size="13" fill="var(--ink)">Members</text>
<rect x="564" y="242" width="152" height="24" rx="12" fill="var(--surface-2)" stroke="var(--line-2)"/>
<text x="640" y="258" text-anchor="middle" font-family="var(--font-mono)" font-size="11" fill="var(--muted)">no filter</text>
<rect x="290" y="104" width="180" height="92" rx="14" fill="var(--code-bg)"/>
<text x="380" y="130" text-anchor="middle" font-weight="700" font-size="14" fill="#f3e6d4">Sales</text>
<text x="380" y="152" text-anchor="middle" font-family="var(--font-mono)" font-size="11" fill="#f3e6d4">rows matching</text>
<text x="380" y="168" text-anchor="middle" font-family="var(--font-mono)" font-size="11" fill="#f3e6d4">ALL active filters</text>
<text x="380" y="184" text-anchor="middle" font-family="var(--font-mono)" font-size="11" fill="#e8b27a">→ [Net Sales]</text>
<path d="M220 72 C 260 80, 270 110, 288 128" stroke="var(--copper)" stroke-width="2.5" fill="none" marker-end="url(#ar3)"/>
<path d="M540 72 C 500 80, 490 110, 472 128" stroke="var(--copper)" stroke-width="2.5" fill="none" marker-end="url(#ar3)"/>
<path d="M220 236 C 260 228, 270 196, 288 178" stroke="var(--copper)" stroke-width="2.5" fill="none" marker-end="url(#ar3)"/>
<path d="M540 236 C 500 228, 490 196, 472 178" stroke="var(--line-2)" stroke-width="2" stroke-dasharray="5 4" fill="none" marker-end="url(#ar3)"/>
<text x="262" y="120" text-anchor="end" font-size="10" fill="var(--muted)">1 → *</text>
<text x="498" y="120" font-size="10" fill="var(--muted)">1 → *</text>
<text x="380" y="262" text-anchor="middle" font-size="11" fill="var(--ink-2)">Filters live on dimensions and flow one → many.</text>
<text x="380" y="278" text-anchor="middle" font-size="11" fill="var(--ink-2)">The measure only ever sees the fact rows that survive.</text>
</svg>
<figcaption>One cell of a matrix: "Iced drinks, South region, FY2026". Change any filter and the same measure gives a different, still correct, number. That is what a measure is.</figcaption>
</figure>

### VAR, RETURN and DIVIDE

Two habits make DAX readable and safe:

```dax
Gross Margin % =
VAR Profit = [Net Sales] - [COGS]
VAR Revenue = [Net Sales]
RETURN
    DIVIDE ( Profit, Revenue )
```

- **`VAR … RETURN`** names intermediate results. Each variable is evaluated **once**, in the context where it's defined. That makes formulas faster and easier to debug: change the last line to `RETURN Profit` to inspect a step.
- **`DIVIDE ( a, b )`** returns BLANK when `b` is zero or blank instead of an error. Use it for every ratio.

## DAX query view: your test bench

Writing a measure straight into a visual and squinting at the result is how wrong numbers reach executives. **DAX query view** (the fourth icon down the left edge of Desktop) lets you run a query, see a table of results, and only then add the measure to the model.

```dax
DEFINE
    MEASURE '_Measures'[Net Sales] = [Gross Sales] - [Discounts]
EVALUATE
SUMMARIZECOLUMNS (
    'Date'[Fiscal Year],
    "Net Sales", [Net Sales],
    "Orders", [Orders]
)
ORDER BY 'Date'[Fiscal Year]
```

- **`EVALUATE`** runs a table expression and shows the result. Every query needs at least one.
- **`DEFINE MEASURE`** creates a measure that exists only for this query, so you can experiment safely.
- **`SUMMARIZECOLUMNS`** is the function a table visual uses behind the scenes: group by some columns, compute some measures, drop rows where every measure is blank.
- **CodeLens** links are the small clickable labels above each definition: **Update model: Add new measure**, or **Update model: Overwrite measure** if it already exists. Click one to make the measure real. **Update model with changes**, above `DEFINE`, applies every new or changed definition in the block at once.

!!! tip "Quick queries"
    Right-click a table in the **Data** pane of DAX query view to get ready-made queries, such as showing the top rows or defining all of a table's measures. "Define all measures" is the fastest way to read, copy or review someone else's model.

## CALCULATE: the context changer

`CALCULATE` evaluates an expression **in a modified filter context**. It's the only function (with its table twin `CALCULATETABLE`) that can change the filter context, and almost every interesting measure uses it.

```dax
Iced Sales = CALCULATE ( [Net Sales], Products[Temperature] = "Iced" )
```

Read it aloud: *Net Sales, with the Temperature filter set to Iced.* The filter argument `Products[Temperature] = "Iced"` is shorthand. DAX expands it to `FILTER ( ALL ( Products[Temperature] ), Products[Temperature] = "Iced" )`: *remove any existing filter on Temperature, then apply this one.* That **replace** behaviour is usually what you want, and occasionally a surprise. Lab 3.2 shows both.

| Modifier | What it does to the filter context | Typical use |
|---|---|---|
| `Column = value` (boolean) | **Replaces** filters on that column | Iced only, Online only |
| `KEEPFILTERS ( Column = value )` | **Intersects** with existing filters on that column | A subset measure that should go blank on rows outside the subset |
| `REMOVEFILTERS ( Table or Column )` | Removes filters | The denominator of a "% of total" |
| `ALL ( Table or Column )` | As a filter argument, the same as `REMOVEFILTERS`. As a table function, returns all rows. | Ranking over every store |
| `ALLSELECTED ( Table or Column )` | Restores the filters from *outside* the visual (slicers, page filters) | "% of what the user selected" |
| `VALUES ( Column )` | Keeps the currently visible values (handy for putting one filter back after removing many) | % of category |
| `USERELATIONSHIP ( col1, col2 )` | Activates an inactive relationship for this calculation | Sales by ship date |
| `TREATAS ( table, column )` | Applies values as if there were a relationship | Weather by store city |
| `FILTER ( table, condition )` | A table of rows used as a filter. Powerful, but slower when it iterates a big table. | Conditions involving several columns or measures |

### Context transition

When `CALCULATE` runs **inside a row context**, it turns the current row into an equivalent filter. That's **context transition**. You rarely write that `CALCULATE` yourself: every measure reference is wrapped in an invisible one. So context transition happens whenever you **reference a measure** inside an iterator or a calculated column.

```dax
Lifetime Net = [Net Sales]
```

As a calculated column in `Stores`, this returns each store's own lifetime sales. Read it aloud: *take this store row, turn it into a filter on `Stores`, let that filter flow into `Sales`, then compute Net Sales.* The same column written as a raw `SUMX ( Sales, … )` returns the company total on every row. Context transition is powerful. It's also why calling a measure while iterating a large table can be slow.

## Time intelligence

Time intelligence functions (`TOTALYTD`, `SAMEPERIODLASTYEAR`, `DATEADD`, `DATESINPERIOD` and friends) shift and stretch the dates in the filter context. They're only as good as your date table.

**What the date table must be** (you built it on Day 2):

1. **Contiguous**: every day from the first to the last, no gaps, even on days with no sales.
2. **Covers whole years** of your data. Ours runs from 1 Jan 2024 to 31 Dec 2026.
3. **Marked as a date table**, with a unique **Date** column of type *Date*.
4. Related to each fact through a date column (`Sales[OrderDate]` active, `Sales[ShipDate]` inactive).

**Fiscal years.** Bean Counter's year ends on 30 June, so FY2026 runs from 1 Jul 2025 to 30 Jun 2026. Year-to-date functions take a year-end date as text:

```dax
Net Sales FYTD = TOTALYTD ( [Net Sales], 'Date'[Date], "6-30" )
```

!!! pitfall "The edges of your data"
    The date table runs to December 2026, but sales stop on 30 June 2026. Ask for "last year" at the *Year = 2026* level and a naive measure compares six months of 2026 with **all twelve** months of 2025. The YoY looks like a collapse. The same edge makes FY2025's growth look spectacular: the data starts in January 2024, so FY2024 holds only six months. Lab 3.3 builds measures that compare only dates that have sales, and teaches you to check coverage before quoting a growth rate.

| Function | Returns | Example question |
|---|---|---|
| `TOTALYTD ( expr, dates, "6-30" )` | expr from the fiscal year start to the last date in context | Sales so far this fiscal year? |
| `SAMEPERIODLASTYEAR ( dates )` | The visible dates shifted back one year | Same period last year? |
| `DATEADD ( dates, -1, MONTH )` | Visible dates shifted by any interval | Last month? Last quarter? |
| `DATESINPERIOD ( dates, end, -28, DAY )` | A window of dates ending at a date | Rolling 28 days? |
| `DATESBETWEEN ( dates, start, end )` | Dates between two dates | A custom window |

!!! note "Calendar-based time intelligence (preview)"
    Power BI is previewing **calendar-based time intelligence**: you define calendars (Gregorian, fiscal, retail 4-4-5, week-based) on the date table, and functions like `TOTALYTD` take the calendar instead of a date column and year-end string. When you use a calendar, you don't pass a year-end date. It's a preview, so this course teaches the classic pattern, which works everywhere.

## Ranking, functions and visual calculations

Three tools finish the day, each solving a different "I keep writing the same thing" problem.

**Ranking.** `RANKX ( ALL ( Stores[StoreName] ), [Net Sales] )` ranks the current store against every store. `TOPN ( 1, VALUES ( Products[ProductName] ), [Net Sales] )` returns the best-selling product as a table, which `CONCATENATEX` can turn into text.

**User-defined functions (UDFs).** You can define your own reusable DAX functions in the model. They've been generally available since June 2026 and need compatibility level 1702 or later. Write the logic once, then call it from any measure:

```dax
DEFINE
    FUNCTION BC.PctChange = ( newValue, oldValue ) =>
        IF (
            NOT ISBLANK ( newValue ) && NOT ISBLANK ( oldValue ),
            DIVIDE ( newValue - oldValue, oldValue )
        )
```

Function names can contain periods, so prefix your organisation's functions (`BC.`) to keep them apart from built-ins and from libraries you import.

**Visual calculations** are DAX calculations that live **on a visual**, not in the model. They work on the visual's own grid of rows and columns, with functions like `RUNNINGSUM`, `MOVINGAVERAGE` and `PREVIOUS`. Use them for presentation arithmetic that only one visual needs, such as "running total down this table" or "change from the previous row". Business definitions everyone should share belong in the model as measures.

## Knowledge check

??? question "1. A colleague adds a calculated column `Sales[Line Net]` and builds every visual on *Sum of Line Net*. The numbers are right. What would you change, and why?"
    Replace it with an explicit measure, `Net Sales = SUMX ( Sales, Sales[Quantity] * Sales[UnitPrice] - Sales[DiscountAmount] )` (or the `[Gross Sales] - [Discounts]` version), then delete the column. The column stores a value for every one of the {{ans:d1_rows_clean}} rows, costing memory and refresh time. The measure computes the same totals at query time. Report authors also get one named, formatted definition instead of an implicit *Sum of*.

??? question "2. In a matrix with `Products[Temperature]` on rows, `Iced Sales = CALCULATE ( [Net Sales], Products[Temperature] = "Iced" )` shows the same number on the Hot, Iced and N/A rows. Why, and what's the fix?"
    The boolean filter **replaces** the existing filter on `Temperature` (the matrix row), so every row computes "all iced sales". Wrap it in `KEEPFILTERS` so the new filter **intersects** with the row: the Iced row shows iced sales and the other rows go blank.

??? question "3. Why does a calculated column `Stores[Lifetime Net] = [Net Sales]` give each store its own total, when `SUMX ( Sales, … )` in the same column gives the company total on every row?"
    The measure reference triggers **context transition**: an implicit `CALCULATE` turns the current store row into a filter on `Stores`, which flows to `Sales`. The raw `SUMX` only has a row context, and a row context doesn't filter anything, so it iterates every sales row.

??? question "4. Your YoY % for calendar 2026 shows {{ans:d3_naive_yoy_2026}}, but the business grew. What happened?"
    The date table runs to December 2026 while sales stop on 30 June 2026. At the year level, `SAMEPERIODLASTYEAR` shifts *all* of 2026 back to all of 2025, so six months are compared with twelve. Restrict the comparison to dates that have sales (Lab 3.3, Part C), or filter the report to dates up to the last sale.

??? question "5. You need "% of the stores the user picked in the Region slicer". REMOVEFILTERS or ALLSELECTED?"
    `ALLSELECTED ( Stores )`. `REMOVEFILTERS ( Stores )` ignores the slicer too, giving "% of all stores". `ALLSELECTED` removes only the filters coming from the visual itself (its rows) and keeps the ones from outside it (the slicer).

??? question "6. `Weather` has no relationship to `Stores`. How can Avg High Temp still change when you pick a store?"
    `TREATAS ( VALUES ( Stores[City] ), Weather[City] )` takes the cities of the visible stores and applies them as a filter on `Weather[City]`, as if a relationship existed. Pick Capitol Hill and the measure averages Seattle's weather (Lab 3.3, Part H).

## Wrap and catch-up

**Done today:** a `_Measures` table holding every core measure, organised in display folders, each one tested in DAX query view, plus your first DAX function. Save as `BeanCounter_Day3.pbix`.

**Behind?** Day 4 needs every Day 3 measure. Download the catch-up script, **[day3-measures.dax](downloads/day3-measures.dax)** (it's also in `BeanCounter.zip` under `extras\`):

1. Open your Day 2 model and check that it has a `_Measures` table. No model yet? Build the minimum described in the [Day 2 wrap](day2.html#wrap-and-catch-up), starting from the clean files in [Lab 2.1, Part A](lab-2-1.html#part-a-pick-your-starting-point-10-min).
2. Open **DAX query view**, paste the whole script and click **Run**. The test query at the bottom should return three fiscal years.
3. Click **Update model with changes** above `DEFINE`. Every measure and the `BC.PctChange` function are added to the model.
4. Set formats and display folders as in [Lab 3.1, Part E](lab-3-1.html#part-e-format-and-file-10-min). The script can't set those for you.

The same script is printed in full at the end of [Lab 3.4](lab-3-4.html#the-full-day-3-script).
