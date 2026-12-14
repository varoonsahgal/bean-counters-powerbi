---
title: "Lab 1.1 · The receiving dock"
nav: The receiving dock
tag: "1.1"
kicker: "Day 1 · Lab 1 of 4"
subtitle: "Thirty months of point-of-sale exports land in one folder, with two impostors among them. Connect through a parameter, catch the traps and combine it all into one clean Sales table."
duration: 60 min
level: Core
tools: Power BI Desktop · Power Query
mac: Windows VM, or the browser path (Power Query Online)
lab: true
---

!!! story "The ticket"
    *"Every night the POS system drops a CSV for the month into `raw\sales`. Finance says the numbers in last quarter's spreadsheet 'felt high'. Can you load the lot and tell us what we actually sold?"*
    — Head of Operations, Bean Counter Coffee Co.

!!! before "Before you start"
    - **Install** Power BI Desktop and run the smoke test on [Setup & downloads](start.html).
    - **Unzip** the course files so the raw data sits in `C:\BeanCounter\raw\`.
    - **Save as** `C:\BeanCounter\BeanCounter_Day1.pbix`. You'll build on this one file all day.

## What you'll build

A `Sales` query with **one row per order line**, typed correctly, with separate date and time columns and no phantom rows. You'll also make a `DataFolder` parameter that every query this week uses.

**Skills:** Folder connector · Combine Files · parameters · filtering file lists · Date/Time extraction · Replace Values · profiling the whole data set

## Part A · A parameter for the folder (5 min)

A **parameter** is a named value any query can use. Put the folder path in one, and moving the data means changing one value, not every query.

- [ ] Open Power BI Desktop and start a blank report. Save it now as `C:\BeanCounter\BeanCounter_Day1.pbix`.
- [ ] **Home → Transform data** opens the Power Query editor.
- [ ] **Home → Manage Parameters → New Parameter**, and fill in:

    | Setting | Value |
    |---|---|
    | Name | `DataFolder` |
    | Description | Root folder of the course files, ending in a backslash |
    | Type | Text |
    | Suggested values | Any value |
    | Current value | `C:\BeanCounter\raw\` |

- [ ] Click **OK**. A `DataFolder` query with a parameter icon appears in the **Queries** pane on the left.

!!! tip "The trailing backslash matters"
    Every query will build paths like `DataFolder & "sales"`. With the backslash, that gives `C:\BeanCounter\raw\sales`. Without it, you get `C:\BeanCounter\rawsales`, a folder that doesn't exist.

## Part B · Connect to the folder (10 min)

- [ ] Still in Power Query: **Home → New Source → More… → Folder → Connect**.
- [ ] Type the path `C:\BeanCounter\raw\sales` and click **OK**.
- [ ] The dialog lists the folder's files. Don't combine yet: click **Transform Data**. You now have a query with one row **per file**.
- [ ] Rename the query `Sales` by double-clicking its name in the **Queries** pane.
- [ ] Point it at the parameter. Under **Applied Steps** (right-hand pane), click **Source**, then edit the formula bar so it reads:

```m
= Folder.Files(DataFolder & "sales")
```

(No formula bar? Tick **View → Formula Bar**.)

- [ ] Count the rows in the file list. For small tables, the status bar in the bottom-left shows the exact count.

!!! check "Checkpoint B · what's in the box"
    | Item | You should see |
    |---|---|
    | Files in the folder | {{ans:d1_folder_files}} |
    | …of which `.csv` | {{ans:d1_csv_files}} |
    | Monthly exports you actually want | {{ans:d1_monthly_files}} |

    Two files don't belong. Find them before reading on.

??? hint "Which two?"
    `README.txt` isn't data at all. `sales_2025_03 - Copy.csv` is someone's accidental copy of March 2025. Combine it and March 2025 is counted twice, with no error. The totals are just wrong.

- [ ] Filter them out **by rule, not by hand**, so next month's stray file is caught too:
    1. **Extension** column filter arrow → **Text Filters → Equals** → `.csv`
    2. **Name** column filter arrow → **Text Filters → Does Not Contain** → `Copy`
- [ ] Check that {{ans:d1_monthly_files}} rows remain.

Both filters, written as one step:

```m
= Table.SelectRows(Source, each [Extension] = ".csv" and not Text.Contains([Name], "Copy"))
```

!!! why "Why filter by rule?"
    Deleting the two rows by hand (**Remove Rows**) hard-codes *those* filenames. A rule (*only CSVs, never copies*) keeps protecting you every night the export runs. In production you'd tighten it further, for example to names matching `sales_YYYY_MM.csv`.

## Part C · Combine (10 min)

- [ ] Click **Combine Files**: the double-arrow icon in the **Content** column header.
- [ ] In the dialog, leave **Sample file** as *First file*. Check that the preview shows comma-separated columns with headers, then click **OK**.
- [ ] Power Query creates a helper group, *Transform File from Sales*: a sample file, a parameter and a function. Leave them alone. They're the "how to read one file" recipe that runs on every file.
- [ ] Back in `Sales`, right-click the **Source.Name** column → **Remove**.
- [ ] Check the automatic **Changed Type** step. The types should be:

    | Column | Type |
    |---|---|
    | OrderID, StoreID, Channel, MemberID, ProductID | Text |
    | OrderLine, Quantity | Whole number |
    | OrderDateTime | Date/Time |
    | UnitPrice, DiscountAmount | Fixed decimal number (or Decimal number) |
    | ShipDate | Date |

    Fix any that differ by clicking the type icon at the left of the column header.

!!! tip "Fixed decimal for money"
    *Fixed decimal number* (the $ icon) stores exactly four decimal places. *Decimal number* is floating point. For currency, fixed decimal avoids odd $0.0000001 rounding surprises in totals.

## Part D · One datetime becomes two columns (10 min)

`OrderDateTime` holds values like `2025-07-14 08:12:47`. It has {{ans:d1_distinct_datetimes}} distinct values, almost one per row. The number of distinct values in a column is its **cardinality**, and high-cardinality columns compress badly in the model (Day 2 shows why). Split this one now:

- [ ] Select **OrderDateTime** → **Add Column → Date → Date Only**. Rename the new column `OrderDate`.
- [ ] Select **OrderDateTime** again → **Add Column → Time → Time Only**. Rename it `OrderTime`.
- [ ] Remove **OrderDateTime**.
- [ ] Optional but tidy: drag `OrderDate` and `OrderTime` to just after `OrderLine`.

!!! check "Checkpoint D · cardinality"
    | Column | Distinct values |
    |---|---|
    | OrderDateTime *(before)* | {{ans:d1_distinct_datetimes}} |
    | OrderDate | {{ans:d1_distinct_dates}} |
    | OrderTime | {{ans:d1_distinct_times}} |

    To see these counts, turn on **View → Column profile** and set profiling to **entire data set** (click the status-bar text, bottom-left). Two columns of {{ans:d1_distinct_dates}} and {{ans:d1_distinct_times}} values compress far better than one of {{ans:d1_distinct_datetimes}}.

## Part E · Guests get a name (10 min)

About four in ten order lines have no loyalty member, so their `MemberID` is empty.

- [ ] With profiling on **entire data set**, look at **MemberID** in the column quality bar (**View → Column quality**).
- [ ] Select **MemberID** → **Transform → Replace Values**.
- [ ] Leave **Value To Find** empty and set **Replace With** to `GUEST`. Open **Advanced options**, tick **Match entire cell contents**, and click **OK**. Without the tick, Power Query searches *inside* text, which isn't what you want here.

```m
= Table.ReplaceValue(#"Removed Columns1", "", "GUEST", Replacer.ReplaceValue, {"MemberID"})
```

(Your previous step may have a different name. Use whatever the step above is called.)

??? hint "My blanks show as *null* (in italics), and nothing was replaced"
    Some CSV settings turn empty fields into `null` rather than empty text. Run Replace Values again with **Value To Find** = `null`, or edit the formula to replace `null`. The checkpoint below tells you when you've got them all.

!!! why "Why not leave them blank?"
    On Day 2, `Sales[MemberID]` relates to a `Members` table. A blank key shows up in visuals as **(Blank)**, which managers read as "missing data". A real `GUEST` member row (you'll add it in Lab 1.2) says what it means: *walk-in, no loyalty card*.

## Part F · Load and verify (15 min)

- [ ] **Home → Close & Apply.** The status bar counts rows as they load.
- [ ] Open **Table view** (the grid icon on Desktop's left edge) and select the `Sales` table. The row count is in the bottom-left corner.
- [ ] In **Report view**, add a **Card** visual and drag `Quantity` onto it. It sums automatically.
- [ ] Add a second card with `OrderID`. In the visual's field well, open the dropdown arrow next to `OrderID` and choose **Count (Distinct)**.

!!! check "Checkpoint F · the receiving dock ticket"
    | Measure | You should see |
    |---|---|
    | Sales rows | {{ans:d1_rows_clean}} |
    | Sum of Quantity | {{ans:d1_qty_clean}} |
    | Distinct OrderID | {{ans:d1_distinct_orders}} |
    | Rows where MemberID = GUEST | {{ans:d1_guest_lines}} |
    | First / last OrderDate | {{ans:d1_first_order_date}} / {{ans:d1_last_order_date}} |

    Got **{{ans:d1_rows_with_copy}}** rows? The `- Copy` file slipped through: {{ans:d1_copy_rows}} phantom rows and **{{ans:d1_phantom_net}}** of sales that never happened. That's the "felt high" Finance complained about. Anything else off? Work through [My numbers don't match the checkpoint](troubleshooting.html#checkpoint-mismatch).

??? solution "Full M for the Sales query"
    ```m
    let
        Source = Folder.Files(DataFolder & "sales"),
        KeepMonthlyCsv = Table.SelectRows(Source, each [Extension] = ".csv" and not Text.Contains([Name], "Copy")),
        #"Filtered Hidden Files1" = Table.SelectRows(KeepMonthlyCsv, each [Attributes]?[Hidden]? <> true),
        #"Invoke Custom Function1" = Table.AddColumn(#"Filtered Hidden Files1", "Transform File from Sales", each #"Transform File from Sales"([Content])),
        #"Removed Other Columns1" = Table.SelectColumns(#"Invoke Custom Function1", {"Source.Name", "Transform File from Sales"}),
        #"Expanded Table Column1" = Table.ExpandTableColumn(#"Removed Other Columns1", "Transform File from Sales",
            {"OrderID", "OrderLine", "OrderDateTime", "StoreID", "Channel", "MemberID", "ProductID", "Quantity", "UnitPrice", "DiscountAmount", "ShipDate"}),
        #"Changed Type" = Table.TransformColumnTypes(#"Expanded Table Column1", {
            {"OrderID", type text}, {"OrderLine", Int64.Type}, {"OrderDateTime", type datetime}, {"StoreID", type text},
            {"Channel", type text}, {"MemberID", type text}, {"ProductID", type text}, {"Quantity", Int64.Type},
            {"UnitPrice", Currency.Type}, {"DiscountAmount", Currency.Type}, {"ShipDate", type date}}),
        #"Removed Columns" = Table.RemoveColumns(#"Changed Type", {"Source.Name"}),
        #"Inserted Date" = Table.AddColumn(#"Removed Columns", "OrderDate", each DateTime.Date([OrderDateTime]), type date),
        #"Inserted Time" = Table.AddColumn(#"Inserted Date", "OrderTime", each DateTime.Time([OrderDateTime]), type time),
        #"Removed Columns1" = Table.RemoveColumns(#"Inserted Time", {"OrderDateTime"}),
        #"Replaced Value" = Table.ReplaceValue(#"Removed Columns1", "", "GUEST", Replacer.ReplaceValue, {"MemberID"})
    in
        #"Replaced Value"
    ```
    The generated step names and the helper function name (*Transform File from Sales*) depend on your clicks. What matters is the order: **filter files → combine → type → split datetime → replace blanks**.

## Stretch goals

1. **Bulletproof the file filter.** Replace the two filters with one rule that keeps only names shaped like `sales_####_##.csv`. *Hint:* combine `Text.StartsWith`, `Text.Length` and `Text.EndsWith` with `and`.
2. **Make the sample file robust.** Open *Transform Sample File*. Its *Promoted Headers* and *Changed Type* steps came from the first month only. What happens if a future export adds a column? (Combine Files expands only the columns listed in *Expanded Table Column1*.)
3. **Hour of day.** Add a column `OrderHour = Time.Hour([OrderTime])`. Which hour has the most orders? Lab 2.3 adds this column to the model for good, as `Order Hour`, and Day 4 charts it.

## What just happened

- **A parameter separates *where* the data lives from *how* it's shaped.** Move the files, change one value, and every query follows. It's the most useful Power Query habit there is.
- **Combine Files runs one recipe on every file.** The helper queries *are* that recipe, so {{ans:d1_monthly_files}} monthly files became one table, and next month's file joins on its own.
- **The dangerous traps are the silent ones.** Nothing errored, yet a copy file inflated sales by {{ans:d1_phantom_net}}. Checkpoints with known totals catch this before anyone builds a chart.
- **Splitting the datetime cut cardinality** from {{ans:d1_distinct_datetimes}} values to {{ans:d1_distinct_dates}} plus {{ans:d1_distinct_times}}. Day 2 shows what that saves.

**Next:** [Lab 1.2 · Sorting the beans](lab-1-2.html), which cleans the menu and the loyalty CRM through the same `DataFolder` parameter.
