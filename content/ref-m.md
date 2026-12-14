---
title: "Power Query M cheat sheet"
nav: M cheat sheet
tag: "REF"
kicker: "Reference · Power Query M"
subtitle: "Enough M to read what the editor writes for you, fix it with confidence, and write the handful of steps the buttons can't. Every code block on this page is checked by Microsoft's own M parser when the site is built."
---

You don't need to *write* M from scratch to be good at Power Query. You do need to **read** it: the formula bar and the Advanced Editor are where you fix a hard-coded path, a wrong type or a step that broke folding. This page is the vocabulary.

## The shape of a query

Every query is one `let … in` expression. Each line inside `let` is a **step**: a name, `=`, and an expression that usually takes the previous step as input. The value after `in` is what the query returns.

```m
let
    Source = Csv.Document(File.Contents(DataFolder & "weather.csv"), [Delimiter = ",", Encoding = 65001]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    #"Changed Type" = Table.TransformColumnTypes(Promoted, {{"Date", type date}, {"HighTempF", Int64.Type}}),
    // a step can use any earlier step, not only the one above it
    RowCount = Table.RowCount(#"Changed Type")
in
    #"Changed Type"
```

| Rule | Example |
|---|---|
| Step names with spaces or symbols need `#"…"` | `#"Changed Type"`, `#"Removed Columns1"` |
| Steps are separated by commas; the last step before `in` has none | `Promoted = …,` then `Typed = …` |
| **M is case-sensitive** | `Table.SelectRows` works; `table.selectrows` is an error |
| Comments | `// to end of line` and `/* block */` |
| The query returns whatever follows `in`, which needn't be the last step | Handy for debugging: point `in` at an earlier step |
| Rename a step in **Applied steps** and the editor rewrites every reference to it | Prefer short names without spaces when you edit by hand |

## Values and how to reach into them

```m
let
    aNumber = 3.45,
    aText = "Bean Counter",
    aLogical = true,
    nothing = null,
    aDate = #date(2025, 7, 1),
    aDateTime = #datetime(2025, 7, 1, 8, 30, 0),
    aDuration = #duration(1, 0, 0, 0),
    aList = {"Bean", "Gold", "Reserve"},
    aRange = {1..12},
    aRecord = [StoreID = "S01", StoreName = "Capitol Hill", SquareFeet = 2400],
    aTable = #table({"StoreID", "StoreName"}, {{"S01", "Capitol Hill"}, {"S02", "Ballard"}})
in
    aTable
```

| You want… | Write | Returns |
|---|---|---|
| a field of a record | `aRecord[StoreName]` | `"Capitol Hill"` |
| a field that might not exist | `aRecord[Manager]?` | `null` instead of an error |
| an item of a list (0-based) | `aList{0}` | `"Bean"` |
| a column of a table, as a list | `aTable[StoreName]` | `{"Capitol Hill", "Ballard"}` |
| a row of a table, as a record | `aTable{1}` | `[StoreID = "S02", …]` |
| the row where a key matches | `aTable{[StoreID = "S02"]}[StoreName]` | `"Ballard"` (errors if zero or several rows match) |
| a default for null | `[BirthYear] ?? 0` | `0` when BirthYear is null |
| text joining | `"S" & Text.From(1)` | `"S1"` |
| list, record or table combining | `{1, 2} & {3}` | `{1, 2, 3}` |

## each and _

`each` is shorthand for a one-argument function, and `_` is that argument. Inside a row-by-row function, `[Column]` means `_[Column]`, the column's value on the current row.

```m
Table.AddColumn(Sales, "LineAmount", each [Quantity] * [UnitPrice], Currency.Type)
```

That's the same as writing the function out in full:

```m
Table.AddColumn(Sales, "LineAmount", (row) => row[Quantity] * row[UnitPrice], Currency.Type)
```

