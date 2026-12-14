---
title: "Lab 5.3 · The night shift"
nav: The night shift
tag: "5.3"
kicker: "Day 5 · Lab 3 of 3"
subtitle: "Every night the refresh re-reads thirty months of files to find one new day. Teach it to open only the latest month, then put the model in Git."
duration: 50 min
level: Intermediate
tools: Power BI Desktop · VS Code · Git
mac: Reading TMDL and Git (Parts E–F) work natively on a Mac; Parts B–D and the PBIP save need Desktop
service: Optional (incremental refresh takes effect after publishing)
lab: true
---

!!! story "The ticket"
    *"Refresh takes longer every month, and in two years it'll run past the timeout. Also, someone changed the Avg Ticket format last week and nobody knows who, or what it was before."*
    — BI Team Lead

!!! before "Before you start"
    - **Open** `BeanCounter_Day5.pbix` from Lab 5.1 and save it as `BeanCounter_Day5_NightShift.pbix`. This lab makes Desktop load only two months of sales, and the capstone needs the full history in `BeanCounter_Day5.pbix`.
    - **You need** a `Sales` query that reads the `raw\sales` folder (Lab 1.1), and **VS Code** and **Git** for Parts E–F. Both are free, on Windows or a Mac.
    - **Behind?** If your `Sales` query reads `clean\sales.csv` (the Day 2 catch-up), there's no file list to filter. Rebuild `Sales` from the solution block in [Lab 1.1](lab-1-1.html), or read Parts B–D and go hands-on from Part E.
    - **Service** Not needed. The policy takes effect only after you publish, which is optional (see *Seeing it work* in Part D).

## What you'll build

- `RangeStart` and `RangeEnd` parameters, and a **file-level** filter that keeps only the monthly files inside the refresh window, applied *before* combining
- an **incremental refresh policy** on `Sales`: keep 3 years, refresh the last month
- your model saved as a **Power BI Project (PBIP)**, read and edited as **TMDL**, and committed to **Git**

**Skills:** incremental refresh parameters and policy · non-folding sources · partitions · PBIP · TMDL · Git basics

## Part A · Why bother? (5 min)

Your `Sales` query opens every monthly file on every refresh. Here's what incremental refresh changes for this data:

| Refresh | Files opened | Rows read |
|---|---|---|
| Today, every night | {{ans:d5_ir_files_all}} | {{ans:d5_ir_rows_all}} |
| With incremental refresh, a nightly refresh in June 2026 | 1 | {{ans:d5_ir_refresh_rows}} ({{ans:d5_ir_refresh_pct}}) |

Thirty files is small. But every month adds one, real point-of-sale data is a hundred times bigger, and a Pro refresh is cancelled after two hours. Incremental refresh keeps the nightly work roughly constant while history keeps growing.

## Part B · The two magic parameters (10 min)

- [ ] In Desktop, **Home → Transform data**.
- [ ] **Home → Manage Parameters → New Parameter**, and create both of these:

    | Name | Type | Current value |
    |---|---|---|
    | `RangeStart` | Date/Time | **1 May 2026, midnight** |
    | `RangeEnd` | Date/Time | **1 July 2026, midnight** |

    Type the dates in your PC's date format: `5/1/2026 12:00:00 AM` on a US-English PC, `01/05/2026 00:00:00` on a UK one. After you click **OK**, open the parameter again and check the month is May, not January.

!!! warning "The names and the type are not suggestions"
    Power BI looks for two **Date/Time** parameters named `RangeStart` and `RangeEnd`, and the names are case-sensitive. Name one `rangeStart`, or make it a *Date* parameter, and the incremental refresh dialog won't let you continue.

- [ ] In the Advanced Editor, each parameter is a one-liner:

```m
#datetime(2026, 5, 1, 0, 0, 0) meta [IsParameterQuery = true, Type = "DateTime", IsParameterQueryRequired = true]
```

!!! why "Why only two months in Desktop?"
    In Desktop, the parameter values decide what loads into *your* file. A short window keeps the `.pbix` small and quick to work with. After publishing, the service ignores these values and sets `RangeStart` and `RangeEnd` itself, once for each partition it builds.

## Part C · Filter files, not rows (15 min)

The usual recipe filters a date column. On a database, that filter folds into a `WHERE` clause. **Files can't fold.** If you filtered `OrderDate` after combining, every partition would still open all {{ans:d5_ir_files_all}} files and throw most rows away. Instead, read the month from each **file name** and filter the *file list*.

