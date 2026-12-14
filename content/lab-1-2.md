---
title: "Lab 1.2 · Sorting the beans"
nav: Sorting the beans
tag: "1.2"
kicker: "Day 1 · Lab 2 of 4"
subtitle: "The menu file stores prices as text with a dollar sign, and the loyalty CRM export is a museum of bad data: SHOUTED names, UK dates, fifteen spellings of three tiers, and members who appear twice. Clean both, repeatably."
duration: 75 min
level: Core
tools: Power BI Desktop · Power Query
mac: Windows VM, or Power Query Online
lab: true
---

!!! story "The ticket"
    *"Marketing wants to email Gold and Reserve members about the new single-origin beans. The CRM export says we have 5,150 members. I'm pretty sure we don't."*
    — Loyalty Programme Manager

## What you'll build

- `Products`: 42 menu items with real numeric prices and exactly **five** categories
- `Members`: one row per loyalty member (the *newest* version of each), plus a `GUEST` row for walk-ins

**Skills:** Trim and Clean · Replace Values · conditional columns · split by delimiter · Capitalize Each Word · change type *using locale* · Remove Duplicates · Group By with a custom aggregation · `#table` · reading the M the UI writes

## Part A · Products (20 min)

- [ ] In Power Query: **Home → New Source → Text/CSV** → `C:\BeanCounter\raw\products.csv` → **OK**. Rename the query `Products`.
- [ ] Point it at the parameter. In the **Source** step, change the path to `DataFolder & "products.csv"`:

```m
= Csv.Document(File.Contents(DataFolder & "products.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv])
```

- [ ] Rename the columns to remove spaces: `ProductID`, `ProductName`, `SeasonMonths`, `LaunchDate`, `UnitCost`, `ListPrice`. Double-click each header.
- [ ] Turn on **View → Column distribution**. Look at **Category**: how many distinct values does it show?

!!! check "Checkpoint A1 · how many categories?"
    | Column | Distinct values |
    |---|---|
    | Category *(as delivered)* | {{ans:d1_categories_raw}} |

    The menu has five categories. Where do the other three come from?

??? hint "Look closely"
    Select the **Category** column → **Transform → Format → Trim**. Trailing spaces make `"Bakery "` and `"Bakery"` different values. In a chart they'd be two bars with the same label.

- [ ] **Category → Transform → Format → Trim.** Distinct values drop to {{ans:d1_categories_trimmed}}.
- [ ] **ListPrice** holds text like `$5.30`. Select it → **Transform → Replace Values** → find `$`, replace with nothing → **OK**.
- [ ] Set types: **UnitCost** and **ListPrice** → *Fixed decimal number*. **LaunchDate** → *Date*.
- [ ] **Add Column → Conditional Column** named `IsSeasonal`: *if* `SeasonMonths` *equals* (leave empty) *then* `No` *else* `Yes`.

!!! why "Why strip the $ instead of letting Power Query convert it?"
    On a US-locale PC, Power Query *may* convert `$5.30` to a number. On a UK or German PC the same file fails or produces errors. Removing the symbol explicitly makes the query behave the same on every machine and in the service, which runs in its own locale.

!!! check "Checkpoint A2 · Products"
    | Check | You should see |
    |---|---|
    | Rows | {{ans:d1_products}} |
    | Distinct Category | {{ans:d1_categories_trimmed}} |
    | Average ListPrice *(View → Column profile, then select the column)* | {{ans:d1_avg_list_price}} |
    | Maximum ListPrice | {{ans:d1_max_list_price}} |

## Part B · The loyalty CRM export (40 min)

- [ ] **New Source → Text/CSV** → `loyalty_members.csv`. Rename the query `Members`, and switch its Source path to `DataFolder & "loyalty_members.csv"`, as before.
- [ ] **Delete the automatic *Changed Type* step** (click the ✕ next to it in Applied Steps). You'll set every type deliberately.
- [ ] Note the row count in the status bar, then set column profiling to **entire data set**.

!!! check "Checkpoint B1 · as delivered"
    | Check | You should see |
    |---|---|
    | Rows | {{ans:d1_members_raw}} |
    | Distinct values in **Tier** | {{ans:d1_tier_variants_raw}} |

### B1. Exact duplicates

- [ ] Select **all columns** (click the first header, then ++ctrl+a++) → **Home → Remove Rows → Remove Duplicates**.

The export ran twice for one batch, so {{ans:d1_members_exact_dupes}} rows were byte-for-byte copies. You now have {{ans:d1_members_after_exact}} rows. **That still isn't one row per member.** Keep going.

### B2. Tier: fifteen spellings of three things

- [ ] Select **Tier** → **Transform → Format → Trim**, then **Format → Capitalize Each Word**.
- [ ] Column distribution now shows three values: `Bean`, `Gold`, `Reserve`.

