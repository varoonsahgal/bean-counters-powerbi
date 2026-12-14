---
title: "Lab 1.4 · Folding detective"
nav: Folding detective
tag: "1.4"
kicker: "Day 1 · Lab 4 of 4"
subtitle: "Query folding is invisible when it works and expensive when it doesn't. Predict where it breaks, prove it with View Native Query and Query Diagnostics, then fix it the professional way: upstream."
duration: 45 min
level: Intermediate
tools: Power BI Desktop · SQL Server (Track A) or a public OData feed (Track B)
mac: Track C in Power Query Online, or the paper warm-up
lab: true
---

!!! story "The ticket"
    *"The nightly refresh used to take four minutes. Now it takes forty, and it's getting worse every month. Nobody changed anything."*
    — Every data team, eventually

Someone *did* change something, months ago, and it only hurt once the data grew. This lab trains your eye to spot it.

## Warm-up · Predict the fold (everyone, 10 min)

Each query below reads `dbo.Sales` from SQL Server. For each one, write down **the first step that does not fold**, or "all fold". Then open the answer.

**Q1**
```m
let
    Source = Sql.Database("localhost", "BeanCounter"),
    Sales = Source{[Schema = "dbo", Item = "Sales"]}[Data],
    FY26 = Table.SelectRows(Sales, each [OrderDate] >= #date(2025, 7, 1)),
    Slim = Table.SelectColumns(FY26, {"OrderID", "OrderDate", "StoreID", "Quantity", "UnitPrice"}),
    Sorted = Table.Sort(Slim, {{"OrderDate", Order.Ascending}})
in
    Sorted
```

??? answer "Answer Q1"
    **All fold.** Filter → `WHERE`, choose columns → `SELECT` list, sort → `ORDER BY`. Power Query sends one SQL statement.

**Q2**
```m
let
    Source = Sql.Database("localhost", "BeanCounter"),
    Sales = Source{[Schema = "dbo", Item = "Sales"]}[Data],
    Indexed = Table.AddIndexColumn(Sales, "Row", 1, 1, Int64.Type),
    FY26 = Table.SelectRows(Indexed, each [OrderDate] >= #date(2025, 7, 1))
in
    FY26
```

??? answer "Answer Q2"
    **`Indexed` breaks folding**, so the date filter after it runs locally too. Power Query reads *all* {{ans:d1_rows_clean}} rows to keep the FY26 ones. Moving the index *after* the filter would fold the filter, and only the index would run locally.

**Q3**
```m
let
    Source = Sql.Database("localhost", "BeanCounter"),
    Sales = Source{[Schema = "dbo", Item = "Sales"]}[Data],
    Net = Table.AddColumn(Sales, "NetAmount", each [Quantity] * [UnitPrice] - [DiscountAmount], type number),
    Loud = Table.AddColumn(Net, "ChannelUpper", each Text.Upper([Channel]), type text),
    Pretty = Table.AddColumn(Loud, "ChannelProper", each Text.Proper([Channel]), type text)
in
    Pretty
```

??? answer "Answer Q3"
    `Net` folds (arithmetic becomes a computed column in SQL). `Loud` folds (`Text.Upper` → `UPPER()`). **`Pretty` breaks folding**, because T-SQL has no proper-case function. One innocent-looking text function turns the whole query local.

**Q4**
```m
let
    Source = Sql.Database("localhost", "BeanCounter"),
    Sales = Source{[Schema = "dbo", Item = "Sales"]}[Data],
    Targets = Excel.Workbook(File.Contents("C:\BeanCounter\extras\targets.xlsx"), true){[Item = "Targets"]}[Data],
    Joined = Table.NestedJoin(Sales, {"StoreID"}, Targets, {"StoreID"}, "T", JoinKind.LeftOuter)
in
    Joined
```

??? answer "Answer Q4"
    **`Joined` breaks folding.** One side of the merge is an Excel file, and SQL Server can't join to a file on your laptop. (This file doesn't exist in the course zip. The point is the pattern.) Bring the targets into the database, or merge in the model with a relationship instead.

**Q5**
```m
let
    Source = Sql.Database("localhost", "BeanCounter"),
    Sales = Source{[Schema = "dbo", Item = "Sales"]}[Data],
    Daily = Table.Group(Sales, {"OrderDate", "StoreID"}, {{"Units", each List.Sum([Quantity]), type number}}),
    Buffered = Table.Buffer(Daily),
    Recent = Table.SelectRows(Buffered, each [OrderDate] >= #date(2026, 1, 1))
in
    Recent
```

??? answer "Answer Q5"
    `Daily` folds into a `GROUP BY`. **`Buffered` breaks folding**, because `Table.Buffer` exists to pull data into memory. The filter after it runs locally. Better: filter first, group second, and only buffer when a real performance problem calls for it.

## Track A · SQL Server (25 min)

Use this track if your machine or classroom VM has SQL Server (Express and Developer editions are free).

- [ ] Run `C:\BeanCounter\extras\load_beancounter.sql` in SSMS or VS Code. The smoke-test query at the end should report **{{ans:d1_rows_clean}}** Sales rows.
- [ ] In a **new** Power BI file: **Get data → SQL Server** → Server `localhost` (or `.\SQLEXPRESS`), Database `BeanCounter`, mode **Import** → **OK**. Select `dbo.Sales` → **Transform Data**.

**Step 1: watch SQL being written**

