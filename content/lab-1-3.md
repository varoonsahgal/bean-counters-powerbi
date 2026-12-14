---
title: "Lab 1.3 · The sideways budget"
nav: The sideways budget
tag: "1.3"
kicker: "Day 1 · Lab 3 of 4"
subtitle: "Finance plans with months running across the page; models need them running down it. Unpivot the budget, reconcile it to the penny, tame a gappy weather feed and tidy the project."
duration: 45 min
level: Core
tools: Power BI Desktop · Power Query
mac: Windows VM, or Power Query Online
lab: true
---

!!! story "The ticket"
    *"Here's the FY budget, by store and category, a column per month. Can the report show budget vs actual? And while you're in there, Ops swears hot days sell iced drinks. The weather feed is in the folder too."*
    — Finance Business Partner

!!! before "Before you start"
    - **Open** `BeanCounter_Day1.pbix`, saved at the end of Lab 1.2.
    - **You need** the `DataFolder` parameter. Nothing in this lab depends on `Sales` or `Members`.
    - **Behind?** Start here anyway. For Lab 1.2, paste its solution queries into **New Source → Blank Query → Advanced Editor**, naming them `Products` and `Members`. An unfinished Lab 1.1 can wait: Day 2 can start from the clean files.

## What you'll build

- `Budget_Wide`: a **staging** query (not loaded) that reads the finance sheet once
- `Budget`: one row per **store × category × month**, built by *referencing* the staging query
- `Budget_Check`: a reconciliation query proving that nothing was lost
- `Weather`, `Stores` and `RegionManagers`: loaded and typed
- Query groups that make the project readable to the next person

## Part A · Stage the finance sheet (5 min)

- [ ] **New Source → Text/CSV** → `budget_wide.csv`.
- [ ] Switch the Source path to `DataFolder & "budget_wide.csv"` and rename the query `Budget_Wide`.
- [ ] Scroll right: there's a column per month from `2024-01` to `2026-06`, then a **Total**. Scroll to the bottom: the last row is a *note*, not data.
- [ ] Keep the automatic **Changed Type** step, and check that the month columns are *Whole number*. Empty cells now show as `null`.
- [ ] Right-click `Budget_Wide` in the **Queries** pane → untick **Enable load**. Its name turns *italic*: it won't become a table in the model.

!!! check "Checkpoint A · the sheet as delivered"
    | Check | You should see |
    |---|---|
    | Rows (including the note row) | {{ans:d1_budget_rows_raw}} |
    | Month columns | {{ans:d1_budget_month_cols}} |
    | Store × category × month cells | {{ans:d1_budget_grid_cells}} |

## Part B · Unpivot into Budget (15 min)

**Unpivot** turns columns into rows: each month column becomes a row holding the month and its value. That's a shape the model can filter by date.

- [ ] Right-click `Budget_Wide` → **Reference**. Rename the new query `Budget`.
- [ ] Right-click the **Total** column → **Remove**. *(A total is a calculation, not data. The model will calculate it.)*
- [ ] Remove the note row: **StoreID** filter arrow → **Text Filters → Does Not Begin With** → `Notes`.
- [ ] Select **StoreID** and **Category** (++ctrl+click++) → right-click → **Unpivot Other Columns**.
- [ ] Rename **Attribute** → `Month` and **Value** → `BudgetAmount`.
- [ ] **Add Column → Custom Column** named `MonthStart`, formula `Date.FromText([Month] & "-01")`. Set its type to *Date*.
- [ ] Remove **Month**, and set **BudgetAmount** to *Fixed decimal number*.

!!! check "Checkpoint B · Budget"
    | Check | You should see |
    |---|---|
    | Rows *(column profile **Count**)* | {{ans:d1_budget_rows_long}} |
    | Sum of BudgetAmount *(View → Column profile)* | {{ans:d1_budget_total}} |

    Why {{ans:d1_budget_rows_long}} and not {{ans:d1_budget_grid_cells}}? **Unpivot skips nulls.** Stores that opened during 2024 and 2025 have no budget before their opening month, and the online store sells only two categories. That's what you want: no fake zero-budget rows.