- [ ] Open the `Sales` query. In **Applied steps**, select the step that keeps the monthly CSVs (Lab 1.1 called it `KeepMonthlyCsv`).
- [ ] **Add Column → Custom Column**. Name it `FileMonth`, with this formula. Click **Insert** when Power Query asks about inserting a step:

```m
= #datetime(
    Number.FromText(Text.Middle([Name], 6, 4)),
    Number.FromText(Text.Middle([Name], 11, 2)),
    1, 0, 0, 0)
```

- [ ] Set the new column's type to **Date/Time**. `sales_2025_03.csv` should give 1 March 2025, midnight, shown in your PC's date format.
- [ ] Filter `FileMonth`: **Date/Time Filters → Custom Filter**: *is after or equal to* → parameter `RangeStart`, **And** *is before* → parameter `RangeEnd`. (In the dialog, switch the value box from a fixed value to **Parameter**.)
- [ ] Check the formula. It should read like this:

```m
= Table.SelectRows(#"Changed Type FileMonth", each [FileMonth] >= RangeStart and [FileMonth] < RangeEnd)
```

- [ ] Click the last step. The combine steps after your filter don't change, but they now see only the files in the window.

!!! check "Checkpoint C · what Desktop loads now"
    | Item | You should see |
    |---|---|
    | Files after the window filter | {{ans:d5_ir_dev_files}} (`sales_2026_05.csv`, `sales_2026_06.csv`) |
    | Sales rows after Close & Apply | {{ans:d5_ir_dev_rows}} |
    | Rows when published and fully refreshed | {{ans:d5_ir_rows_all}} |

    Your Desktop visuals now show only May–June 2026. That's expected. The service loads the full history.

??? hint "The filter dialog only offers fixed dates"
    Use the small type button on the left of each value box and switch it to **Parameter**, or type the `Table.SelectRows` formula above straight into the formula bar. Use your own previous step's name.

!!! pitfall "`>=` on one end, `<` on the other"
    The partition for June 2026 runs from 1 June 00:00 to 1 July 00:00. With `<=` on both ends, the July file would belong to two partitions and be counted twice. This only works because each file holds exactly its own month. The test kitchen checks all {{ans:d5_ir_files_all}} files for that on every build. If your real exports overlap months, add a second filter on `OrderDate` after combining, using the same `>=`/`<` rule.

??? solution "Full M for the incremental Sales query"
    ```m
    let
        Source = Folder.Files(DataFolder & "sales"),
        KeepMonthlyCsv = Table.SelectRows(Source, each [Extension] = ".csv" and not Text.Contains([Name], "Copy")),
        AddFileMonth = Table.AddColumn(KeepMonthlyCsv, "FileMonth",
            each #datetime(Number.FromText(Text.Middle([Name], 6, 4)), Number.FromText(Text.Middle([Name], 11, 2)), 1, 0, 0, 0),
            type datetime),
        InRefreshWindow = Table.SelectRows(AddFileMonth, each [FileMonth] >= RangeStart and [FileMonth] < RangeEnd),
        #"Filtered Hidden Files1" = Table.SelectRows(InRefreshWindow, each [Attributes]?[Hidden]? <> true),
        #"Invoke Custom Function1" = Table.AddColumn(#"Filtered Hidden Files1", "Transform File from Sales", each #"Transform File from Sales"([Content])),
        #"Removed Other Columns1" = Table.SelectColumns(#"Invoke Custom Function1", {"Transform File from Sales"}),
        #"Expanded Table Column1" = Table.ExpandTableColumn(#"Removed Other Columns1", "Transform File from Sales",
            {"OrderID", "OrderLine", "OrderDateTime", "StoreID", "Channel", "MemberID", "ProductID", "Quantity", "UnitPrice", "DiscountAmount", "ShipDate"}),
        #"Changed Type" = Table.TransformColumnTypes(#"Expanded Table Column1", {
            {"OrderID", type text}, {"OrderLine", Int64.Type}, {"OrderDateTime", type datetime}, {"StoreID", type text},
            {"Channel", type text}, {"MemberID", type text}, {"ProductID", type text}, {"Quantity", Int64.Type},
            {"UnitPrice", Currency.Type}, {"DiscountAmount", Currency.Type}, {"ShipDate", type date}}),
        #"Inserted Date" = Table.AddColumn(#"Changed Type", "OrderDate", each DateTime.Date([OrderDateTime]), type date),
        #"Inserted Time" = Table.AddColumn(#"Inserted Date", "OrderTime", each DateTime.Time([OrderDateTime]), type time),
        #"Added Order Hour" = Table.AddColumn(#"Inserted Time", "Order Hour", each Time.Hour([OrderTime]), Int64.Type),
        #"Removed Columns1" = Table.RemoveColumns(#"Added Order Hour", {"OrderDateTime"}),
        #"Replaced Value" = Table.ReplaceValue(#"Removed Columns1", "", "GUEST", Replacer.ReplaceValue, {"MemberID"})
    in
        #"Replaced Value"
    ```
    Your generated step names will differ. The order is what matters: **find files → tag each with its month → keep the window → combine → type → derive columns**.