### B3. Names and locations

`Member Name` looks like `HOWARD, Layla`, `garcia, luis` or `Nguyen, Mei`: *last, first*, in any case.

- [ ] Select **Member Name** → **Home → Split Column → By Delimiter** → *Custom* `, ` (comma **and** space) → *Left-most delimiter* → **OK**.
- [ ] Rename the two new columns `LastName` and `FirstName`. Select both → **Transform → Format → Capitalize Each Word**.
- [ ] Split **Location** (`Austin, TX`) the same way into `City` and `State`.

### B4. Dates that mean the 13th month

- [ ] Look at **Joined**: values like `28/09/2023` and `12/10/2025`. The CRM is set to UK format: day, then month.
- [ ] Right-click **Joined** → **Change Type → Using Locale…** → Data type **Date**, Locale **English (United Kingdom)** → **OK**. Rename the column `JoinDate`.

!!! pitfall "Why not just *Change Type → Date*?"
    On a US-locale PC, `28/09/2023` becomes an **Error**, since there's no month 28. Worse, `12/10/2025` *succeeds* as **December 10**, not 12 October. Half your dates are wrong and nothing tells you. *Using Locale* states what the **source** means, whatever your PC's settings.

### B5. Opt-in: Y, yes, TRUE, 1…

- [ ] **Add Column → Custom Column**, name `EmailOptIn`, formula:

```m
List.Contains({"y", "yes", "true", "1"}, Text.Lower([#"Email Opt-In"]))
```

- [ ] Set **EmailOptIn** to type *True/False*, then remove the original **Email Opt-In** column.

### B6. Keep the newest version of each member

Search the **Member ID** column for `M10001`. Some members appear **twice**: an older row, often with an `@example.net` email and a lower tier, and a newer one. **Last Updated** tells you which is current.

- [ ] Set **Last Updated** to type *Date/Time*.
- [ ] **Home → Group By** → *Basic* → Group by **Member ID** → New column name `Latest`, Operation **All Rows** → **OK**.
- [ ] Now teach the step a better trick. In the formula bar, replace `each _, type table […]` (the end of the step) with `each Table.Max(_, "Last Updated"), type record`, so the step reads:

```m
= Table.Group(#"Changed Type1", {"Member ID"}, {{"Latest", each Table.Max(_, "Last Updated"), type record}})
```

- [ ] Click the expand icon on **Latest** → untick **Member ID** and **Use original column name as prefix** → **OK**.

!!! check "Checkpoint B6 · one row per member"
    | Check | You should see |
    |---|---|
    | Rows after exact de-dupe | {{ans:d1_members_after_exact}} |
    | Stale versions removed | {{ans:d1_members_stale}} |
    | Rows now | **{{ans:d1_members_final}}** |
    | Distinct Member ID | {{ans:d1_members_final}} |

!!! why "Why not *sort by Last Updated descending, then Remove Duplicates*?"
    It's the most common answer online, and it's **not guaranteed**. Power Query doesn't promise that Remove Duplicates keeps the first row of a sort, because the engine may reorder rows (people add `Table.Buffer` to force it). `Table.Max` inside a Group By states the intent directly: *for each member, the row with the largest Last Updated*. It's correct by construction.

### B7. Tidy, type and add the guest

