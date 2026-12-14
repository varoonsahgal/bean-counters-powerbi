---
title: "Lab 2.1 · Laying out the star"
nav: Laying out the star
tag: "2.1"
kicker: "Day 2 · Lab 1 of 4"
subtitle: "Seven clean tables sit in a model that doesn't know they're related. Give it a fiscal Date table, five relationships, sort orders, hierarchies and a home for measures."
duration: 75 min
level: Core
tools: Power BI Desktop · Model view · DAX
mac: Windows VM; web model editing covers most of it (work account)
lab: true
---

!!! story "The ticket"
    *"Every time someone asks a question that crosses stores, products and time, we build another flat export. Finance runs a July-to-June year and nobody's spreadsheet agrees on which quarter is Q1. Can we have one model that answers all of it?"*
    — Head of Finance, Bean Counter Coffee Co.

!!! before "Before you start"
    - **Open** `BeanCounter_Day1.pbix`, saved at the end of Lab 1.3, with its seven tables loaded.
    - **Behind?** No Day 1 file, or a broken one? The *Catch-up* tab in [Part A](#part-a-pick-your-starting-point-10-min) loads the same seven tables from the `clean` folder in about ten minutes.
    - **Save as** `BeanCounter_Day2.pbix`. Part A does this first, so your Day 1 file stays as it was.

## What you'll build

- A `Date` table, one row per day from 2024 to 2026, with calendar **and** fiscal columns, marked as the model's date table
- Five relationships from `Sales` to its dimensions, including an **inactive** one for ship dates
- Sort orders, hidden plumbing and two hierarchies (calendar and fiscal)
- A `_Measures` table holding your first measure, `Line Count`

**Skills:** auto date/time · `CALENDAR` and `ADDCOLUMNS` · Mark as date table · Model view · cardinality and cross-filter direction · inactive relationships · Sort by column · hierarchies · Enter data

## Part A · Pick your starting point (10 min)

=== "From your Day 1 file"

    - [ ] Open `BeanCounter_Day1.pbix` and immediately **File → Save as** `BeanCounter_Day2.pbix`.
    - [ ] Check **Table view**: you should have the seven tables from Lab 1.3's last checkpoint, and nothing else.
    - [ ] If you skipped Lab 1.2's first stretch goal, add a full name now (Day 4's tooltips use it). **Transform data** → select `Members` → **Add Column → Custom Column**, name `FullName`, formula `[FirstName] & " " & [LastName]`, then set the type to *Text*:

    ```m
    = Table.AddColumn(WithGuest, "FullName", each [FirstName] & " " & [LastName], type text)
    ```

    (`WithGuest` is the last step from the Lab 1.2 solution. Use whatever your last step is called.)