## Part D · The policy (5 min)

- [ ] **Close & Apply**.
- [ ] In the **Data** pane (or Table view), right-click `Sales` → **Incremental refresh**.
- [ ] Switch on **Incrementally refresh this table** and set:

    | Setting | Value |
    |---|---|
    | Archive data starting | **3 Years** before refresh date |
    | Incrementally refresh data starting | **1 Months** before refresh date |
    | Get the latest data in real time with DirectQuery | Off (needs Premium, and a source that folds) |
    | Only refresh complete days | Off |
    | Detect data changes | Off |

- [ ] Read the dialog's warning that it can't confirm the query folds. For a file source that's expected: your file-name filter is what keeps each partition small. Click **Apply**.

!!! check "Checkpoint D · what the service will do"
    | Moment | What happens | Files | Rows |
    |---|---|---|---|
    | First refresh after publishing | Builds every partition, period by period, in one go | {{ans:d5_ir_files_all}} | {{ans:d5_ir_rows_all}} |
    | …for example the 2024 partition | Built once from the 2024 files, then left alone | {{ans:d5_ir_year_files_2024}} | {{ans:d5_ir_rows_2024}} |
    | Nightly refresh in June 2026 | Reloads only the partition holding the refresh date | 1 | {{ans:d5_ir_refresh_rows}} |
    | Rows *not* re-read that night | | | {{ans:d5_ir_rows_skipped}} |

    Partitions older than the 3-year archive window are dropped automatically as time moves on.

!!! service "Seeing it work"
    Desktop can't run the policy itself. To see it work, publish the model and refresh it once in the service. On Premium, PPU or Fabric capacity you can connect to the model's **XMLA endpoint** with SQL Server Management Studio or Tabular Editor and see the partitions. On Pro, compare the refresh history durations: the first refresh is the long one.

??? question "June's online orders ship in early July. Does the 1-month window miss the ship dates?"
    No. Partitions are decided by **file month** (the order month), and each order's row arrives complete with its `ShipDate` in that month's file. If your source *updated* old rows later, for example returns posted against last month, you'd widen the window to 2 or 3 months, or turn on **Detect data changes** with a last-modified column.

## Part E · The model as code (10 min)

A `.pbix` is a sealed box. A **Power BI Project** is the same model and report saved as a folder of text files.

- [ ] **File → Save as**, choose the file type **Power BI project files (\*.pbip)**, and save as `C:\BeanCounter\pbip\BeanCounter_Day5.pbip`.

??? hint "No .pbip option, or the folder has a model.bim instead of a definition folder"
    Some versions still treat parts of this as preview. Under **File → Options and settings → Options → Preview features**, tick the **Power BI Project (.pbip) save option** if you see it, and **Store semantic model using TMDL format**, then restart Desktop and save again. Upgrading a project to TMDL is one-way, so save a copy first.

- [ ] Close Desktop.
- [ ] Open the `pbip` folder in **VS Code**. Microsoft's TMDL extension adds syntax highlighting. The layout is roughly:

```text
pbip\
├─ BeanCounter_Day5.pbip
├─ .gitignore                         ← written by Desktop: keeps local caches out of Git
├─ BeanCounter_Day5.SemanticModel\
│  ├─ definition.pbism
│  └─ definition\
│     ├─ model.tmdl
│     ├─ relationships.tmdl           ← every line you drew on Day 2
│     ├─ expressions.tmdl             ← DataFolder, RangeStart, RangeEnd
│     ├─ roles\Region Manager.tmdl    ← Lab 5.1
│     └─ tables\Sales.tmdl, Stores.tmdl, _Measures.tmdl, …
└─ BeanCounter_Day5.Report\
   ├─ definition.pbir
   └─ definition\pages\…              ← PBIR: one JSON file per page and visual
```