When the function receives a single value rather than a row, `_` *is* the value. That's how `Text.Proper(Text.Trim(_))` cleans a column in `Table.TransformColumns`, and `each Text.StartsWith(_, "20")` tests each column name in `List.Select`.

## Types

| Type in M | In the editor's type menu | Use for |
|---|---|---|
| `type text` | Text | IDs, names, codes, anything not used in arithmetic |
| `Int64.Type` | Whole number | Counts, quantities, years |
| `Currency.Type` | Fixed decimal number | **Money**: exactly four decimal places, no floating-point surprises |
| `type number` | Decimal number | Measurements, ratios, temperatures |
| `Percentage.Type` | Percentage | 0–1 values to display as % |
| `type date` | Date | Days |
| `type time` | Time | Times of day |
| `type datetime` | Date/Time | Timestamps (split them before loading; see [Lab 1.1](lab-1-1.html)) |
| `type logical` | True/False | Flags |
| `type nullable number` | (any type plus null) | Declaring that blanks are allowed |
| `type table [StoreID = text, SquareFeet = Int64.Type]` | — | Describing a whole table, e.g. in `#table` |

!!! tip "Two ways to set a type"
    `Table.TransformColumnTypes` **converts** values, and errors on anything that won't convert. The type argument of `Table.AddColumn` or `Table.TransformColumns` only **declares** the type of the result. Declare it every time you add a column, or the column arrives as *Any* (ABC123 in the header) and loads as text.

## Locale: say what the source means

A date like `03/04/2025` is 3 April in the UK and 4 March in the US. The editor guesses using *your PC's* locale. When the source uses a different convention, tell M the source's culture:

```m
Table.TransformColumnTypes(Promoted, {{"Joined", type date}}, "en-GB")
```

```m
Date.FromText("13/03/2024", [Format = "dd/MM/yyyy", Culture = "en-GB"])
```

```m
Number.FromText("1.234,50", "de-DE")
```

In the editor: right-click the column header → **Change Type → Using Locale…**. Taught in [Lab 1.2](lab-1-2.html).

## Functions used in this course

### Table