- [ ] Rename: `Member ID` → `MemberID`, `Birth Year` → `BirthYear`, `Home Store` → `HomeStoreID`. Remove **Last Updated** (it has done its job).
- [ ] Types: **BirthYear** → *Whole number* (blanks become null, which is correct: unknown), **JoinDate** → *Date*.
- [ ] Add the walk-in customer. Click **fx** next to the formula bar to add a step, and enter (use your last step's name):

```m
= Table.Combine({#"Changed Type2", #table(type table [MemberID = text, FirstName = text, LastName = text, Tier = text, EmailOptIn = logical], {{"GUEST", "Guest", "Customer", "Guest", false}})})
```

`Table.Combine` appends two tables. Columns the guest row doesn't have (Email, City…) are filled with null.

!!! check "Checkpoint B7 · the members ticket"
    | Check | You should see |
    |---|---|
    | Rows (members + guest) | {{ans:d1_members_final}} + 1 |
    | Tier = Bean | {{ans:d1_tier_bean}} |
    | Tier = Gold | {{ans:d1_tier_gold}} |
    | Tier = Reserve | {{ans:d1_tier_reserve}} |
    | Members with no BirthYear | {{ans:d1_members_blank_birthyear}} |
    | Share opted in to email | {{ans:d1_optin_pct}} |

    So the answer to the Loyalty Manager is **{{ans:d1_members_final}}** members, not 5,150. Marketing's Gold + Reserve list is {{ans:d1_tier_gold}} + {{ans:d1_tier_reserve}} people. Before anyone hits send, filter to `EmailOptIn = true`.

??? solution "Full M · Products"
    ```m
    let
        Source = Csv.Document(File.Contents(DataFolder & "products.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
        Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
        Renamed = Table.RenameColumns(Promoted, {{"Product ID", "ProductID"}, {"Product Name", "ProductName"},
            {"Season Months", "SeasonMonths"}, {"Launch Date", "LaunchDate"}, {"Unit Cost", "UnitCost"}, {"List Price", "ListPrice"}}),
        Trimmed = Table.TransformColumns(Renamed, {{"Category", Text.Trim, type text}}),
        NoDollar = Table.ReplaceValue(Trimmed, "$", "", Replacer.ReplaceText, {"ListPrice"}),
        Typed = Table.TransformColumnTypes(NoDollar, {{"UnitCost", Currency.Type}, {"ListPrice", Currency.Type}, {"LaunchDate", type date}}, "en-US"),
        Seasonal = Table.AddColumn(Typed, "IsSeasonal", each if [SeasonMonths] = "" or [SeasonMonths] = null then "No" else "Yes", type text)
    in
        Seasonal
    ```

??? solution "Full M · Members"
    ```m
    let
        Source = Csv.Document(File.Contents(DataFolder & "loyalty_members.csv"), [Delimiter = ",", Columns = 10, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
        Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
        Deduped = Table.Distinct(Promoted),
        TierFixed = Table.TransformColumns(Deduped, {{"Tier", each Text.Proper(Text.Trim(_)), type text}}),
        SplitName = Table.SplitColumn(TierFixed, "Member Name", Splitter.SplitTextByEachDelimiter({", "}, QuoteStyle.Csv, false), {"LastName", "FirstName"}),
        ProperNames = Table.TransformColumns(SplitName, {{"LastName", Text.Proper, type text}, {"FirstName", Text.Proper, type text}}),
        SplitLocation = Table.SplitColumn(ProperNames, "Location", Splitter.SplitTextByEachDelimiter({", "}, QuoteStyle.Csv, false), {"City", "State"}),
        UkDates = Table.TransformColumnTypes(SplitLocation, {{"Joined", type date}}, "en-GB"),
        OptIn = Table.AddColumn(UkDates, "EmailOptIn", each List.Contains({"y", "yes", "true", "1"}, Text.Lower([#"Email Opt-In"])), type logical),
        Updated = Table.TransformColumnTypes(OptIn, {{"Last Updated", type datetime}}, "en-US"),
        Latest = Table.Group(Updated, {"Member ID"}, {{"Latest", each Table.Max(_, "Last Updated"), type record}}),
        Expanded = Table.ExpandRecordColumn(Latest, "Latest",
            {"LastName", "FirstName", "Email", "Joined", "Birth Year", "Tier", "Home Store", "City", "State", "EmailOptIn"}),
        Renamed = Table.RenameColumns(Expanded, {{"Member ID", "MemberID"}, {"Joined", "JoinDate"}, {"Birth Year", "BirthYear"}, {"Home Store", "HomeStoreID"}}),
        Typed = Table.TransformColumnTypes(Renamed, {{"BirthYear", Int64.Type}, {"JoinDate", type date}, {"EmailOptIn", type logical},
            {"FirstName", type text}, {"LastName", type text}, {"Email", type text}, {"HomeStoreID", type text}, {"City", type text}, {"State", type text}}),
        WithGuest = Table.Combine({Typed, #table(type table [MemberID = text, FirstName = text, LastName = text, Tier = text, EmailOptIn = logical],
            {{"GUEST", "Guest", "Customer", "Guest", false}})})
    in
        WithGuest
    ```

## Stretch goals

1. **Full name.** Add `FullName = [FirstName] & " " & [LastName]`. Day 4 uses it in tooltips.
2. **Age band.** From `BirthYear`, add `AgeBand` with values `Under 25`, `25–39`, `40–59`, `60+` and `Unknown`. Do it with **Add Column → Conditional Column**, then read the M it wrote.
3. **Prove the de-dupe.** Before the Group By, add a temporary step `= Table.RowCount(Table.Distinct(Table.SelectColumns(#"Changed Type1", {"Member ID"})))`. It should return {{ans:d1_members_final}}. Delete the step afterwards (it returns a number, not a table).

## What just happened

- **Trim, Capitalize and Replace** fixed values that *looked* identical but weren't. This is the most common source of "why are there two bars for Bakery?".
- **Locale** belongs to the *data*, not to your PC. Say what the source means.
- **De-duplication has two layers.** Exact duplicates were a technical glitch. Multiple *versions* of a member were a business rule ("newest wins") that you had to state explicitly.
- You read and edited M in the formula bar. You don't need to *write* M from scratch, but being able to adjust what the UI wrote is a superpower.