- [ ] Filter **OrderDate** → *is after or equal to* `1/7/2025` (1 July 2025 in your locale's format).
- [ ] Right-click the new **Filtered Rows** step → **View Native Query**. You'll see a `select … from [dbo].[Sales] … where [_].[OrderDate] >= …`.
- [ ] Remove the columns `OrderTime`, `ShipDate`, `OrderLine`. View Native Query again: the `select` list shrank.
- [ ] **Group By** `StoreID`, new column `Units` = **Sum** of `Quantity`. View Native Query shows a `group by`.

**Step 2: break it**

- [ ] Click the step *before* Group By, then **Add Column → Index Column → From 1** (insert the step there).
- [ ] Right-click Group By → **View Native Query** is **greyed out**. Click back up the steps until it's enabled again. The last enabled step is where folding stopped.

**Step 3: prove it with Query Diagnostics**

- [ ] Select the last step → **Tools → Diagnose Step**. Two diagnostic queries appear (*Detailed* and *Aggregated*).
- [ ] In the **Aggregated** diagnostic, find the **Data Source Query** column. With the index in place, the query sent to SQL Server has **no `where` clause**: every row is pulled. Delete the index step, diagnose again, and the `where` and `group by` are back.

**Step 4: fix it upstream**

- [ ] The script created a view, `dbo.vw_DailyStoreSales`, that does the grouping *in the database*. Connect to it instead (**Get data → SQL Server → BeanCounter → vw_DailyStoreSales**) and filter it to FY26. Everything folds, and the SQL is simple enough for a DBA to index.

!!! check "Checkpoint A"
    - View Native Query showed `where`, a narrower `select`, then `group by` as you added steps
    - Adding an Index column greyed out View Native Query for every later step
    - The diagnostics' Data Source Query lost its `where` clause while the index was present
    - The view-based query folds end to end

??? tip "Stretch: native SQL *with* folding"
    Sometimes you must start from hand-written SQL. On SQL Server you can keep folding the steps *after* it:
    ```m
    let
        Source = Sql.Database("localhost", "BeanCounter"),
        Lines = Value.NativeQuery(Source, "SELECT OrderID, OrderDate, StoreID, NetAmount FROM dbo.vw_SalesLine", null, [EnableFolding = true]),
        FY26 = Table.SelectRows(Lines, each [OrderDate] >= #date(2025, 7, 1))
    in
        FY26
    ```
    View Native Query on `FY26` shows your SQL wrapped in a sub-query with the `where` added outside it.

## Track B · Public OData feed (25 min)

No database? An **OData** feed is a queryable web API, and Power Query folds filters and column choices into its URL. This track uses Microsoft's long-running public Northwind sample service.

- [ ] **Get data → OData feed** → `https://services.odata.org/V4/Northwind/Northwind.svc/` → **OK** → *Anonymous*. Select **Orders** → **Transform Data**.
- [ ] Filter **ShipCountry** = `Germany`. Remove all columns except `OrderID`, `CustomerID`, `OrderDate`, `ShipCity`, `Freight`.
- [ ] Select the last step → **Tools → Diagnose Step**. In the diagnostic, find the request URL (the *Data Source Query* column). It contains `$filter=ShipCountry eq 'Germany'` and a `$select=` list. The service did the filtering.
- [ ] Now add **Add Column → Custom Column** `CityLabel = Text.Proper([ShipCity]) & " (DE)"`, then filter **Freight** > 50 *after* it.
- [ ] Diagnose again. The `Freight` filter is **not** in the URL. Once the custom column was added, everything after it ran locally.
- [ ] Fix: drag the Freight filter step *above* the custom column (or delete and redo it there). Diagnose: `Freight gt 50` is back in the URL.

!!! note "View Native Query and OData"
    For OData, *View Native Query* is often greyed out **even when folding works**. The connector doesn't expose a "native query" in that dialog. That's why Query Diagnostics is the more reliable tool. It records what was actually sent.

## Track C · Mac or browser: folding indicators (20 min)

!!! mac "Power Query Online shows folding at a glance"
    If you have a work account with Power BI access, open the service → a workspace → **New item → Dataflow Gen2** (Fabric) or **semantic model editing on the web**, then **Get data → OData** with the Northwind URL above. Power Query Online shows a **step folding indicator** beside each applied step: one icon for *folded*, another for *not folded*. Repeat Track B's steps and watch the indicators flip when you add `Text.Proper`, then flip back when you reorder. No Windows needed.

    No account? Do the warm-up thoroughly and pair with someone on Track A for Steps 2–3.

## Debrief

| Habit | Why |
|---|---|
| Filter and remove columns **first** | They're the steps most likely to fold, and they shrink everything after them |
| Put fold-breaking steps (**index, Text.Proper, cross-source merges, buffer**) **last** | Only the final steps run locally |
| **Check** View Native Query or diagnostics after each new step on a database source | Folding failures are silent. The numbers stay right while the refresh slows down. |
| Prefer **views** or upstream models for heavy logic | One definition, indexed by the database, reused by every tool |
| **Files never fold** | For CSV and Excel, keep Power Query light and push big files into a database or lakehouse |

!!! service "Why this matters on Day 5"
    **Incremental refresh** filters each partition with `RangeStart` and `RangeEnd`. If that filter folds, refreshing the last 10 days reads 10 days of data. If it doesn't, *every* refresh reads *all* history and then throws most of it away. Folding is the difference between a cheap refresh and a slow, expensive one.