=== "Catch-up: from the clean files"

    The `clean` folder holds the same seven tables, already cleaned. You only need to load and type them.

    - [ ] Start a blank report and save it as `C:\BeanCounter\BeanCounter_Day2.pbix`.
    - [ ] **Transform data → Manage Parameters → New Parameter**: name `DataFolder`, type *Text*, current value `C:\BeanCounter\clean\` (with the trailing backslash).
    - [ ] Load each file in the clean folder with **New Source → Text/CSV**. In each query's **Source** step, swap the typed path for `DataFolder & "<file>.csv"`.
    - [ ] Name each query after its table: `Sales`, `Products`, `Stores`, `Members`, `Budget`, `Weather`, `RegionManagers`.
    - [ ] Power Query's automatic types are close. Fix these:

        | Table | Column | Type |
        |---|---|---|
        | Sales | UnitPrice, DiscountAmount | Fixed decimal number |
        | Sales | OrderTime | Time |
        | Products | UnitCost, ListPrice | Fixed decimal number |
        | Budget | BudgetAmount | Fixed decimal number |
        | Members | EmailOptIn | True/False |

    - [ ] Add `FullName` to `Members`: **Add Column → Custom Column**, formula `[FirstName] & " " & [LastName]`, type *Text*.
    - [ ] **Close & Apply.**

    ??? solution "The tidy way: one function, seven one-line queries"
        Create the function first: **New Source → Blank Query**, open the **Advanced Editor**, paste this, and rename the query `fnLoadClean`:

        ```m
        (file as text, types as list) as table =>
        let
            Source = Csv.Document(File.Contents(DataFolder & file), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
            Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
            Typed = Table.TransformColumnTypes(Promoted, types, "en-US")
        in
            Typed
        ```

        Then create one blank query per table, named as on the left below, and paste the right-hand side (without the trailing comma) into its formula bar after `=`:

        ```m
        Sales = fnLoadClean("sales.csv", {{"OrderID", type text}, {"OrderLine", Int64.Type}, {"OrderDate", type date},
            {"OrderTime", type time}, {"StoreID", type text}, {"Channel", type text}, {"MemberID", type text},
            {"ProductID", type text}, {"Quantity", Int64.Type}, {"UnitPrice", Currency.Type},
            {"DiscountAmount", Currency.Type}, {"ShipDate", type date}}),
        Products = fnLoadClean("products.csv", {{"ProductID", type text}, {"ProductName", type text}, {"Category", type text},
            {"Subcategory", type text}, {"Temperature", type text}, {"IsSeasonal", type text}, {"SeasonMonths", type text},
            {"LaunchDate", type date}, {"UnitCost", Currency.Type}, {"ListPrice", Currency.Type}}),
        Stores = fnLoadClean("stores.csv", {{"StoreID", type text}, {"StoreName", type text}, {"City", type text},
            {"State", type text}, {"Region", type text}, {"StoreType", type text}, {"OpenDate", type date},
            {"CloseDate", type date}, {"SquareFeet", Int64.Type}, {"Latitude", type number}, {"Longitude", type number}}),
        Members = Table.AddColumn(
            fnLoadClean("members.csv", {{"MemberID", type text}, {"FirstName", type text}, {"LastName", type text},
                {"Email", type text}, {"JoinDate", type date}, {"BirthYear", Int64.Type}, {"Tier", type text},
                {"HomeStoreID", type text}, {"City", type text}, {"State", type text}, {"EmailOptIn", type logical}}),
            "FullName", each [FirstName] & " " & [LastName], type text),
        Budget = fnLoadClean("budget.csv", {{"StoreID", type text}, {"Category", type text}, {"MonthStart", type date},
            {"BudgetAmount", Currency.Type}}),
        Weather = fnLoadClean("weather.csv", {{"Date", type date}, {"City", type text}, {"State", type text},
            {"HighTempF", Int64.Type}, {"LowTempF", Int64.Type}, {"PrecipIn", type number}}),
        RegionManagers = fnLoadClean("region_managers.csv", {{"Region", type text}, {"ManagerName", type text},
            {"ManagerEmail", type text}})
        ```

        Seven queries, one place that knows how to read a CSV. If the delimiter or encoding ever changes, you fix it once.

!!! check "Checkpoint A · ingredients on the counter"
    | Table | Rows |
    |---|---|
    | Sales | {{ans:d1_rows_clean}} |
    | Products | {{ans:d1_products}} |
    | Members (incl. GUEST) | {{ans:d2_members_rows}} |
    | Stores | 14 |
    | RegionManagers | 5 |
    | Budget | {{ans:d1_budget_rows_long}} |
    | Weather | {{ans:d1_weather_rows}} |

## Part B · Switch off auto date/time (5 min)

- [ ] **File → Options and settings → Options**. Under **Current File → Data Load**, find *Time intelligence* and untick **Auto date/time**. Click **OK**.
- [ ] Do the same under **Global → Data Load** so future files start clean.

!!! why "What did that just delete?"
    Until now, Power BI kept a hidden calendar table behind each of the model's {{ans:d2_autodate_tables}} date columns. Together they held {{ans:d2_autodate_rows}} rows you couldn't see, reuse or give a fiscal year. In a few minutes you'll replace them all with one `Date` table you control. (Even after today's relationships, {{ans:d2_autodate_tables_after}} columns, such as `Stores[OpenDate]`, would still get one if the setting stayed on.)

## Part C · Build the Date table (15 min)

- [ ] Go to **Table view** or **Report view** → **Modeling → New table**. Paste this into the formula bar and press ++enter++:

```dax
Date =
ADDCOLUMNS (
    CALENDAR ( DATE ( 2024, 1, 1 ), DATE ( 2026, 12, 31 ) ),
    "Year", YEAR ( [Date] ),
    "Quarter", "Q" & QUARTER ( [Date] ),
    "Month Number", MONTH ( [Date] ),
    "Month", FORMAT ( [Date], "mmm" ),
    "Year Month", FORMAT ( [Date], "yyyy-mm" ),
    "Month Start", DATE ( YEAR ( [Date] ), MONTH ( [Date] ), 1 ),
    "Weekday Number", WEEKDAY ( [Date], 2 ),
    "Weekday", FORMAT ( [Date], "ddd" ),
    "Is Weekend", WEEKDAY ( [Date], 2 ) >= 6,
    "Fiscal Year", "FY" & ( YEAR ( [Date] ) + IF ( MONTH ( [Date] ) >= 7, 1, 0 ) ),
    "Fiscal Quarter", "FQ" & ( INT ( MOD ( MONTH ( [Date] ) + 5, 12 ) / 3 ) + 1 ),
    "Fiscal Month Number", MOD ( MONTH ( [Date] ) + 5, 12 ) + 1
)
```

Read it from the inside out. `CALENDAR` makes one column called `Date` with every day in the range. `ADDCOLUMNS` adds a column for each pair of *name, expression*. The fiscal maths shifts the calendar by six months: July becomes month 1, June becomes month 12, and July 2025 belongs to **FY2026**.

- [ ] With the new `Date` table selected: **Table tools → Mark as date table** → choose the **Date** column → **OK**.
- [ ] Select the **Date** column and set **Column tools → Format** to a short date format such as `2001-03-14` (*yyyy-mm-dd*). Set **Month Start** the same way.

!!! check "Checkpoint C · the calendar"
    | Check | You should see |
    |---|---|
    | Rows in Date | {{ans:d2_date_rows}} |
    | First / last Date | {{ans:d2_date_first}} / {{ans:d2_date_last}} |
    | Distinct Month Start | {{ans:d2_date_months}} |
    | Distinct Fiscal Year | {{ans:d2_date_fy_values}} (FY2024 … FY2027) |
    | Fiscal Month Number for any July date | 1 |

??? hint "Mark as date table is greyed out, or complains"
    The column you pick must be of type **Date** (or Date/Time), contain **no blanks**, have **unique** values, and cover **whole days with no gaps**. A `CALENDAR` table always passes. If you built the table another way, check for duplicates and gaps.

??? solution "Prefer Power Query? The same table in M"
    **New Source → Blank Query**, rename it `Date`, open the **Advanced Editor** and paste:

    ```m
    let
        StartDate = #date(2024, 1, 1),
        EndDate = #date(2026, 12, 31),
        Days = List.Dates(StartDate, Duration.Days(EndDate - StartDate) + 1, #duration(1, 0, 0, 0)),
        Base = Table.FromList(Days, Splitter.SplitByNothing(), type table [Date = date]),
        AddYear = Table.AddColumn(Base, "Year", each Date.Year([Date]), Int64.Type),
        AddQuarter = Table.AddColumn(AddYear, "Quarter", each "Q" & Text.From(Date.QuarterOfYear([Date])), type text),
        AddMonthNumber = Table.AddColumn(AddQuarter, "Month Number", each Date.Month([Date]), Int64.Type),
        AddMonth = Table.AddColumn(AddMonthNumber, "Month", each Date.ToText([Date], [Format = "MMM", Culture = "en-US"]), type text),
        AddYearMonth = Table.AddColumn(AddMonth, "Year Month", each Date.ToText([Date], [Format = "yyyy-MM", Culture = "en-US"]), type text),
        AddMonthStart = Table.AddColumn(AddYearMonth, "Month Start", each Date.StartOfMonth([Date]), type date),
        AddWeekdayNumber = Table.AddColumn(AddMonthStart, "Weekday Number", each Date.DayOfWeek([Date], Day.Monday) + 1, Int64.Type),
        AddWeekday = Table.AddColumn(AddWeekdayNumber, "Weekday", each Date.ToText([Date], [Format = "ddd", Culture = "en-US"]), type text),
        AddIsWeekend = Table.AddColumn(AddWeekday, "Is Weekend", each Date.DayOfWeek([Date], Day.Monday) >= 5, type logical),
        AddFiscalYear = Table.AddColumn(AddIsWeekend, "Fiscal Year",
            each "FY" & Text.From(Date.Year([Date]) + (if Date.Month([Date]) >= 7 then 1 else 0)), type text),
        AddFiscalQuarter = Table.AddColumn(AddFiscalYear, "Fiscal Quarter",
            each "FQ" & Text.From(Number.IntegerDivide(Number.Mod(Date.Month([Date]) + 5, 12), 3) + 1), type text),
        AddFiscalMonth = Table.AddColumn(AddFiscalQuarter, "Fiscal Month Number", each Number.Mod(Date.Month([Date]) + 5, 12) + 1, Int64.Type)
    in
        AddFiscalMonth
    ```

    Note the format strings: M uses .NET formats (`MMM`, `yyyy-MM`), where capital `M` means month and small `m` means minute. DAX's `FORMAT` uses Excel-style codes, where `mmm` is the month. Both tables come out identical, and the test kitchen checks every column of every row against the same rules.

## Part D · Relationships (15 min)

- [ ] Switch to **Model view** (third icon down the left edge). Drag the tables into a rough star: `Sales` in the middle, dimensions around it, `Budget` and `Weather` off to one side for now.
- [ ] Power BI may already have **autodetected** some relationships from matching column names. Open **Modeling → Manage relationships** and compare with the table below. Delete anything that isn't on it (for example `Budget` or `Weather` links; those are Lab 2.2's job).
- [ ] Create each missing relationship, working down the table in order. Drag the column in `Sales` onto the matching column in the dimension, or use **Manage relationships → New**. *Cardinality* says how many rows can match on each side (many sales lines to one product). *Cross-filter direction* says which way filters travel.

    | From (many side) | To (one side) | Cardinality | Cross-filter direction | Active |
    |---|---|---|---|---|
    | `Sales[ProductID]` | `Products[ProductID]` | Many to one (\*:1) | Single | ✅ |
    | `Sales[StoreID]` | `Stores[StoreID]` | Many to one (\*:1) | Single | ✅ |
    | `Sales[MemberID]` | `Members[MemberID]` | Many to one (\*:1) | Single | ✅ |
    | `Sales[OrderDate]` | `Date[Date]` | Many to one (\*:1) | Single | ✅ |
    | `Sales[ShipDate]` | `Date[Date]` | Many to one (\*:1) | Single | ❌ inactive |

- [ ] Check that the `ShipDate` line is **dashed** (inactive). The order mattered: `OrderDate` already gives Date an active route to Sales, so Desktop makes the second date relationship inactive automatically.
- [ ] Click each line in turn. The properties show the two columns, the cardinality (1 and \* at the ends) and an arrow showing which way filters flow. Every arrow should point **into** `Sales`.

!!! check "Checkpoint D · five lines, one dashed"
    | Check | You should see |
    |---|---|
    | Relationships in Manage relationships | {{ans:d2_rel_21}} |
    | Inactive (dashed) | 1: `Sales[ShipDate]` → `Date[Date]` |
    | Any cross-filter set to *Both* | none |

    Prefer proof to eyeballing? Open **DAX query view**, run `EVALUATE INFO.VIEW.RELATIONSHIPS ()`, and count the rows. You'll use DAX query view properly tomorrow.

    Solid where you expected dashed, or the other way round? See [Troubleshooting: the dashed line](troubleshooting.html#ambiguous).

??? hint "Desktop says the relationship can't be created because a column has duplicate values"
    The column you dragged *to* (the one side) must be unique. If `Members[MemberID]` complains, the GUEST row was added twice, or the keep-latest de-duplication in Lab 1.2 didn't run. Check the row count against Checkpoint A.

!!! mac "On a Mac"
    If you're working in the browser instead of a VM, open the semantic model in the service and choose **Open data model**. Web model editing (generally available) lets you create and edit relationships and calculated tables, so Parts C to F work there much as they do in Desktop. Part B doesn't apply: auto date/time is a Desktop setting.

## Part E · Sort, hide and arrange (15 min)

### Sort text by a number

- [ ] In **Table view**, select `Date[Month]` → **Column tools → Sort by column → Month Number**.
- [ ] Select `Date[Weekday]` → **Sort by column → Weekday Number**.

`Year Month` (`2025-07`) and `Fiscal Quarter` (`FQ1`) already sort correctly as text, so they don't need a sort column.

### Hide the plumbing

- [ ] In the **Data pane** (or Model view), right-click each of these and choose **Hide in report view**:

    | Table | Hide | Why |
    |---|---|---|
    | Sales | `ProductID`, `StoreID`, `MemberID`, `OrderDate`, `ShipDate` | Report authors should use the dimension columns, so filters always flow from the right place |
    | Date | `Month Number`, `Weekday Number`, `Fiscal Month Number` | Sort helpers, not things people slice by |

### Hierarchies

- [ ] In the Data pane, right-click `Date[Year]` → **Create hierarchy**. Rename it `Calendar`. Right-click `Quarter` → **Add to hierarchy → Calendar**, then `Month`, then `Date`.
- [ ] Make a second hierarchy called `Fiscal`: `Fiscal Year` › `Fiscal Quarter` › `Year Month` › `Date`.

!!! pitfall "Why not Month in the fiscal hierarchy?"
    `Month` is sorted by `Month Number`, so under FY2026 it would list **Jan to Jun before Jul to Dec**, the wrong way round for a July-to-June year. `Year Month` (`2025-07`, `2025-08`, … `2026-06`) sorts chronologically within any fiscal year.

### Default summarization

- [ ] Select `Date[Year]` → **Column tools → Summarization → Don't summarize**. Do the same for `Sales[OrderLine]`.

Lab 2.3 does the full hygiene pass. These two matter now: otherwise they're summed the moment you drag them into a visual.

## Part F · A home for measures (15 min)

- [ ] **Home → Enter data**. Name the table `_Measures`, leave the single empty column alone, and click **Load**.
- [ ] Select `_Measures` in the Data pane → **New measure**, and enter:

```dax
Line Count = COUNTROWS ( Sales )
```

- [ ] With the measure selected, set **Measure tools → Format** to *Whole number* with a thousands separator.
- [ ] Right-click `_Measures[Column1]` → **Delete from model**. The table's icon changes to a calculator and it moves to the top of the Data pane.

!!! tip "Why `Line Count` and not `Net Sales`?"
    Tomorrow you build the real menu of measures (Net Sales, Orders, Avg Ticket…) and test each against known answers. Today you need only something that counts rows, to prove the relationships work. A line count is the simplest measure there is.

- [ ] In **Report view**, build three small visuals to test every relationship:
    1. A **matrix**: rows `Date[Fiscal Year]`, values `Line Count`.
    2. A **table**: `Stores[Region]`, `Line Count`.
    3. A **table**: `Products[Category]`, `Line Count`.

!!! check "Checkpoint F · the relationships at work"
    | Fiscal Year | Line Count |
    |---|---|
    | FY2024 *(Jan–Jun 2024)* | {{ans:d2_lines_fy24}} |
    | FY2025 | {{ans:d2_lines_fy25}} |
    | FY2026 | {{ans:d2_lines_fy26}} |
    | Total | {{ans:d1_rows_clean}} |

    | Region | Line Count |
    |---|---|
    | Northwest | {{ans:d2_lines_northwest}} |
    | Mountain | {{ans:d2_lines_mountain}} |
    | South | {{ans:d2_lines_south}} |
    | Midwest | {{ans:d2_lines_midwest}} |
    | Online | {{ans:d2_lines_online}} |

    | Category | Line Count |
    |---|---|
    | Espresso Bar | {{ans:d2_lines_cat_espresso}} |
    | Brewed & Tea | {{ans:d2_lines_cat_brewed}} |
    | Bakery | {{ans:d2_lines_cat_bakery}} |
    | Whole Bean | {{ans:d2_lines_cat_wholebean}} |
    | Merch | {{ans:d2_lines_cat_merch}} |

    No row says **(Blank)**, and FY2027 doesn't appear: the Date table runs to December 2026, but there are no sales after June, and the matrix hides empty rows.

??? hint "Every fiscal year shows the same number"
    That's the **repeating number**: the `OrderDate` relationship is missing or inactive, so `Date` can't filter `Sales`. Check Manage relationships. The solid line should be `OrderDate`; the dashed one `ShipDate`.

??? hint "Months come out Apr, Aug, Dec…"
    The sort-by-column step didn't stick, or you sorted a different `Month` column. Select `Date[Month]` and check **Sort by column** shows *Month Number*.

??? instructor "Facilitation notes"
    - The most common snag is a relationship autodetected the wrong way round or as many-to-many between `Budget` and `Stores`/`Products`. Have people delete anything not in the Part D table before they start.
    - People who built Day 1 without `Members[FullName]` hit errors in Day 4 tooltips. Make sure Part A's step is done.
    - If someone's Fiscal Year matrix shows FY2027 with a blank value, they've switched on *Show items with no data*. That's fine, and a nice moment to explain why.

## Stretch goals

1. **Describe it.** In Model view, select `Line Count` and add a **Description**: *Number of sales lines (order lines) in the current filter context.* Hover over the measure in the Data pane to see it.
2. **A second diagram.** Model view supports several layouts of the same model. Click **+** next to the *All tables* tab to make one, add `Sales` and *Add related tables*, and keep that as your "sales star" view.
3. **Prove the ship-date gap.** Temporarily change the `CALENDAR` end date to `DATE ( 2026, 6, 30 )`. Nothing visible changes, because ship dates use the inactive relationship. Tomorrow's *Shipped Sales* measure would send {{ans:d2_ship_after_june}} lines to (Blank). Change it back.

## What just happened

- **One calendar, under your control.** You stated the dates the model covers once, in a marked `Date` table with fiscal columns, and switched off the hidden calendars Power BI was building behind your back.
- **A star.** Five relationships turned seven separate tables into a star. Filters flow from each dimension into `Sales`, and only one way.
- **A deliberate dashed line.** `ShipDate` waits for the measures that need it, without confusing every visual.
- **Small kindnesses add up.** Sort orders, hidden plumbing and hierarchies make the model easy to use correctly. Tomorrow, the person building reports on it is you.

**Next:** [Lab 2.2 · Budget meets the weather](lab-2-2.html) connects two more fact tables to the star you just built.
