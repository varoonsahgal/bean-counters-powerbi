---
title: "Glossary"
nav: Glossary
tag: "REF"
kicker: "Reference · Words"
subtitle: "The vocabulary of the week, A to Z, in plain English. Each entry links to where the course teaches it."
---

<p class="glossary-nav"><a href="#a">A</a> · <a href="#b">B</a> · <a href="#c">C</a> · <a href="#d">D</a> · <a href="#e">E</a> · <a href="#f">F</a> · <a href="#g">G</a> · <a href="#h">H</a> · <a href="#i">I</a> · <a href="#k">K</a> · <a href="#l">L</a> · <a href="#m">M</a> · <a href="#o">O</a> · <a href="#p">P</a> · <a href="#q">Q</a> · <a href="#r">R</a> · <a href="#s">S</a> · <a href="#t">T</a> · <a href="#u">U</a> · <a href="#v">V</a> · <a href="#w">W</a> · <a href="#y">Y</a></p>

## A {#a}

Advanced Editor
:   The Power Query window that shows a whole query as M code (**Home → Advanced Editor**). Use it to fix a hard-coded path or read what the buttons wrote. [Day 1](day1.html#power-query-the-shaping-engine)

Alt text
:   A short description of a visual that screen readers read aloud. It can come from a measure, so it stays current. [Lab 4.4](lab-4-4.html)

Append
:   Stacking tables with the same columns on top of each other, like SQL `UNION ALL`. *Combine Files* is an append over a folder. [Lab 1.1](lab-1-1.html)

App
:   A packaged, versioned bundle of reports and dashboards, published from a workspace to an audience. The front door for most report consumers. [Day 5](day5.html), [Lab 5.2](lab-5-2.html)

Applied steps
:   The list of recorded transformations in a Power Query query. Each step is one M expression. Click a step to see the data at that point. [Lab 1.1](lab-1-1.html)

Audience
:   A group of people inside an app who see a chosen subset of its content. One app can serve finance and store managers differently. [Lab 5.2](lab-5-2.html)

Auto date/time
:   A Desktop option that quietly builds a hidden date table for every date column. Turn it off and build one proper Date table instead. [Lab 2.1](lab-2-1.html), [Troubleshooting](troubleshooting.html#auto-date)

## B {#b}

Bidirectional filtering
:   A relationship that filters both ways, from the many side back to the one side too Occasionally useful; often the cause of ambiguity and slow models. [Day 2](day2.html)

Blank row
:   The *(Blank)* item a dimension gains when fact rows have keys it doesn't contain. A data-quality signal, not decoration. [Troubleshooting](troubleshooting.html#blank-row), [Lab 2.4](lab-2-4.html)

Bookmark
:   A saved state of a report page (filters, slicers, visibility, selection) that a button can restore. The basis of toggles and guided stories. [Lab 4.3](lab-4-3.html)

## C {#c}

CALCULATE
:   The DAX function that computes an expression under different filters from the ones on screen, by adding, replacing or removing them. Nearly every interesting measure uses it. [Lab 3.2](lab-3-2.html), [DAX cookbook](ref-dax.html#evaluation-context-in-one-table)

Calculated column
:   A DAX column computed row by row at refresh time and stored in the model. Prefer Power Query for columns. Use DAX when the logic needs the model, such as relationships. [Lab 3.1](lab-3-1.html)

Calculated table
:   A table defined by a DAX expression, such as the `CALENDAR`-based Date table. [Lab 2.1](lab-2-1.html)

Capacity
:   Dedicated service computing power that an organisation buys, sized in Fabric F SKUs (F2, F64…). On F64 or larger, Free users can view shared content. [Day 1](day1.html#licensing-in-one-table-late-2026)

Cardinality
:   Two meanings. (1) For a **relationship**: one-to-many, one-to-one or many-to-many. (2) For a **column**: how many distinct values it has, which is the main driver of model size. [Day 2](day2.html), [Lab 2.3](lab-2-3.html)

CodeLens
:   The small clickable links above a query in DAX query view, such as **Update model: Add new measure**. They save what you tested to the model. [Lab 3.1](lab-3-1.html)

Column profiling
:   Power Query's column quality, distribution and profile panes (**View** tab). They read the top 1,000 rows unless you switch to the entire data set. [Lab 1.1](lab-1-1.html)

Composite model
:   A model that mixes storage modes, for example imported history plus a DirectQuery table, or local tables added to a published model. [Day 1](day1.html#getting-data-in)

Conditional formatting
:   Colours, icons or data bars that change with a value, such as red when a store is behind budget. [Lab 4.1](lab-4-1.html)

Context transition
:   When the current row becomes a filter, inside `CALCULATE` or any measure reference. It's why `[Orders]` inside `FILTER ( VALUES ( Sales[MemberID] ), … )` counts per member. [Lab 3.2](lab-3-2.html)

Cross-filter direction
:   Which way filters flow across a relationship: *Single* (the one side filters the many side) or *Both*. Single is the default and the safe choice. [Lab 2.1](lab-2-1.html)

Cross-highlight
:   The default interaction: selecting a data point shades the rest of the other visuals instead of filtering them. Change it with *Edit interactions*. [Troubleshooting](troubleshooting.html#highlight)

Custom function (M)
:   A Power Query query whose body is a function, such as `(fileName as text) => …`, reused across queries. [M cheat sheet](ref-m.html#custom-functions)

## D {#d}

Dashboard
:   A single canvas of tiles pinned from one or more reports. It exists only in the service, and it's different from a report. [Day 1](day1.html#the-power-bi-landscape)

Data gateway
:   The *on-premises data gateway*: software inside your network that lets the service refresh from sources it can't reach, like local files or an on-premises SQL Server. [Lab 5.2](lab-5-2.html), [Troubleshooting](troubleshooting.html#gateway)

Dataflow
:   Power Query that runs in the service and saves its output for many models to reuse. *Dataflow Gen2* is the Fabric version, which writes to destinations such as a lakehouse. [Day 5](day5.html)

DAX
:   Data Analysis Expressions, the formula language of semantic models: measures, calculated columns and tables, security rules and queries. [Day 3](day3.html)

DAX query view
:   The Desktop view where you test DAX before it goes in the model. `EVALUATE` returns a table, `DEFINE MEASURE` tries out a measure, and a click saves it. [Lab 3.1](lab-3-1.html), [DAX cookbook](ref-dax.html#testing-in-dax-query-view)

Date table
:   A table with one row per day, no gaps and whole years, **marked as a date table** and related to the facts. Time intelligence needs it. [Lab 2.1](lab-2-1.html)

Deployment pipeline
:   A service feature that promotes content through stages (development, test, production), with rules that swap data sources per stage. Needs Premium Per User or capacity. [Day 5](day5.html)

Dimension table
:   A table that describes things (stores, products, members, dates) and is used to filter and group. The "one" side of relationships. [Day 2](day2.html)

DirectQuery
:   A storage mode where data stays in the source and every visual sends it a query. Always fresh, but only as fast as the source. [Day 1](day1.html#getting-data-in)

Direct Lake
:   A Fabric storage mode that loads Delta tables from OneLake straight into memory: close to Import speed, without a scheduled import. [Day 1](day1.html#getting-data-in)

Display folder
:   A folder that organises measures and columns in the field list. Purely cosmetic, and very helpful. [Lab 3.1](lab-3-1.html)

Drill-through
:   Right-click a data point to jump to a detail page filtered to that item, such as from a store's bar to that store's page. [Lab 4.2](lab-4-2.html)

Dual
:   A storage mode for dimension tables in composite models. The engine uses the imported copy or the source, whichever suits the query. [Day 1](day1.html#getting-data-in)

## E {#e}

Enable load
:   The per-query setting that decides whether a Power Query result becomes a model table. Untick it for staging queries. [Lab 1.3](lab-1-3.html)

Endorsement
:   Labelling content **Promoted** (the owner recommends it) or **Certified** (an authorised reviewer vouches for it), so people can find the trustworthy version. [Day 5](day5.html)

## F {#f}

Fabric
:   Microsoft's analytics platform. Power BI is one part, alongside data engineering, warehousing and real-time tools, all storing data in OneLake. See *Capacity*. [Day 1](day1.html#licensing-in-one-table-late-2026)

Fact table
:   A table of events or measurements (sales lines, budget amounts, daily weather), with keys to dimensions and numbers to add up. The "many" side. [Day 2](day2.html)

Field parameter
:   A special table that lets report users switch which field or measure a visual shows, using a slicer. Created with **Modeling → New parameter → Fields**. [Lab 4.3](lab-4-3.html)

Filter context
:   The filters in force when a measure is calculated: from the visual, slicers, the filter pane, `CALCULATE` and security. [Lab 3.1](lab-3-1.html), [DAX cookbook](ref-dax.html#evaluation-context-in-one-table)

Fiscal year
:   Bean Counter's financial year runs **1 July – 30 June**, named for the year it ends in. FY2026 is July 2025 to June 2026. [Data dictionary](data.html#date)

Fixed decimal number
:   Power Query's type for money (`Currency.Type`): exactly four decimal places, so totals have no floating-point surprises. [Lab 1.1](lab-1-1.html)

Formula.Firewall
:   The Power Query error raised when one query combines sources whose privacy levels haven't been set. [Troubleshooting](troubleshooting.html#formula-firewall)

## G {#g}

Grain
:   What one row of a table represents: "one sales line", or "one store × category × month". Decide it first. Mixed grains in one table cause most double-counting. [Day 2](day2.html)

Group By
:   Collapsing many rows into one per key, with aggregations, in Power Query (`Table.Group`) or SQL. [Lab 1.2](lab-1-2.html)

## H {#h}

Hierarchy
:   An ordered set of columns (Year → Quarter → Month → Date) that visuals can drill up and down. [Lab 2.1](lab-2-1.html)

## I {#i}

Implicit measure
:   The automatic sum Power BI creates when you drop a numeric column on a visual. It can't be reused or formatted in one place, so write explicit measures. [Lab 3.1](lab-3-1.html)

Import mode
:   The default storage mode: data is copied into the model's compressed in-memory engine at refresh time. Fastest to query, and supports all of DAX. [Day 1](day1.html#getting-data-in)

Inactive relationship
:   A relationship that exists but doesn't filter until a measure switches it on with `USERELATIONSHIP`. Drawn as a dashed line. In this course: `'Date'` to `Sales[ShipDate]`. [Lab 2.1](lab-2-1.html), [Lab 3.3](lab-3-3.html)

Incremental refresh
:   A policy that splits a table into date partitions and refreshes only the recent ones, keeping the history. Driven by the `RangeStart` / `RangeEnd` parameters. [Lab 5.3](lab-5-3.html)

Iterator
:   A DAX function that works through a table one row at a time, then combines the results: `SUMX`, `AVERAGEX`, `RANKX`, `FILTER`… [Lab 3.1](lab-3-1.html)

## K {#k}

KEEPFILTERS
:   A `CALCULATE` modifier that adds a filter on top of what's already selected, instead of replacing it. [Lab 3.2](lab-3-2.html), [DAX cookbook](ref-dax.html#keep-a-filter)

## L {#l}

Lakehouse
:   A Fabric item that stores data as files and Delta tables in OneLake, queryable with Spark and SQL. [Day 5](day5.html)

Like-for-like (LFL)
:   Comparing only stores that traded in both periods, so openings and closures don't masquerade as growth. [Lab 3.2](lab-3-2.html)

Live connection
:   A report connected to a semantic model that's already published. You can build visuals and report-level measures, but you can't change the model. [Day 1](day1.html#getting-data-in)

Locale
:   The conventions for reading dates and numbers (dd/mm or mm/dd, decimal point or comma). Set it to match the **source**. [Lab 1.2](lab-1-2.html), [M cheat sheet](ref-m.html#locale-say-what-the-source-means)

## M {#m}

M
:   The Power Query formula language: functional, case-sensitive, written as `let … in` expressions. [M cheat sheet](ref-m.html)

Many-to-many relationship
:   A relationship where the key repeats on both sides, like `Products[Category]` to `Budget[Category]`. Legitimate for facts at different grains, and a red flag anywhere else. [Lab 2.2](lab-2-2.html)

Mark as date table
:   Telling the model which table and column are the calendar, so time-intelligence functions work and auto date/time steps aside. [Lab 2.1](lab-2-1.html)

Matrix
:   A table visual with row and column groups that can expand and subtotal, like an Excel pivot table. [Lab 4.1](lab-4-1.html)

Measure
:   A named calculation, such as `Net Sales`, worked out for every cell of a visual from the filters in force. The way to put numbers on visuals. [Lab 3.1](lab-3-1.html)

Merge
:   A join in Power Query: bringing in columns from another table by matching keys (left outer, inner, anti…). [M cheat sheet](ref-m.html#merge-and-check-for-orphans)

My workspace
:   Your personal area in the service. Fine for drafts, wrong for anything shared. [Lab 5.2](lab-5-2.html)

## O {#o}

Object-level security (OLS)
:   Security that hides whole tables or columns from a role, rather than filtering rows. [Day 5](day5.html)

OneLake
:   The single, organisation-wide data lake under Microsoft Fabric. Lakehouses, warehouses and Direct Lake models keep their data there. [Day 5](day5.html)

## P {#p}

Parameter
:   A named Power Query value (like `DataFolder`) that queries reference, so a path or setting changes in one place. [Lab 1.1](lab-1-1.html)

PBIP
:   *Power BI Project*: a report saved as a folder of text files (TMDL for the model, PBIR for the report) instead of one `.pbix`, so Git can track it. [Lab 5.3](lab-5-3.html)

PBIR
:   The folder-based JSON report format inside a PBIP: one file per page and visual. The default report format in 2026. [Lab 5.3](lab-5-3.html)

PBIX
:   The single-file Power BI Desktop format, holding queries, model, data and report together. [Lab 1.1](lab-1-1.html)

Performance analyzer
:   A Desktop pane that times each visual, split into DAX query, visual display and other. It lets you copy the query. [Lab 4.4](lab-4-4.html)

Power Query
:   The data-shaping engine in Power BI, Excel, dataflows and Fabric. You click; it records M. [Day 1](day1.html#power-query-the-shaping-engine)

Power Query Online
:   Power Query in the browser (dataflows, web model editing). It shows step folding indicators, which Desktop doesn't. [Lab 1.4](lab-1-4.html)

Premium Per User (PPU)
:   A per-person licence that unlocks Premium features (larger models, more refreshes, deployment pipelines) without buying capacity. Everyone you share with needs PPU too. [Day 1](day1.html#licensing-in-one-table-late-2026)

Privacy levels
:   *Private*, *Organizational* or *Public* labels on data sources. They control whether Power Query may send data from one source to another. [M cheat sheet](ref-m.html#privacy-levels-and-the-formulafirewall)

Pro
:   The standard per-person Power BI licence for sharing and collaborating in workspaces. [Day 1](day1.html#licensing-in-one-table-late-2026)

## Q {#q}

Query diagnostics
:   Power Query's recorder (**Tools → Diagnose Step**) that shows what was sent to the source. The second way to check folding. [Lab 1.4](lab-1-4.html)

Query folding
:   Power Query translating your steps into the source's own language (usually SQL), so the source does the work. Files never fold. [Day 1](day1.html#upstream-thinking-and-query-folding), [Lab 1.4](lab-1-4.html)

## R {#r}

RangeStart / RangeEnd
:   The two case-sensitive Date/Time parameters that incremental refresh fills in for each partition. Filter with `>=` on one and `<` on the other. [Lab 5.3](lab-5-3.html), [M cheat sheet](ref-m.html#parameters)

Reference (query)
:   A new query that starts from another query's output, so fixes flow downstream. Compare *Duplicate*, which copies the steps. [Lab 1.3](lab-1-3.html)

Referential integrity
:   Every key in a fact table exists in its dimension. Broken integrity shows up as blank rows. [Lab 2.4](lab-2-4.html)

Relationship
:   A link between a column in one table and a column in another, along which filters flow. Defined in Model view. [Lab 2.1](lab-2-1.html)

Report
:   Pages of interactive visuals built on one semantic model. [Day 4](day4.html)

Report page tooltip
:   A small report page shown when you hover over a data point, instead of the default tooltip. [Lab 4.2](lab-4-2.html)

Roche's Maxim
:   Shape data as early as you can, and as late as you must: "Data should be transformed as far upstream as possible, and as far downstream as necessary." [Day 1](day1.html#upstream-thinking-and-query-folding)

Row context
:   "The current row", present in calculated columns and iterators. It lets a formula read that row's values. On its own, it doesn't filter anything. [Lab 3.1](lab-3-1.html)

Row-level security (RLS)
:   Roles with DAX rules that limit which rows a viewer sees, such as a regional manager seeing only their region. Static (hard-coded) or dynamic (`USERPRINCIPALNAME`). [Lab 5.1](lab-5-1.html)

## S {#s}

Scheduled refresh
:   A service setting that re-imports a model's data at set times. [Lab 5.2](lab-5-2.html)

Semantic model
:   The tables, relationships, measures and security that reports are built on. Formerly called a *dataset*. [Day 1](day1.html#the-power-bi-landscape)

Sensitivity label
:   A Microsoft Purview classification (such as *Confidential*) applied to Power BI content. It can follow data exported to Office files. [Day 5](day5.html)

Slicer
:   An on-canvas visual for filtering the page. [Day 4](day4.html)

Snowflake schema
:   A star schema where some dimensions are split into a chain of tables. `RegionManagers → Stores` is a small, deliberate one. [Day 2](day2.html)

Sort by column
:   Telling a text column to sort by another column, such as `Month` by `Month Number`. [Lab 2.1](lab-2-1.html)

Staging query
:   A Power Query query that does shared preparation for others to reference, with *Enable load* off. [Lab 1.3](lab-1-3.html)

Star schema
:   Fact tables in the middle, dimension tables around them, one-to-many relationships between. The shape VertiPaq and DAX are designed for. [Day 2](day2.html)

Storage mode
:   Where a table's data lives when a visual asks for it: Import, DirectQuery, Dual or Direct Lake. [Day 1](day1.html#getting-data-in)

Subscription
:   A scheduled email of a report page or dashboard snapshot, with a link back to the live report. [Lab 5.2](lab-5-2.html)

## T {#t}

Theme
:   A JSON file that sets a report's colours, fonts and default formatting in one go. [Lab 4.1](lab-4-1.html)

TMDL
:   *Tabular Model Definition Language*: a readable text format for a whole semantic model (tables, measures, relationships, roles). Used in PBIP folders and Desktop's TMDL view. [Lab 5.3](lab-5-3.html)

Tooltip
:   The pop-up shown when you hover over a data point. It can be the default list of values or a custom report page. [Lab 4.2](lab-4-2.html)

TREATAS
:   A DAX function that applies the values of one column as a filter on another: a *virtual relationship*. Used to filter `Weather` by store city. [DAX cookbook](ref-dax.html#virtual-relationship-treatas)

## U {#u}

Unpivot
:   Turning columns into rows, such as thirty month columns into one `Month` column and one value column. [Lab 1.3](lab-1-3.html)

User-defined function (UDF)
:   A reusable DAX function stored in the model, written as `FUNCTION Name = ( params ) => expression`. Generally available since June 2026. [Lab 3.4](lab-3-4.html), [DAX cookbook](ref-dax.html#user-defined-functions)

USERELATIONSHIP
:   A `CALCULATE` modifier that switches on an inactive relationship for one calculation. [DAX cookbook](ref-dax.html#inactive-relationship)

USERPRINCIPALNAME
:   A DAX function that returns the signed-in user's sign-in name (UPN). The key to dynamic RLS. [Lab 5.1](lab-5-1.html)

## V {#v}

VAR
:   A named value inside a DAX expression, calculated once where it's defined. It makes measures readable, and often faster. [Lab 3.1](lab-3-1.html)

VertiPaq
:   The engine that holds Import-mode data in memory, column by column, compressed. Columns with fewer distinct values compress better. [Lab 2.3](lab-2-3.html)

View Native Query
:   The right-click option on a Power Query step that shows the SQL sent to the source. Greyed out means the step didn't fold, or the connector won't say. [Lab 1.4](lab-1-4.html)

Visual calculation
:   DAX that runs on one visual's result grid, with functions like `RUNNINGSUM` and `PREVIOUS`. Quick and local, but not reusable. [Lab 3.4](lab-3-4.html), [DAX cookbook](ref-dax.html#visual-calculations)

## W {#w}

Workspace
:   A shared container in the service for semantic models, reports, dashboards and other items, and the people who work on them. [Lab 5.2](lab-5-2.html)

Workspace roles
:   **Admin**, **Member**, **Contributor** and **Viewer**, from most to least power. Only Viewers are restricted by RLS. [Day 5](day5.html), [Troubleshooting](troubleshooting.html#rls)

## Y {#y}

YoY
:   Year over year: a period compared with the same period a year earlier, as a difference (`Net Sales YoY`) or a percentage (`Net Sales YoY %`). [Lab 3.3](lab-3-3.html)