| Function | What it does | Example |
|---|---|---|
| `Table.PromoteHeaders` | First row becomes the headers | `Table.PromoteHeaders(Source, [PromoteAllScalars = true])` |
| `Table.TransformColumnTypes` | Converts column types | `Table.TransformColumnTypes(T, {{"Quantity", Int64.Type}})` |
| `Table.SelectRows` | Keeps rows that pass a test (filter) | `Table.SelectRows(T, each [Extension] = ".csv")` |
| `Table.SelectColumns` / `Table.RemoveColumns` | Keep / drop columns | `Table.RemoveColumns(T, {"Total"})` |
| `Table.RenameColumns` | Renames | `Table.RenameColumns(T, {{"Product ID", "ProductID"}})` |
| `Table.AddColumn` | Adds a calculated column | `Table.AddColumn(T, "Order Hour", each Time.Hour([OrderTime]), Int64.Type)` |
| `Table.TransformColumns` | Applies a function to existing columns | `Table.TransformColumns(T, {{"Category", Text.Trim, type text}})` |
| `Table.ReplaceValue` | Find and replace | `Table.ReplaceValue(T, "T", "0", Replacer.ReplaceValue, {"PrecipIn"})` |
| `Table.SplitColumn` | Splits one column into several | `Table.SplitColumn(T, "Location", Splitter.SplitTextByEachDelimiter({", "}), {"City", "State"})` |
| `Table.Distinct` | Removes duplicate rows (all columns, or the ones listed) | `Table.Distinct(T)` |
| `Table.Group` | Group By | `Table.Group(T, {"StoreID"}, {{"Lines", each Table.RowCount(_), Int64.Type}})` |
| `Table.Max` | The row (record) with the largest value | `Table.Max(_, "Last Updated")` |
| `Table.UnpivotOtherColumns` | Columns to rows, keeping the named ones | `Table.UnpivotOtherColumns(T, {"StoreID", "Category"}, "Month", "BudgetAmount")` |
| `Table.Combine` | Appends tables | `Table.Combine({Sales2025, Sales2026})` |
| `Table.NestedJoin` + `Table.ExpandTableColumn` | Merge (join), then pick columns from the match | see [Merge](#merge-and-check-for-orphans) |
| `Table.Sort` | Sorts | `Table.Sort(T, {{"OrderDate", Order.Ascending}})` |
| `Table.RowCount` / `Table.ColumnNames` | Count rows / list column names | `Table.ColumnNames(T)` |
| `Table.Buffer` | Loads a table into memory once | see [Table.Buffer](#tablebuffer-use-sparingly) |

### Text

| Function | Example | Result |
|---|---|---|
| `Text.Trim` | `Text.Trim("Bakery ")` | `"Bakery"` |
| `Text.Proper` / `Text.Upper` / `Text.Lower` | `Text.Proper("DIAZ")` | `"Diaz"` |
| `Text.Contains` | `Text.Contains("sales_2025_03 - Copy.csv", "Copy")` | `true` |
| `Text.StartsWith` / `Text.EndsWith` | `Text.StartsWith("2025-07", "20")` | `true` |
| `Text.Length` | `Text.Length("S01")` | `3` |
| `Text.Replace` | `Text.Replace("$3.45", "$", "")` | `"3.45"` |
| `Text.BeforeDelimiter` / `Text.AfterDelimiter` | `Text.AfterDelimiter("Boulder, CO", ", ")` | `"CO"` |
| `Text.Split` | `Text.Split("9/10/11", "/")` | `{"9", "10", "11"}` |
| `Text.PadStart` | `Text.PadStart("7", 2, "0")` | `"07"` |
| `Text.From` | `Text.From(2026)` | `"2026"` |

### List

| Function | Example | Result |
|---|---|---|
| `List.Sum` / `List.Max` / `List.Min` | `List.Sum(Budget_Wide[Total])` | the grand total |
| `List.Contains` | `List.Contains({"y", "yes", "true", "1"}, "yes")` | `true` |
| `List.Select` | `List.Select({"StoreID", "2024-01", "Total"}, each Text.StartsWith(_, "20"))` | `{"2024-01"}` |
| `List.Transform` | `List.Transform({"2024-01", "2024-02"}, each {_, Int64.Type})` | a type list for `Table.TransformColumnTypes` |
| `List.Distinct` / `List.Count` | `List.Count(List.Distinct(Sales[OrderID]))` | number of tickets |
| `List.Dates` | `List.Dates(#date(2024, 1, 1), 1096, #duration(1, 0, 0, 0))` | every day for three years |

### Date, time and number

| Function | Example | Result |
|---|---|---|
| `Date.FromText` | `Date.FromText("2025-07" & "-01")` | 1 July 2025 |
| `DateTime.Date` / `DateTime.Time` | `DateTime.Date(#datetime(2025, 7, 1, 8, 12, 47))` | 1 July 2025 |
| `Date.Year` / `Date.Month` / `Date.Day` | `Date.Month(#date(2025, 7, 14))` | `7` |
| `Date.StartOfMonth` / `Date.EndOfMonth` | `Date.StartOfMonth(#date(2025, 7, 14))` | 1 July 2025 |
| `Date.AddDays` / `Date.AddMonths` | `Date.AddDays(#date(2026, 6, 30), 3)` | 3 July 2026 |
| `Date.DayOfWeek` | `Date.DayOfWeek(#date(2025, 7, 14), Day.Monday)` | `0` (Monday = 0) |
| `Date.ToText` | `Date.ToText(#date(2025, 7, 1), [Format = "MMM yyyy"])` | `"Jul 2025"` |
| `Time.Hour` | `Time.Hour(#time(8, 12, 47))` | `8` |
| `Duration.Days` | `Duration.Days(#date(2026, 12, 31) - #date(2024, 1, 1))` | `1095` |
| `Number.Round` | `Number.Round(6.625, 2)` | `6.62` (banker's rounding by default) |
| `Number.FromText` | `Number.FromText("3.45", "en-US")` | `3.45` |

## Recipes

### Combine a folder by rule

The Combine Files button builds helper queries for you. This is the same thing in one query, with the trap files filtered by rule ([Lab 1.1](lab-1-1.html)):

```m
let
    Source = Folder.Files(DataFolder & "sales"),
    MonthlyOnly = Table.SelectRows(Source, each [Extension] = ".csv" and not Text.Contains([Name], "Copy")),
    Parsed = Table.AddColumn(MonthlyOnly, "Data", each
        Table.PromoteHeaders(Csv.Document([Content], [Delimiter = ",", Encoding = 65001]), [PromoteAllScalars = true])),
    Combined = Table.Combine(Parsed[Data])
in
    Combined
```

### Parameters

A parameter is a query whose value carries `meta` information. This is what `DataFolder` looks like in the Advanced Editor:

```m
"C:\BeanCounter\raw\" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]
```

Incremental refresh ([Lab 5.3](lab-5-3.html)) needs two **Date/Time** parameters with exactly these case-sensitive names, and a filter that uses them. Note `>=` on one side and `<` on the other, so no row lands in two partitions:

```m
#datetime(2026, 1, 1, 0, 0, 0) meta [IsParameterQuery = true, Type = "DateTime", IsParameterQueryRequired = true]
```

```m
Table.SelectRows(Source, each [OrderDateTime] >= RangeStart and [OrderDateTime] < RangeEnd)
```

### Custom functions

Turn any repeated pattern into a function: **right-click a query → Create Function**, or write one. A query whose whole body is a function shows an *fx* icon:

```m
// fnReadCsv: read one CSV from the course folder, headers promoted
(fileName as text) as table =>
let
    Source = Csv.Document(File.Contents(DataFolder & fileName), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true])
in
    Promoted
```

Call it like any other function: `fnReadCsv("stores.csv")`, or invoke it per row with `Table.AddColumn(Files, "Data", each fnReadCsv([Name]))`.

### Handle errors

`try` catches an error. `otherwise` supplies a fallback value:

```m
Table.AddColumn(Promoted, "BirthYearNumber", each try Number.FromText([Birth Year]) otherwise null, type nullable number)
```

Without `otherwise`, `try` returns a record you can inspect: `[HasError = true, Error = [Reason = …, Message = …, Detail = …]]`. To keep the message, use `catch`:

```m
try Date.FromText("31/02/2025", [Culture = "en-GB"]) catch (e) => e[Message]
```

Whole rows with errors: **Home → Keep Rows → Keep Errors** (to look at them) or **Remove Rows → Remove Errors** (to drop them):

```m
Table.SelectRowsWithErrors(Typed, {"BirthYear"})
```

```m
Table.RemoveRowsWithErrors(Typed, {"BirthYear"})
```

!!! warning "Don't remove errors you haven't read"
    An error row is the data telling you something. Keep Errors first, understand the cause, fix it upstream in the step that caused it, and only then decide whether removing is right.

### Merge and check for orphans

A **left outer** merge brings in columns from another table. A **left anti** merge returns only the rows that *don't* match, which makes it a quick referential-integrity test:

```m
let
    Merged = Table.NestedJoin(Sales, {"ProductID"}, Products, {"ProductID"}, "Product", JoinKind.LeftOuter),
    Expanded = Table.ExpandTableColumn(Merged, "Product", {"Category", "UnitCost"})
in
    Expanded
```

```m
Table.RowCount(Table.NestedJoin(Sales, {"ProductID"}, Products, {"ProductID"}, "Match", JoinKind.LeftAnti))
```

The anti-join count should be `0`. Anything else will become a `(Blank)` row in your visuals on Day 2.

### Keep the latest version of each row

Group by the key and keep the whole row with the newest timestamp ([Lab 1.2](lab-1-2.html)):

```m
let
    Latest = Table.Group(Updated, {"Member ID"}, {{"Latest", each Table.Max(_, "Last Updated"), type record}}),
    Expanded = Table.ExpandRecordColumn(Latest, "Latest", {"Email", "Tier", "Last Updated"})
in
    Expanded
```

### A Date table in Power Query

The course builds its Date table in DAX ([Lab 2.1](lab-2-1.html)). This is the Power Query alternative, which is better when several models share one date dimension:

```m
let
    StartDate = #date(2024, 1, 1),
    EndDate = #date(2026, 12, 31),
    Dates = List.Dates(StartDate, Duration.Days(EndDate - StartDate) + 1, #duration(1, 0, 0, 0)),
    AsTable = Table.FromList(Dates, Splitter.SplitByNothing(), {"Date"}),
    Typed = Table.TransformColumnTypes(AsTable, {{"Date", type date}}),
    Year = Table.AddColumn(Typed, "Year", each Date.Year([Date]), Int64.Type),
    MonthNumber = Table.AddColumn(Year, "Month Number", each Date.Month([Date]), Int64.Type),
    Month = Table.AddColumn(MonthNumber, "Month", each Date.ToText([Date], [Format = "MMM", Culture = "en-US"]), type text),
    FiscalYear = Table.AddColumn(Month, "Fiscal Year", each
        "FY" & Text.From(Date.Year([Date]) + (if Date.Month([Date]) >= 7 then 1 else 0)), type text),
    FiscalMonth = Table.AddColumn(FiscalYear, "Fiscal Month Number", each Number.Mod(Date.Month([Date]) + 5, 12) + 1, Int64.Type)
in
    FiscalMonth
```

## Performance and folding

### Order steps so folding lasts

Against a database, put the steps that fold **first** and the ones that don't **last**. Once one step can't fold, every step after it runs on your machine ([Day 1](day1.html#upstream-thinking-and-query-folding), [Lab 1.4](lab-1-4.html)).

| Usually folds | Usually breaks folding |
|---|---|
| Filter rows (`Table.SelectRows` with simple comparisons) | `Table.AddIndexColumn` |
| Choose or remove columns, rename | `Text.Proper` and other text functions without a SQL equivalent |
| Change type | Merging with a different source |
| Group By, sort | `Table.Buffer` |
| Merge with a table in the same database | Many pivot / unpivot steps, depending on the connector |
| Simple arithmetic columns | Anything after a step that already broke folding |

To hand-write SQL and still let later steps fold (on connectors that support it):

```m
Value.NativeQuery(Sql.Database("localhost", "BeanCounter"), "SELECT * FROM dbo.vw_SalesLine", null, [EnableFolding = true])
```

### Table.Buffer: use sparingly

`Table.Buffer` loads a table into memory once, so that later steps read the copy instead of going back to the source. It helps when a step reads the same small table many times (a lookup used inside a row-by-row function) and when you need a sort order to be respected by a later step. It costs memory, and it **stops folding** at that point. Don't sprinkle it "for speed".

```m
let
    ProductsBuffered = Table.Buffer(Table.SelectColumns(Products, {"ProductID", "UnitCost"})),
    WithCost = Table.AddColumn(Sales, "UnitCost", each ProductsBuffered{[ProductID = [ProductID]]}[UnitCost], Currency.Type)
in
    WithCost
```

(A merge is usually the better answer for this particular job. The example shows the shape of the pattern.)

### Privacy levels and the Formula.Firewall

If one query combines data from two sources, Power Query checks their **privacy levels** (Private, Organizational, Public) before letting data from one be sent to the other. When it can't prove that's safe, you get a `Formula.Firewall` error. Fix it by setting the right privacy level for each source in **File → Options and settings → Data source settings**, or by restructuring so each source is read in its own query before they're combined. See [Troubleshooting](troubleshooting.html#formula-firewall).
