---
title: "Day 1 · Green Beans"
nav: Day 1 overview
tag: "D1"
kicker: "Day 1 · Connect & shape · Unroasted"
subtitle: "Raw beans arrive lumpy, dusty and mislabelled. Today you meet Power BI's moving parts, then inspect, sort and load the data in Power Query, doing each job in the right place."
duration: 6.5 hours
---

## Today at a glance

<ul class="agenda">
<li><span class="t">09:00 – 09:45</span><span class="a"><a href="#the-power-bi-landscape">The Power BI landscape</a></span><span class="d">Desktop vs service, the four artifacts, licensing in 2026, where Power BI sits in a data platform</span></li>
<li><span class="t">09:45 – 10:15</span><span class="a"><a href="#getting-data-in">Getting data in: connectors &amp; storage modes</a></span><span class="d">Import, DirectQuery, Dual, Direct Lake, live connections and composite models</span></li>
<li class="brk"><span class="t">10:15 – 10:30</span><span class="a">Break</span></li>
<li><span class="t">10:30 – 11:30</span><span class="a"><a href="lab-1-1.html">Lab 1.1 · The receiving dock</a></span><span class="d">Folder connector, a <code>DataFolder</code> parameter, two trap files, splitting a datetime</span></li>
<li><span class="t">11:30 – 12:15</span><span class="a"><a href="#power-query-the-shaping-engine">Power Query, the shaping engine</a></span><span class="d">Applied steps, the formula bar, profiling, types and locale</span></li>
<li class="brk"><span class="t">12:15 – 13:00</span><span class="a">Lunch</span></li>
<li><span class="t">13:00 – 14:15</span><span class="a"><a href="lab-1-2.html">Lab 1.2 · Sorting the beans</a></span><span class="d">Products and the messy loyalty CRM: trim, split, locale dates, keep-latest de-duplication</span></li>
<li><span class="t">14:15 – 15:00</span><span class="a"><a href="lab-1-3.html">Lab 1.3 · The sideways budget</a></span><span class="d">Unpivot, trace values, staging vs model queries, query groups</span></li>
<li class="brk"><span class="t">15:00 – 15:15</span><span class="a">Break</span></li>
<li><span class="t">15:15 – 15:45</span><span class="a"><a href="#upstream-thinking-and-query-folding">Upstream thinking &amp; query folding</a></span><span class="d">Roche's Maxim, what folding is, how it breaks, how to check it</span></li>
<li><span class="t">15:45 – 16:30</span><span class="a"><a href="lab-1-4.html">Lab 1.4 · Folding detective</a></span><span class="d">Predict, prove and fix fold breaks (SQL Server, OData or paper track)</span></li>
<li><span class="t">16:30 – 16:45</span><span class="a"><a href="#knowledge-check">Knowledge check &amp; wrap</a></span></li>
</ul>

By the end of today you can:

- name Power BI's moving parts (Desktop, the service, semantic model, report, dashboard, app) and say who uses each → [the landscape](#the-power-bi-landscape)
- choose a storage mode on purpose, and say what each one costs you → [getting data in](#getting-data-in)
- connect to a folder through a parameter, combine it safely and catch trap files → [Lab 1.1](lab-1-1.html)
- clean messy text, dates and duplicates in Power Query, and read the M it writes for you → [Lab 1.2](lab-1-2.html)
- unpivot wide data, reconcile it to the source, and keep staging queries out of the model → [Lab 1.3](lab-1-3.html)
- predict, prove and fix query folding, and explain why heavy work belongs upstream → [Lab 1.4](lab-1-4.html)

## The Power BI landscape

Power BI isn't one program. It's a set of tools that hand work to each other.

<figure class="diagram">
<svg viewBox="0 0 760 250" role="img" aria-label="Data flows from sources through Power Query into a semantic model, which feeds reports; reports are published to a workspace in the Power BI service and shared through apps.">
<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--muted)"/></marker></defs>
<rect x="8" y="34" width="120" height="170" rx="14" fill="var(--surface-2)" stroke="var(--line-2)"/>
<text x="68" y="60" text-anchor="middle" font-family="var(--font-body)" font-weight="700" font-size="13" fill="var(--ink)">Sources</text>
<text x="68" y="88" text-anchor="middle" font-size="12" fill="var(--ink-2)">CSV / Excel</text>
<text x="68" y="110" text-anchor="middle" font-size="12" fill="var(--ink-2)">SQL Server</text>
<text x="68" y="132" text-anchor="middle" font-size="12" fill="var(--ink-2)">Snowflake</text>
<text x="68" y="154" text-anchor="middle" font-size="12" fill="var(--ink-2)">Lakehouse</text>
<text x="68" y="176" text-anchor="middle" font-size="12" fill="var(--ink-2)">APIs / OData</text>
<rect x="160" y="18" width="400" height="214" rx="16" fill="none" stroke="var(--copper)" stroke-dasharray="6 5"/>
<text x="176" y="40" font-size="11" font-weight="700" letter-spacing="1.5" fill="var(--copper)">POWER BI DESKTOP (author)</text>
<rect x="178" y="70" width="110" height="110" rx="12" fill="var(--surface)" stroke="var(--line-2)"/>
<text x="233" y="112" text-anchor="middle" font-weight="700" font-size="13" fill="var(--ink)">Power Query</text>
<text x="233" y="132" text-anchor="middle" font-size="11" fill="var(--ink-2)">shape · M</text>
<text x="233" y="150" text-anchor="middle" font-size="11" fill="var(--ink-2)">"get it clean"</text>
<rect x="310" y="70" width="110" height="110" rx="12" fill="var(--surface)" stroke="var(--line-2)"/>
<text x="365" y="104" text-anchor="middle" font-weight="700" font-size="13" fill="var(--ink)">Semantic</text>
<text x="365" y="120" text-anchor="middle" font-weight="700" font-size="13" fill="var(--ink)">model</text>
<text x="365" y="140" text-anchor="middle" font-size="11" fill="var(--ink-2)">tables · DAX</text>
<text x="365" y="156" text-anchor="middle" font-size="11" fill="var(--ink-2)">"get it right"</text>
<rect x="442" y="70" width="100" height="110" rx="12" fill="var(--surface)" stroke="var(--line-2)"/>
<text x="492" y="112" text-anchor="middle" font-weight="700" font-size="13" fill="var(--ink)">Report</text>
<text x="492" y="132" text-anchor="middle" font-size="11" fill="var(--ink-2)">pages · visuals</text>
<text x="492" y="150" text-anchor="middle" font-size="11" fill="var(--ink-2)">"make it clear"</text>
<rect x="590" y="34" width="162" height="170" rx="14" fill="var(--surface-2)" stroke="var(--line-2)"/>
<text x="671" y="60" text-anchor="middle" font-weight="700" font-size="13" fill="var(--ink)">Power BI service</text>
<text x="671" y="88" text-anchor="middle" font-size="12" fill="var(--ink-2)">Workspace</text>
<text x="671" y="110" text-anchor="middle" font-size="12" fill="var(--ink-2)">Scheduled refresh</text>
<text x="671" y="132" text-anchor="middle" font-size="12" fill="var(--ink-2)">Dashboards</text>
<text x="671" y="154" text-anchor="middle" font-size="12" fill="var(--ink-2)">Apps · sharing</text>
<text x="671" y="176" text-anchor="middle" font-size="12" fill="var(--ink-2)">Security (RLS)</text>
<path d="M130 125H174M290 125H306M422 125H438M544 125H586" stroke="var(--muted)" stroke-width="2" fill="none" marker-end="url(#ar)"/>
<text x="566" y="116" text-anchor="middle" font-size="10" fill="var(--muted)">publish</text>
</svg>
<figcaption>The pipeline you'll build all week. Days 1–4 happen in Desktop and Day 5 happens in the service.</figcaption>
</figure>

**The four artifacts** people mean when they say "a Power BI":

| Artifact | What it is | Who touches it |
|---|---|---|
| **Semantic model** (formerly *dataset*) | Tables, relationships, measures and security. The single version of the truth. | BI developers |
| **Report** | One or more pages of interactive visuals built on *one* semantic model | Report authors; consumers interact |
| **Dashboard** | A single canvas of pinned tiles that can come from many reports. Service only. | Executives glancing at KPIs |
| **App** | A packaged, versioned bundle of reports for an audience | Most consumers. This is the front door. |

A good team builds **few models and many reports**. One well-built `Bean Counter Sales` model can feed the executive report, the store manager report and the finance budget report. Building a separate model for each report is how organisations end up with seven different definitions of "revenue".