??? hint "Error: *We couldn't parse the input provided as a Date value*"
    You probably unpivoted before removing **Total**, so one "month" is literally the word `Total`. Go back up the steps and remove the column first. Step order matters in Power Query.

??? hint "My row count is higher and some BudgetAmount values are blank"
    Your month columns were *text* when you unpivoted (you deleted the automatic Changed Type step), so empty cells became empty **text**, which Unpivot keeps. Either type the month columns as numbers *before* unpivoting, or filter `BudgetAmount` to **does not equal** (empty).

## Part C · Reconcile (5 min)

A transformation you can't reconcile is one you can't trust.

- [ ] Right-click `Budget_Wide` → **Reference**. Rename the new query `Budget_Check` and untick **Enable load**.
- [ ] Remove the note row, as before.
- [ ] Select the **Total** column → **Transform → Statistics → Sum**. The query now returns a single number.
- [ ] Compare it with the Sum of `Budget[BudgetAmount]` from Checkpoint B. They should be identical: **{{ans:d1_budget_total}}**.

!!! tip "Reconciliation queries are cheap insurance"
    In production, teams keep queries like this, or tests in the warehouse. Then a quiet change in the source file (a new column, a renamed month) fails loudly instead of under-reporting budget for a quarter.

## Part D · Weather with gaps and traces (10 min)

- [ ] **New Source → Text/CSV** → `weather.csv`. Switch the path to `DataFolder` and rename the query `Weather`.
- [ ] Look at **PrecipIn**. Is it typed as a number? Do you see any **Error** cells?

??? hint "Where do the errors come from?"
    The feed writes `T` for *trace* rainfall (too small to measure). If the automatic Changed Type made **PrecipIn** a number, every `T` became an Error. If it left the column as text, you can't sum it. Either way, fix the values *before* typing.

- [ ] If the automatic **Changed Type** step typed PrecipIn, delete it.
- [ ] Select **PrecipIn** → **Transform → Replace Values** → find `T`, replace with `0`. Under **Advanced options**, tick **Match entire cell contents** → **OK**.
- [ ] Set types: **Date** → Date. **HighTempF**, **LowTempF** → Whole number. **PrecipIn** → Decimal number. **City**, **State** → Text.

!!! check "Checkpoint D · Weather"
    | Check | You should see |
    |---|---|
    | Cities | {{ans:d1_weather_cities}} |
    | Rows *(column profile **Count**)* | {{ans:d1_weather_rows}} |
    | Expected rows (8 cities × 912 days) | {{ans:d1_weather_expected}} |
    | Missing city-days (sensor gaps) | {{ans:d1_weather_gaps}} |
    | `T` values replaced | {{ans:d1_weather_trace}} |

!!! why "Should you fill the gaps?"
    Not here. Inventing a temperature, by copying yesterday's or averaging the neighbours, is a business decision dressed up as data. Leave the days missing. `AVERAGE` ignores them, and on Day 4 a *gap* in a weather line chart is honest. Record the gaps in the data dictionary instead.

## Part E · Stores, managers, and tidy-up (10 min)

- [ ] Load `stores.csv` (via `DataFolder`) as `Stores`. Types: **OpenDate**, **CloseDate** → Date. **SquareFeet** → Whole number. **Latitude**, **Longitude** → Decimal number. The online store has no coordinates or floor area, so those become null. That's correct.
- [ ] Load `region_managers.csv` as `RegionManagers`, with every column as text.
- [ ] **Organise the Queries pane.** Right-click in the pane → **New Group**, then drag the queries in:

    | Group | Queries |
    |---|---|
    | Parameters | `DataFolder` |
    | Staging | `Budget_Wide`, `Budget_Check`, and the *Transform File from Sales* helper group |
    | Facts | `Sales`, `Budget`, `Weather` |
    | Dimensions | `Products`, `Members`, `Stores`, `RegionManagers` |

- [ ] **View → Query Dependencies.** Follow the arrows from `DataFolder` to every table. A query that *doesn't* depend on `DataFolder` still has a hard-coded path. Fix it.
- [ ] **Close & Apply**, then save.

