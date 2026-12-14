---
title: "Glossary"
nav: Glossary
tag: "REF"
kicker: "Reference · Words"
subtitle: "The vocabulary of the week, A to Z, in plain English. Each entry links to where the course teaches it."
---

<p class="glossary-nav"><a href="#a">A</a> · <a href="#b">B</a> · <a href="#c">C</a> · <a href="#d">D</a> · <a href="#e">E</a> · <a href="#f">F</a> · <a href="#g">G</a> · <a href="#h">H</a> · <a href="#i">I</a> · <a href="#l">L</a> · <a href="#m">M</a> · <a href="#o">O</a> · <a href="#p">P</a> · <a href="#q">Q</a> · <a href="#r">R</a> · <a href="#s">S</a> · <a href="#t">T</a> · <a href="#u">U</a> · <a href="#v">V</a> · <a href="#w">W</a> · <a href="#y">Y</a></p>

## A {#a}

Advanced Editor
:   The Power Query window that shows a whole query as M code (**Home → Advanced Editor**). The place to fix a hard-coded path or read what the buttons wrote. [Day 1](day1.html#power-query-the-shaping-engine)

Append
:   Stacking tables with the same columns on top of each other, like SQL `UNION ALL`. *Combine Files* is an append over a folder. [Lab 1.1](lab-1-1.html)

App
:   A packaged, versioned bundle of reports and dashboards published from a workspace to an audience. The front door for most report consumers. [Day 5](day5.html), [Lab 5.2](lab-5-2.html)

Applied steps
:   The list of recorded transformations in a Power Query query. Each step is one M expression. Click a step to see the data as of that step. [Lab 1.1](lab-1-1.html)

Audience
:   A group of people inside an app who see a chosen subset of its content. One app can serve finance and store managers differently. [Lab 5.2](lab-5-2.html)

Auto date/time
:   A Desktop option that silently builds a hidden date table for every date column. Turn it off and build one proper Date table instead. [Lab 2.1](lab-2-1.html), [Troubleshooting](troubleshooting.html#auto-date)

## B {#b}

Bidirectional filtering
:   A relationship whose cross-filter direction is *Both*, so filters flow from the many side back to the one side too. Occasionally useful, often the cause of ambiguity and slow models. [Day 2](day2.html)

Blank row
:   The automatic *(Blank)* member a dimension gains when fact rows have keys it doesn't contain. A data-quality signal, not decoration. [Troubleshooting](troubleshooting.html#blank-row), [Lab 2.4](lab-2-4.html)

Bookmark
:   A saved state of a report page (filters, slicers, visibility, selection) that a button can restore. The basis of toggles and guided stories. [Lab 4.3](lab-4-3.html)

## C {#c}

CALCULATE
:   The DAX function that evaluates an expression in a **modified filter context**. Nearly every interesting measure uses it. [Lab 3.2](lab-3-2.html), [DAX cookbook](ref-dax.html#evaluation-context-in-one-table)

Calculated column
:   A DAX column computed row by row at refresh time and stored in the model. Prefer Power Query for columns. Use DAX columns when the logic needs the model, such as relationships. [Lab 3.1](lab-3-1.html)

Calculated table
:   A table defined by a DAX expression, such as the `CALENDAR`-based Date table. [Lab 2.1](lab-2-1.html)

Cardinality
:   Two meanings. (1) For a **relationship**: one-to-many, one-to-one or many-to-many. (2) For a **column**: how many distinct values it has, which is the main driver of model size. [Day 2](day2.html), [Lab 2.3](lab-2-3.html)

Composite model
:   A model that mixes storage modes, for example imported history with a DirectQuery table, or local tables added to a published model. [Day 1](day1.html#getting-data-in)

Context transition
:   What happens when `CALCULATE`, or a measure reference, runs inside a row context: the current row becomes a filter. It's why `[Orders]` inside `FILTER ( VALUES ( Sales[MemberID] ), … )` gives a per-member count. [Lab 3.2](lab-3-2.html)

Cross-filter direction
:   Which way filters flow across a relationship: *Single* (one side filters many side) or *Both*. Single is the default and the safe choice. [Lab 2.1](lab-2-1.html)

Cross-highlight
:   The default interaction where selecting a data point shades the rest of the other visuals instead of filtering them. Changed with *Edit interactions*. [Troubleshooting](troubleshooting.html#highlight)

Custom function (M)
:   A Power Query query whose body is a function, e.g. `(fileName as text) => …`, reused across queries. [M cheat sheet](ref-m.html#custom-functions)

## D {#d}

Dashboard
:   A single canvas of tiles pinned from one or more reports, available only in the service. Different from a report. [Day 1](day1.html#the-power-bi-landscape)

Data gateway
:   The *on-premises data gateway*: software on a machine inside your network that lets the service refresh from sources it can't reach directly, like local files or an on-premises SQL Server. [Lab 5.2](lab-5-2.html), [Troubleshooting](troubleshooting.html#gateway)

Dataflow
:   Power Query that runs in the service and saves its output for many models to reuse. *Dataflow Gen2* is the Fabric version, which writes to destinations such as a lakehouse. [Day 5](day5.html)

DAX
:   Data Analysis Expressions, the formula language of semantic models: measures, calculated columns and tables, security rules and queries. [Day 3](day3.html)

DAX query view
:   The Desktop view for writing and running DAX queries (`EVALUATE …`), testing measures with `DEFINE MEASURE`, and saving them to the model with a click. [Lab 3.1](lab-3-1.html), [DAX cookbook](ref-dax.html#testing-in-dax-query-view)

Date table
:   A table with one row per day, no gaps, covering whole years, **marked as a date table** and related to the facts. Required for time intelligence. [Lab 2.1](lab-2-1.html)

Deployment pipeline
:   A service feature that promotes content through stages (development, test, production) with rules that swap data sources per stage. Needs Premium Per User or capacity. [Day 5](day5.html)

Dimension table
:   A table that describes things (stores, products, members, dates) and is used to filter and group. The "one" side of relationships. [Day 2](day2.html)

DirectQuery
:   A storage mode where data stays in the source and every visual sends a query to it. Fresh, but only as fast as the source. [Day 1](day1.html#getting-data-in)

Direct Lake
:   A Fabric storage mode that reads Delta tables in OneLake straight into memory: near-import speed without a scheduled import. [Day 1](day1.html#getting-data-in)

Display folder
:   A folder for organising measures and columns in the field list. Purely cosmetic, and very helpful. [Lab 2.1](lab-2-1.html)

Drill-through
:   Right-click a data point to jump to a detail page filtered to that item, e.g. from a store's bar to the store's own page. [Lab 4.2](lab-4-2.html)

Dual
:   A storage mode for dimension tables in composite models: the engine uses the imported copy or the source, whichever suits the query. [Day 1](day1.html#getting-data-in)

## E {#e}

Enable load
:   The per-query setting that decides whether a Power Query result becomes a model table. Untick it for staging queries. [Lab 1.3](lab-1-3.html)

Endorsement
:   Labelling content as **Promoted** (the owner recommends it) or **Certified** (an authorised reviewer vouches for it), so people can find the trustworthy version. [Day 5](day5.html)

## F {#f}

Fabric
:   Microsoft's analytics platform, of which Power BI is one part, alongside data engineering, warehousing and real-time tools, all storing data in OneLake. Capacities are bought as F SKUs. [Day 1](day1.html#licensing-in-one-table-late-2026)

Fact table
:   A table of events or measurements (sales lines, budget amounts, daily weather) with keys to dimensions and numbers to aggregate. The "many" side. [Day 2](day2.html)

Field parameter
:   A special table that lets report users switch which field or measure a visual shows, using a slicer. Created with **Modeling → New parameter → Fields**. [Lab 4.3](lab-4-3.html)

Filter context
:   The set of filters in force when a measure is evaluated: from the visual, slicers, the filter pane, `CALCULATE` and security. [Lab 3.1](lab-3-1.html), [DAX cookbook](ref-dax.html#evaluation-context-in-one-table)

Fiscal year
:   Bean Counter's financial year runs **1 July – 30 June** and is named for the year it ends in: FY2026 is July 2025 to June 2026. [Data dictionary](data.html#date)

Formula.Firewall
:   The Power Query error raised when one query combines sources whose privacy levels haven't been set. [Troubleshooting](troubleshooting.html#formula-firewall)

## G {#g}

Grain
:   What exactly one row of a table represents: "one sales line", "one store × category × month". Decide it first. Mixed grains in one table cause most double-counting. [Day 2](day2.html)

Group By
:   Collapsing many rows into one per key with aggregations, in Power Query (`Table.Group`) or SQL. [Lab 1.2](lab-1-2.html)

## H {#h}

Hierarchy
:   An ordered set of columns (Year → Quarter → Month → Date) that visuals can drill up and down. [Lab 2.1](lab-2-1.html)

## I {#i}

Import mode
:   The default storage mode: data is copied into the model's compressed in-memory engine at refresh time. Fastest to query, and supports all of DAX. [Day 1](day1.html#getting-data-in)

Inactive relationship
:   A relationship that exists but doesn't filter unless a measure switches it on with `USERELATIONSHIP`. Drawn as a dashed line. In this course, `'Date'` to `Sales[ShipDate]`. [Lab 2.1](lab-2-1.html), [Lab 3.3](lab-3-3.html)

Incremental refresh
:   A policy that splits a table into date partitions and refreshes only recent ones, keeping the history. Driven by the `RangeStart` / `RangeEnd` parameters. [Lab 5.3](lab-5-3.html)

Iterator
:   A DAX function that evaluates an expression once per row of a table, then aggregates: `SUMX`, `AVERAGEX`, `RANKX`, `FILTER`… [Lab 3.1](lab-3-1.html)

## L {#l}

Lakehouse
:   A Fabric item that stores data as files and Delta tables in OneLake, queryable with Spark and SQL. A common upstream home for data that Power BI reports on. [Day 5](day5.html)

Like-for-like (LFL)
:   Comparing only stores that traded in both periods, so new openings and closures don't masquerade as growth. [Lab 3.2](lab-3-2.html)

Live connection
:   A report connected to a semantic model that's already published. You can build visuals and report-level measures, but you can't change the model. [Day 1](day1.html#getting-data-in)

Locale
:   The cultural conventions for reading dates and numbers (dd/mm vs mm/dd, decimal point vs comma). Set it to match the **source**. [Lab 1.2](lab-1-2.html), [M cheat sheet](ref-m.html#locale-say-what-the-source-means)

## M {#m}

M
:   The Power Query formula language. Functional and case-sensitive, written as `let … in` expressions. [M cheat sheet](ref-m.html)

Many-to-many relationship
:   A relationship where the key repeats on both sides, like `Products[Category]` to `Budget[Category]`. Legitimate for mixed-grain facts, and a red flag anywhere else. [Lab 2.2](lab-2-2.html)

Mark as date table
:   Telling the model which table and column are the calendar, so time-intelligence functions work and auto date/time steps aside. [Lab 2.1](lab-2-1.html)

Measure
:   A named DAX calculation evaluated at query time in the current filter context. Not stored per row. The way to put numbers on visuals. [Lab 3.1](lab-3-1.html)

Merge
:   A join in Power Query: bringing columns from another table by matching keys (left outer, inner, anti…). [M cheat sheet](ref-m.html#merge-and-check-for-orphans)

My workspace
:   Your personal area in the service. Fine for drafts, wrong for anything shared. [Lab 5.2](lab-5-2.html)

## O {#o}

Object-level security (OLS)
:   Security that hides whole tables or columns from a role, rather than filtering rows. [Day 5](day5.html)

OneLake
:   The single, organisation-wide data lake under Microsoft Fabric. Lakehouses, warehouses and Direct Lake models store and read their data there. [Day 5](day5.html)

## P {#p}

Parameter
:   A named Power Query value (like `DataFolder`) that queries reference, so a path or setting changes in one place. [Lab 1.1](lab-1-1.html)

PBIP
:   *Power BI Project*: saving a report as a folder of text files (TMDL for the model, PBIR for the report) instead of one binary `.pbix`, so it can be versioned in Git and diffed. [Lab 5.3](lab-5-3.html)

PBIR
:   The folder-based, JSON report format inside a PBIP: one file per page and visual. The default report format in 2026. [Lab 5.3](lab-5-3.html)

Performance Analyzer
:   A Desktop pane that records how long each visual takes, split into DAX query, visual display and other, and lets you copy the query. [Lab 4.4](lab-4-4.html)

Power Query
:   The data-shaping engine in Power BI, Excel, dataflows and Fabric. You click, it records M. [Day 1](day1.html#power-query-the-shaping-engine)

Power Query Online
:   Power Query in the browser (dataflows, web model editing). It shows step folding indicators, which Desktop doesn't. [Lab 1.4](lab-1-4.html)

Premium Per User (PPU)
:   A per-person licence that unlocks Premium features (larger models, more refreshes, deployment pipelines) without buying capacity. Sharing requires the other people to have PPU too. [Day 1](day1.html#licensing-in-one-table-late-2026)

Privacy levels
:   *Private*, *Organizational* or *Public* labels on data sources that control whether Power Query may send data from one source to another. [M cheat sheet](ref-m.html#privacy-levels-and-the-formulafirewall)

Pro
:   The standard per-person Power BI licence for sharing and collaborating in workspaces. [Day 1](day1.html#licensing-in-one-table-late-2026)

## Q {#q}

Query diagnostics
:   Power Query's recorder (**Tools → Diagnose Step**) that shows exactly what was sent to the source. The second way to check folding. [Lab 1.4](lab-1-4.html)

Query folding
:   Power Query translating your steps into the source's own query language (usually SQL) so the source does the work. Files never fold. [Day 1](day1.html#upstream-thinking-and-query-folding), [Lab 1.4](lab-1-4.html)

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
:   "Data should be transformed as far upstream as possible, and as far downstream as necessary." [Day 1](day1.html#upstream-thinking-and-query-folding)

Row context
:   "The current row", present in calculated columns and iterators. On its own, it doesn't filter anything. [Lab 3.1](lab-3-1.html)

Row-level security (RLS)
:   Roles with DAX filter rules that limit which rows a viewer can see, e.g. a regional manager sees only their region. Static (hard-coded) or dynamic (`USERPRINCIPALNAME`). [Lab 5.1](lab-5-1.html)

## S {#s}

Semantic model
:   The tables, relationships, measures and security that reports are built on. Formerly called a *dataset*. [Day 1](day1.html#the-power-bi-landscape)

Sensitivity label
:   A Microsoft Purview classification (e.g. *Confidential*) applied to Power BI content, which can follow data exported to Office files. [Day 5](day5.html)

Slicer
:   An on-canvas visual for filtering the page. [Day 4](day4.html)

Snowflake schema
:   A star schema whose dimensions are split into chains of tables. `RegionManagers → Stores` is a small, deliberate one. [Day 2](day2.html)

Sort by column
:   Telling a text column to sort by another column, such as `Month` by `Month Number`. [Lab 2.1](lab-2-1.html)

Staging query
:   A Power Query query that does shared preparation for others to reference, with *Enable load* off. [Lab 1.3](lab-1-3.html)

Star schema
:   Fact tables in the middle, dimension tables around them, one-to-many relationships between. The shape VertiPaq and DAX are designed for. [Day 2](day2.html)

Storage mode
:   Where a table's data lives at query time: Import, DirectQuery, Dual or Direct Lake. [Day 1](day1.html#getting-data-in)

Subscription
:   A scheduled email of a report page or dashboard snapshot, with a link back to the live report. [Lab 5.2](lab-5-2.html)

## T {#t}

Theme
:   A JSON file that sets a report's colours, fonts and default visual formatting in one go. [Lab 4.1](lab-4-1.html)

TMDL
:   *Tabular Model Definition Language*: a readable text format for a whole semantic model (tables, measures, relationships, roles). Used in PBIP folders and in Desktop's TMDL view. [Lab 5.3](lab-5-3.html)

Tooltip
:   The pop-up shown when hovering over a data point. It can be the default list of values or a custom report page. [Lab 4.2](lab-4-2.html)

TREATAS
:   A DAX function that applies the values of one column as a filter on another, a *virtual relationship*. Used to filter `Weather` by store city. [DAX cookbook](ref-dax.html#virtual-relationship-treatas)

## U {#u}

Unpivot
:   Turning columns into rows, e.g. thirty month columns into a `Month` column and a value column. [Lab 1.3](lab-1-3.html)

User-defined function (UDF)
:   A reusable DAX function defined in the model with `FUNCTION Name = ( params ) => expression`, generally available since June 2026. [Lab 3.4](lab-3-4.html), [DAX cookbook](ref-dax.html#user-defined-functions)

USERELATIONSHIP
:   A `CALCULATE` modifier that activates an inactive relationship for one calculation. [DAX cookbook](ref-dax.html#inactive-relationship)

USERPRINCIPALNAME
:   A DAX function that returns the signed-in user's sign-in name (UPN), the key to dynamic RLS. [Lab 5.1](lab-5-1.html)

## V {#v}

VAR
:   A named value inside a DAX expression, evaluated once where it's defined. It makes measures readable and often faster. [Lab 3.1](lab-3-1.html)

VertiPaq
:   The in-memory, columnar, compressed engine behind Import mode. Columns with fewer distinct values compress better. [Lab 2.3](lab-2-3.html)

View Native Query
:   The right-click option on a Power Query step that shows the SQL sent to the source. Greyed out means the step didn't fold, or the connector won't say. [Lab 1.4](lab-1-4.html)

Visual calculation
:   DAX that runs on a single visual's result grid, with functions like `RUNNINGSUM` and `PREVIOUS`. Easy and local, and not reusable. [Lab 3.4](lab-3-4.html), [DAX cookbook](ref-dax.html#visual-calculations)

## W {#w}

Workspace
:   A shared container in the service for semantic models, reports, dashboards and other items, and the people who work on them. [Lab 5.2](lab-5-2.html)

Workspace roles
:   **Admin**, **Member**, **Contributor** and **Viewer**, in decreasing order of power. Only Viewers are restricted by RLS. [Day 5](day5.html), [Troubleshooting](troubleshooting.html#rls)

## Y {#y}

YoY
:   Year over year: a period compared with the same period a year earlier, as a difference (`Net Sales YoY`) or a percentage (`Net Sales YoY %`). [Lab 3.3](lab-3-3.html)