### Licensing in one table (late 2026)

| License | Can author in Desktop | Can share and collaborate | Typical use |
|---|---|---|---|
| Free (Fabric Free) | ✅ | ❌ My workspace only | Personal analysis, learning |
| **Pro** | ✅ | ✅ with other Pro users | Most teams |
| **Premium Per User (PPU)** | ✅ | ✅ with other PPU users | Premium features (larger models, more refreshes) without buying capacity |
| **Fabric capacity (F SKUs)** | ✅ | ✅ Free-licensed viewers can consume content on **F64 and above** | Enterprise distribution |

!!! note "Prices change, but the rules rarely do"
    Microsoft raised Pro and PPU list prices in April 2025. Check your agreement for current pricing. The rule that matters for design is the last column: sharing needs either **everyone on Pro/PPU**, or **content hosted on large-enough capacity**.

### Where Power BI sits in a data platform

In a mature organisation, Power BI is the **semantic and presentation layer**. It isn't the ETL engine (ETL: *extract, transform, load*, the machinery that moves and cleans data). Data is extracted, cleaned and conformed upstream, in a warehouse, lakehouse, dbt project or pipeline. Power BI then models it, adds business logic in DAX, and presents it. That idea is today's last session, and it shapes every decision you'll make this week.

## Getting data in

Power BI has hundreds of connectors, but every connection makes the same big choice: **where does the data live while people use the report?**

| Storage mode | Data lives | Speed | Freshness | Watch out for |
|---|---|---|---|---|
| **Import** | Compressed in the model's in-memory engine (VertiPaq) | ⚡ Fastest | As of last refresh (up to 8/day on Pro, 48/day on Premium) | Model size limits, refresh windows |
| **DirectQuery** | Stays in the source; every visual sends a query | Depends on the source | Live | Slow visuals, source load, some DAX limits |
| **Dual** | Both, and the engine chooses per query | Fast | Mixed | Only for dimension tables in composite models |
| **Direct Lake** *(Fabric)* | Delta tables in OneLake, read straight into memory | Near-import | Near-live | Fabric only, and the data must already be in Delta format |
| **Live connection** | In another published semantic model | Fast | That model's | You can't add tables. You can add report-level measures. |

**Composite models** mix modes, for example an imported `Sales` history and a DirectQuery `Inventory` table, or your own table added to a published model.

!!! why "Why Import is the default answer"
    Import is fastest for users, supports all of DAX, and keeps load off your source systems. Choose DirectQuery when you have a *specific* reason: data too large to import, a hard requirement for near-real-time, or a policy that data can't leave the source. "We might need real-time one day" isn't a reason.

### Report, Table, Model, DAX query and TMDL views

Desktop has five views down its left edge. You'll use all of them this week:

- **Report** is the canvas, where you build visuals (Day 4).
- **Table** shows data that's already loaded. It's for checking, not editing. You change data in Power Query.
- **Model** shows tables, relationships and properties (Day 2).
- **DAX query** lets you write and test DAX queries, and add measures to the model from them (Day 3).
- **TMDL** shows the whole model as code, which you can script and diff (Day 5).

## Power Query, the shaping engine

