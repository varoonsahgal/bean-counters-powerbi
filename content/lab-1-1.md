---
title: "Lab 1.1 · The receiving dock"
nav: The receiving dock
tag: "1.1"
kicker: "Day 1 · Lab 1 of 4"
subtitle: "Thirty months of point-of-sale exports arrive in one folder, along with two things that shouldn't be there. Connect through a parameter, catch the traps, and combine everything into one clean Sales table."
duration: 55 min
level: Core
tools: Power BI Desktop · Power Query
mac: Windows VM, or the browser path (Power Query Online)
lab: true
---

!!! story "The ticket"
    *"Every night the POS system drops a CSV for the month into `raw\sales`. Finance says the numbers in last quarter's spreadsheet 'felt high'. Can you load the lot and tell us what we actually sold?"*
    — Head of Operations, Bean Counter Coffee Co.

## What you'll build

A `Sales` query with **one row per order line**, typed correctly, with separate date and time columns and no phantom rows. You'll also make a `DataFolder` parameter that every query this week uses.

**Skills:** Folder connector · Combine Files · parameters · filtering file lists · Date/Time extraction · Replace Values · profiling the whole data set

## Part A · A parameter for the folder (5 min)

- [ ] Open Power BI Desktop and start a blank report. Save it immediately as `C:\BeanCounter\BeanCounter_Day1.pbix`.
- [ ] **Home → Transform data** to open the Power Query editor.
- [ ] **Home → Manage Parameters → New Parameter**:

    | Setting | Value |
    |---|---|
    | Name | `DataFolder` |
    | Description | Root folder of the course files, ending in a backslash |
    | Type | Text |
    | Suggested values | Any value |
    | Current value | `C:\BeanCounter\raw\` |

- [ ] Click **OK**. A `DataFolder` query appears with a parameter icon.

!!! tip "The trailing backslash matters"
    Every query will build paths like `DataFolder & "sales"`. With the backslash, that gives `C:\BeanCounter\raw\sales`. Without it, you get `C:\BeanCounter\rawsales`, a folder that doesn't exist.

## Part B · Connect to the folder (10 min)

- [ ] Still in Power Query: **Home → New Source → More… → Folder → Connect**. Type the path `C:\BeanCounter\raw\sales` and click **OK**.
- [ ] The dialog lists the folder's files. Don't combine yet. Click **Transform Data**. You now have a query with one row **per file**.
- [ ] Rename the query `Sales` (double-click its name in the Queries pane).
- [ ] Make it use the parameter. Click the **Source** step and replace the path in the formula bar so it reads:

```m
= Folder.Files(DataFolder & "sales")
```

- [ ] Look at the file list. Scroll down the **Name** column and count the rows.

!!! check "Checkpoint B · what's in the box"
    | Item | You should see |
    |---|---|
    | Files in the folder | {{ans:d1_folder_files}} |
    | …of which `.csv` | {{ans:d1_csv_files}} |
    | Monthly exports you actually want | {{ans:d1_monthly_files}} |

    Two files don't belong. Find them before reading on.

??? hint "Which two?"
    `README.txt` isn't data at all. `sales_2025_03 - Copy.csv` is someone's accidental copy of March 2025. If you combine it, March 2025 is counted twice, and nothing will error. The totals will just quietly be wrong.

- [ ] Filter them out **by rule, not by hand**, so next month's stray file is caught too:
    1. On the **Extension** column: **Text Filters → Equals** → `.csv`
    2. On the **Name** column: **Text Filters → Does Not Contain** → `Copy`
- [ ] Confirm that {{ans:d1_monthly_files}} rows remain.

```m
= Table.SelectRows(Source, each [Extension] = ".csv" and not Text.Contains([Name], "Copy"))
```

!!! why "Why filter by rule?"
    Deleting the two rows by hand (**Remove Rows**) hard-codes *those* filenames. The rule (*only CSVs, never copies*) keeps protecting you every night the export runs. In production you'd tighten it further, for example to only names matching `sales_YYYY_MM.csv`.

## Part C · Combine (10 min)

- [ ] Click the **Combine Files** button (the double-arrow icon in the **Content** column header).
- [ ] In the dialog, leave **Sample file** = *First file*, check that the preview shows comma-separated columns with headers, and click **OK**.
- [ ] Power Query creates a helper group, *Transform File from Sales*, containing a sample file, a parameter and a function. Leave these alone. They hold the "how to read one file" logic, applied to every file.
- [ ] Back in `Sales`, remove the **Source.Name** column (right-click → **Remove**).
- [ ] Check the automatic **Changed Type** step. The types should be:

    | Column | Type |
    |---|---|
    | OrderID, StoreID, Channel, MemberID, ProductID | Text |
    | OrderLine, Quantity | Whole number |
    | OrderDateTime | Date/Time |
    | UnitPrice, DiscountAmount | Fixed decimal number (or Decimal number) |
    | ShipDate | Date |

    Fix any that differ: click the type icon in the column header.

!!! tip "Fixed decimal for money"
    *Fixed decimal number* (the $ icon) stores four decimal places exactly. *Decimal number* is floating point. For currency, fixed decimal avoids the odd $0.0000001 rounding surprise in totals.

## Part D · One datetime becomes two columns (10 min)

`OrderDateTime` holds values like `2025-07-14 08:12:47`. There are {{ans:d1_distinct_datetimes}} distinct values, almost one per row. On Day 2 you'll see why that's poison for the model's compression. Split it now:

- [ ] Select **OrderDateTime** → **Add Column → Date → Date Only**. Rename the new column `OrderDate`.
- [ ] Select **OrderDateTime** again → **Add Column → Time → Time Only**. Rename it `OrderTime`.
- [ ] Remove **OrderDateTime**.
- [ ] Drag `OrderDate` and `OrderTime` to just after `OrderLine` (optional, but tidy).

!!! check "Checkpoint D · cardinality"
    | Column | Distinct values |
    |---|---|
    | OrderDateTime *(before)* | {{ans:d1_distinct_datetimes}} |
    | OrderDate | {{ans:d1_distinct_dates}} |
    | OrderTime | {{ans:d1_distinct_times}} |

    Turn on **View → Column profile** and set profiling to **entire data set** (status bar, bottom-left) to see these counts. Two columns with a few thousand and a few tens of thousands of values compress far better than one with a quarter of a million.

## Part E · Guests get a name (10 min)

About four in ten order lines have no loyalty member. Their `MemberID` is empty.

- [ ] Set column profiling to **entire data set** if you haven't already, then look at **MemberID** in the column quality bar.
- [ ] Select **MemberID** → **Transform → Replace Values**. Leave **Value To Find** empty, set **Replace With** to `GUEST`, open **Advanced options** and tick **Match entire cell contents**. Click **OK**. (Without that tick, Power Query treats the value as a substring to find inside text, which isn't what you want here.)

```m
= Table.ReplaceValue(#"Removed Columns1", "", "GUEST", Replacer.ReplaceValue, {"MemberID"})
```

(Your previous step name may differ. Use whatever the step above is called.)

??? hint "My blanks show as *null* (in italics), and nothing was replaced"
    Some CSV settings turn empty fields into `null` rather than empty text. Run Replace Values again with **Value To Find** = `null`, or edit the formula to replace `null`. The checkpoint below tells you when you've got them all.

!!! why "Why not leave them blank?"
    On Day 2, `Sales[MemberID]` relates to a `Members` table. A blank key shows up in visuals as **(Blank)**, which managers read as "missing data". A real `GUEST` member row (you'll add it in Lab 1.2) says what it means: *walk-in, no loyalty card*.

## Part F · Load and verify (10 min)

- [ ] **Home → Close & Apply.** The status bar counts rows as they load.
- [ ] In **Table view**, select the `Sales` table. The row count is in the bottom-left corner.
- [ ] In **Report view**, add a **Card** visual with `Quantity` (it sums automatically), then a second card with `OrderID` set to **Count (Distinct)**.

!!! check "Checkpoint F · the receiving dock ticket"
    | Measure | You should see |
    |---|---|
    | Sales rows | {{ans:d1_rows_clean}} |
    | Sum of Quantity | {{ans:d1_qty_clean}} |
    | Distinct OrderID | {{ans:d1_distinct_orders}} |
    | Rows where MemberID = GUEST | {{ans:d1_guest_lines}} |
    | First / last OrderDate | {{ans:d1_first_order_date}} / {{ans:d1_last_order_date}} |

    If you got **{{ans:d1_rows_with_copy}}** rows, the `- Copy` file slipped through. That's {{ans:d1_copy_rows}} phantom rows and **{{ans:d1_phantom_net}}** of sales that never happened. That's exactly the "felt high" Finance complained about.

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

1. **Bulletproof the file filter.** Replace the two filters with one rule that keeps only names that look like `sales_####_##.csv`. *Hint:* `Text.StartsWith`, `Text.Length` and `Text.EndsWith` combined with `and`.
2. **Make the sample file robust.** Open *Transform Sample File*. Its *Promoted Headers* and *Changed Type* steps came from the first month only. What happens if a future export adds a column? (Combine Files expands only the columns listed in *Expanded Table Column1*.)
3. **Hour of day.** Add a column `OrderHour = Time.Hour([OrderTime])`. Which hour has the most orders? You'll chart it on Day 4.

## What just happened

- A **parameter** decoupled *where* the data lives from *how* it's shaped. That's the single most useful Power Query habit.
- **Combine Files** turned 30 files into one table by applying one function to each file. The helper queries *are* that function.
- The data had **silent traps**: nothing errored, but a copy file inflated sales by {{ans:d1_phantom_net}}. Checkpoints with known totals are how professionals catch this. They reconcile the load against a trusted number before anyone builds a chart.
- You reduced a high-cardinality datetime to two low-cardinality columns. That pays off on Day 2.