!!! check "Checkpoint E · end of Day 1: the model's raw ingredients"
    Open **Table view**. You should have exactly **seven** tables:

    | Table | Rows |
    |---|---|
    | Sales | {{ans:d1_rows_clean}} |
    | Products | {{ans:d1_products}} |
    | Members | {{ans:d1_members_final}} + 1 guest |
    | Stores | 14 |
    | RegionManagers | 5 |
    | Budget | {{ans:d1_budget_rows_long}} |
    | Weather | {{ans:d1_weather_rows}} |

    No `Budget_Wide`, no `Budget_Check`, no `Transform Sample File`. If you see them, a staging query still has **Enable load** ticked ([fix](troubleshooting.html#enable-load)).

??? solution "Full M · Budget_Wide, Budget, Budget_Check, Weather"
    ```m
    // Budget_Wide  (Enable load: off)
    let
        Source = Csv.Document(File.Contents(DataFolder & "budget_wide.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
        Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
        MonthColumns = List.Select(Table.ColumnNames(Promoted), each Text.StartsWith(_, "20") or _ = "Total"),
        Typed = Table.TransformColumnTypes(Promoted, List.Transform(MonthColumns, each {_, Int64.Type}))
    in
        Typed
    ```
    ```m
    // Budget
    let
        Source = Budget_Wide,
        NoTotal = Table.RemoveColumns(Source, {"Total"}),
        NoNotes = Table.SelectRows(NoTotal, each not Text.StartsWith([StoreID], "Notes")),
        Unpivoted = Table.UnpivotOtherColumns(NoNotes, {"StoreID", "Category"}, "Month", "BudgetAmount"),
        MonthStart = Table.AddColumn(Unpivoted, "MonthStart", each Date.FromText([Month] & "-01"), type date),
        Tidy = Table.RemoveColumns(MonthStart, {"Month"}),
        Typed = Table.TransformColumnTypes(Tidy, {{"BudgetAmount", Currency.Type}})
    in
        Typed
    ```
    ```m
    // Budget_Check  (Enable load: off) - should equal the sum of Budget[BudgetAmount]
    let
        Source = Budget_Wide,
        NoNotes = Table.SelectRows(Source, each not Text.StartsWith([StoreID], "Notes")),
        Total = List.Sum(NoNotes[Total])
    in
        Total
    ```
    ```m
    // Weather
    let
        Source = Csv.Document(File.Contents(DataFolder & "weather.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
        Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
        Trace = Table.ReplaceValue(Promoted, "T", "0", Replacer.ReplaceValue, {"PrecipIn"}),
        Typed = Table.TransformColumnTypes(Trace, {{"Date", type date}, {"City", type text}, {"State", type text},
            {"HighTempF", Int64.Type}, {"LowTempF", Int64.Type}, {"PrecipIn", type number}}, "en-US")
    in
        Typed
    ```

## Stretch goals

1. **Future-proof the unpivot.** If Finance adds `2026-07` next month, does your `Budget` query need changing? (Unpivot *Other* Columns handles it. Unpivot *Columns* wouldn't. Check the M to see why.)
2. **A function.** Turn the "read a CSV from the data folder" pattern into a custom function `fnReadCsv = (file as text) => …` and use it in `Stores` and `RegionManagers`.
3. **Explain the budget.** Which store has budget for **Nov–Dec 2025** but no sales? (Look at `CloseDate` in `stores.csv`.) Finance's plan didn't get the memo. You'll see the effect on Day 3.

## What just happened

- **Unpivot turned a report-shaped sheet into model-shaped data.** It skipped the blanks too, so the model holds only real budget lines.
- **Reference plus Enable load off made a staging layer.** The source is read once, feeds several queries, and adds nothing extra to the model.
- **Reconciliation proved nothing was lost.** One cheap query turns "I think it's right" into "it matches Finance's total".
- **Gaps are data too.** You left missing weather days missing, and recorded why.

**Next:** [Lab 1.4 · Folding detective](lab-1-4.html), which leaves files behind and watches Power Query talk to a database.