Power Query is the **ETL inside Power BI** (it's also in Excel, Dataflows and Fabric). You click buttons, and Power Query records each click as an **applied step**, written in a functional language called **M**.

- Every step is a formula you can see in the **formula bar**, and every query is a `let … in` expression you can see in the **Advanced Editor**.
- Steps run **top to bottom on every refresh**, not just once. Cleaning in Power Query is repeatable, unlike cleaning in Excel by hand.
- Selecting a step shows the data *as of that step*. It's a time machine for debugging.

```m
let
    Source   = Csv.Document(File.Contents(DataFolder & "products.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Trimmed  = Table.TransformColumns(Promoted, {{"Category", Text.Trim, type text}})
in
    Trimmed
```

### Profiling: trust, but verify

**View → Column quality / Column distribution / Column profile** show valid, error and empty percentages, distinct and unique counts, and value histograms. One trap catches everyone:

!!! pitfall "Profiling looks at the first 1,000 rows by default"
    The status bar says *"Column profiling based on top 1000 rows"*. Click it and switch to **entire data set** when you need the truth. In Lab 1.1 the guest orders, online orders and ship dates don't spread evenly through the file. A 1,000-row sample tells a very different story from the full {{ans:d1_rows_clean}} rows.

### Types and locale

Every column needs a deliberate **data type**. Power Query adds a *Changed Type* step after promoting headers, but it guesses the types from the first 200 rows, using **your PC's locale**. A date like `03/04/2025` is the 4th of March in the US and the 3rd of April in the UK. When a source uses a different convention, use **Change Type → Using Locale…** and say what the *source* means.

## Reshaping

| You have… | You want… | Use |
|---|---|---|
| The same columns split across many files or tables | One long table | **Append** (or *Combine Files* for a folder) |
| A key in one table and attributes in another | Attributes side by side | **Merge** (a join: left outer, inner, anti…) |
| Months or regions as *columns* | Months as *rows* | **Unpivot** (the most underrated button in Power BI) |
| Many rows per key | One row per key | **Group By** |

Two habits that keep a Power Query project sane:

1. **Staging vs model queries.** A *staging* query does a shared job, like reading and typing the raw sales folder. The *model* queries that load into the model **reference** it. Turn off **Enable load** on staging queries so they don't become tables in your model.
2. **Reference vs duplicate.** *Duplicate* copies all the steps, so a later fix has to happen twice. *Reference* starts from the other query's output, so a fix flows downstream.

## Upstream thinking and query folding

> "Data should be transformed as far upstream as possible, and as far downstream as necessary."
> — Roche's Maxim of Data Transformation

Power Query is brilliant, but on large data it should be the **last resort** for heavy lifting, not the first. Clean, join and aggregate in the warehouse (a view, a dbt model, a pipeline) when you can. Use Power Query for what's specific to *this* model. Push to DAX only what must react to user filters.

### What query folding is

When the source is a database or another queryable system, Power Query tries to **translate your steps into the source's own query language** and send *one* query. That translation is **query folding**.

<figure class="diagram">
<svg viewBox="0 0 760 210" role="img" aria-label="With folding, filter and remove-column steps become one SQL query and only 40 thousand rows travel. Without folding, all 50 million rows travel and Power Query filters them locally.">
<text x="20" y="28" font-weight="700" font-size="14" fill="var(--sage)">✔ Folding</text>
<rect x="20" y="40" width="200" height="54" rx="10" fill="var(--surface-2)" stroke="var(--line-2)"/>
<text x="120" y="63" text-anchor="middle" font-size="12" fill="var(--ink)">Filter OrderDate ≥ 2025-07-01</text>
<text x="120" y="82" text-anchor="middle" font-size="12" fill="var(--ink)">Remove 6 columns</text>
<path d="M224 67H286" stroke="var(--sage)" stroke-width="2.5" marker-end="url(#ar)"/>
<rect x="290" y="40" width="250" height="54" rx="10" fill="var(--code-bg)"/>
<text x="304" y="62" font-family="var(--font-mono)" font-size="11" fill="#f3e6d4">SELECT OrderID, … FROM dbo.Sales</text>
<text x="304" y="80" font-family="var(--font-mono)" font-size="11" fill="#f3e6d4">WHERE OrderDate &gt;= '2025-07-01'</text>
<path d="M544 67H606" stroke="var(--sage)" stroke-width="2.5" marker-end="url(#ar)"/>
<text x="616" y="64" font-size="12" fill="var(--ink)">40K rows travel</text>
<text x="616" y="82" font-size="11" fill="var(--muted)">database does the work</text>
<text x="20" y="134" font-weight="700" font-size="14" fill="var(--berry)">✘ Broken folding</text>
<rect x="20" y="146" width="200" height="54" rx="10" fill="var(--surface-2)" stroke="var(--line-2)"/>
<text x="120" y="169" text-anchor="middle" font-size="12" fill="var(--ink)">Add Index Column</text>
<text x="120" y="188" text-anchor="middle" font-size="12" fill="var(--ink)">then filter, then remove</text>
<path d="M224 173H286" stroke="var(--berry)" stroke-width="2.5" marker-end="url(#ar)"/>
<rect x="290" y="146" width="250" height="54" rx="10" fill="var(--code-bg)"/>
<text x="304" y="178" font-family="var(--font-mono)" font-size="11" fill="#f3e6d4">SELECT * FROM dbo.Sales</text>
<path d="M544 173H606" stroke="var(--berry)" stroke-width="2.5" marker-end="url(#ar)"/>
<text x="616" y="170" font-size="12" fill="var(--ink)">50M rows travel</text>
<text x="616" y="188" font-size="11" fill="var(--muted)">your laptop does the work</text>
</svg>
<figcaption>Same output, wildly different cost. Folding failures are silent. The numbers stay right while the refresh gets slower every month.</figcaption>
</figure>

**What usually folds** (against SQL sources): filtering rows, removing or choosing columns, renaming, sorting, simple arithmetic custom columns, Group By, merges between tables *in the same database*, changing types.

**What usually breaks it:** adding an Index column, most text functions with no SQL equivalent (`Text.Proper`), merging with a different source (a SQL table with an Excel file), `Table.Buffer`, pivot and unpivot on many connectors, and anything after a step that already broke folding. **Once folding breaks, every later step runs locally.**

!!! warning "Files never fold"
    CSV, Excel and folder sources have no query engine to fold *to*. Today's file labs are about correctness. Lab 1.4 swaps to a database so you can watch folding happen.

### How to check folding

1. **View Native Query.** Right-click a step in *Applied steps*. If **View Native Query** is enabled, the step folded and you can read the SQL. If it's greyed out, either folding broke at or before this step, or the connector doesn't expose its query (OData, for example). Check the step before.
2. **Query Diagnostics.** **Tools → Diagnose Step** (or *Start / Stop Diagnostics*) records what actually reached the source. Look at the *Data Source Query* column.
3. **Folding indicators.** In **Power Query Online** (dataflows, web model editing) every step shows an icon: folded, not folded, or unknown. Desktop doesn't show these icons, so methods 1 and 2 are your tools there.

### Fixes, in order of preference

1. **Push it upstream.** Ask for a view, or write one, that does the transformation in the database.
2. **Reorder steps.** Do filters and column removal *first*, while folding still works, and put the fold-breaking step last.
3. **Rewrite the step** with something foldable, for example arithmetic instead of a text function, or a merge inside one source.
4. **Native query with folding**: `Value.NativeQuery(…, [EnableFolding = true])` on supported connectors.

## Knowledge check

??? question "1. A colleague's `.pbix` opens on your PC and every query fails with *'Could not find a part of the path C:\Users\jsmith\…'*. What's the root cause, and what's the lasting fix?"
    The queries contain a hard-coded file path that only exists on the author's machine. The quick fix is **Transform data → Data source settings → Change Source**. The lasting fix is a **`DataFolder` parameter** that every query concatenates paths from, so the path is changed in one place. Better still, store the files somewhere shared (SharePoint, a lakehouse or a database) so that a refresh in the service works too.

??? question "2. Import or DirectQuery: a 6 GB sales history refreshed nightly, viewed by 400 people every morning?"
    **Import**, unless policy forbids copying the data. Nightly freshness is enough, Import is the fastest option for 400 people at once, and it puts no load on the source during business hours. Incremental refresh (Day 5) keeps the nightly refresh cheap.

??? question "3. True or false: if *View Native Query* is greyed out on the last step, nothing in the query folded."
    **False.** It means the *last* step isn't folded, or that the connector doesn't expose its query. Earlier steps may have folded perfectly. Walk *up* the steps and find the last one where View Native Query is enabled. Everything from the next step down runs locally.

??? question "4. Why turn off *Enable load* on a staging query?"
    Otherwise it becomes a table in your model. It duplicates data, inflates the file, confuses report authors with extra fields, and refreshes twice.

??? question "5. Your profile shows a column with *0% empty*, but there are blanks in the full table. How?"
    Profiling defaults to the **top 1,000 rows**. Switch the status-bar setting to *Column profiling based on entire data set*.

## Wrap and catch-up

**Done today:** a parameterised Power Query project that loads seven clean tables, saved as `BeanCounter_Day1.pbix`.

**Behind?** Day 2 can start from the **clean** files. [Lab 2.1](lab-2-1.html) shows how: point `DataFolder` at `C:\BeanCounter\clean\` and carry on. Nobody gets left on Day 1.

**Next:** [Day 2 · The Roast](day2.html), where the seven tables become a star schema.