- [ ] Open `tables\_Measures.tmdl` and find `Avg Ticket`. You'll see something like this (plus `lineageTag` lines, which you should leave alone):

```tmdl
table _Measures

	measure 'Avg Ticket' = DIVIDE ( [Net Sales], [Orders] )
		formatString: \$#,0
		displayFolder: Sales
```

- [ ] Open `tables\Sales.tmdl` and scroll to the bottom. The policy from Part D is there in plain text, roughly:

```tmdl
	refreshPolicy
		policyType: basic
		rollingWindowGranularity: year
		rollingWindowPeriods: 3
		incrementalGranularity: month
		incrementalPeriods: 1
```

!!! mac "This part works on a Mac"
    PBIP folders are plain text. Copy the `pbip` folder from your VM's shared folder (or a classmate's) to your Mac, and VS Code and Git work natively. You can read, diff, review and edit a whole model without Windows. You need Desktop only to *see* the result.

## Part F · Git: who changed the format? (5 min)

- [ ] In a terminal (Git Bash or PowerShell on Windows, Terminal on a Mac), from the `pbip` folder:

```bash
git init
git add .
git commit -m "Bean Counter model: Day 5 baseline"
```

- [ ] In VS Code, change the `Avg Ticket` format string to show cents, `\$#,0.00`, and save.
- [ ] Back in the terminal:

```bash
git diff
```

```text
--- a/BeanCounter_Day5.SemanticModel/definition/tables/_Measures.tmdl
+++ b/BeanCounter_Day5.SemanticModel/definition/tables/_Measures.tmdl
@@
 	measure 'Avg Ticket' = DIVIDE ( [Net Sales], [Orders] )
-		formatString: \$#,0
+		formatString: \$#,0.00
 		displayFolder: Sales
```

- [ ] Commit it: `git commit -am "Avg Ticket shows cents"`.
- [ ] Reopen `BeanCounter_Day5.pbip` in Desktop. A card with Avg Ticket now shows cents. (Desktop holds only May–June 2026 here. After a full refresh in the service, the FY26 value is {{ans:core_ticket_fy26}}.)

!!! check "Checkpoint F · the answer to the ticket"
    `git log` shows two commits. `git log -p --follow` on `_Measures.tmdl` shows **who** changed Avg Ticket, **when**, and **what it was before**. That's last week's mystery, solved for every future change.

!!! warning "Edit outside Desktop only while Desktop is closed"
    Desktop doesn't watch the folder. If you edit TMDL while the project is open in Desktop and then save from Desktop, Desktop's copy overwrites yours. Close, edit, reopen.

!!! service "Git integration in the service"
    On a workspace backed by Premium, PPU or Fabric capacity, **Workspace settings → Git integration** connects the workspace to a branch in GitHub or Azure DevOps. Commits from Desktop then flow into the Dev workspace, and changes made in the service flow back as commits. Together with a deployment pipeline, that's the Dev → Test → Prod picture from the Day 5 overview.

## Stretch goals

1. **Read the history like a reviewer.** Change a relationship or a role filter in Desktop, save, and run `git diff`. Which file changed? Could a colleague review the change without opening Desktop?
2. **A deployment rule's job.** In Prod, `DataFolder` should point to `\\server\BeanCounter\raw\`. Find the parameter in `expressions.tmdl`. That value is exactly what a deployment pipeline's *parameter rule* overrides per stage.
3. **Refresh only what changed.** Suppose old monthly files were sometimes re-exported with corrections. Which policy setting, and which file property from `Folder.Files`, could drive **Detect data changes**? *(Hint: look at the columns next to `Name`.)*

## What just happened

- **Incremental refresh is parameters + filter + policy.** On a database the filter folds. On files, you make it cheap by filtering the **file list** before combining.
- **The service builds and manages the partitions, not your Desktop file.** Desktop needs only a small development window, which keeps your file quick to work with.
- **PBIP + TMDL turn a model into readable text.** Anyone can review a change without opening Desktop, even on a Mac.
- **Git gives the model a memory.** Every change gets an author, a date, a reason and an undo.

**Next:** the [Capstone · FY26 Year in Review](capstone.html) puts the whole week's model in front of the board.
