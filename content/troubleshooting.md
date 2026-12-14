---
title: "Troubleshooting"
nav: Troubleshooting
tag: "REF"
kicker: "Reference · When it goes wrong"
subtitle: "Find what you're seeing, read the cause, follow the fix. Grouped by stage: install, Power Query, modeling, DAX, visuals and the service."
---

**How to use this page:** press <kbd>/</kbd> and search for a word from your error message, or pick a section below. Error messages are in *italics*. A `…` stands for your own table, column or file name.

!!! tip "Start with the usual suspects"
    1. [My numbers don't match the checkpoint](#checkpoint-mismatch) (Power Query) or [my measure doesn't](#dax-mismatch) (DAX)
    2. [*Could not find a part of the path*](#path-not-found)
    3. [A *(Blank)* item appears in a slicer](#blank-row)
    4. [YoY % shows a huge drop for the latest year](#yoy-cliff)
    5. [Row-level security doesn't hide anything](#rls)

<div class="cards">
<a class="card" href="#install"><div class="card-k">Section 1</div><h4>Install, Mac &amp; VM</h4><p>Getting Desktop running</p></a>
<a class="card" href="#power-query"><div class="card-k">Section 2</div><h4>Power Query</h4><p>Paths, combines, types, locale, firewall</p></a>
<a class="card" href="#modeling"><div class="card-k">Section 3</div><h4>Modeling</h4><p>Relationships, blank rows, sorting, dates</p></a>
<a class="card" href="#dax"><div class="card-k">Section 4</div><h4>DAX</h4><p>Checkpoints, totals, time intelligence, speed</p></a>
<a class="card" href="#visuals"><div class="card-k">Section 5</div><h4>Visuals</h4><p>Slicers, interactions, axes, summarization</p></a>
<a class="card" href="#service"><div class="card-k">Section 6</div><h4>Service</h4><p>Sign-up, refresh, gateways, permissions, RLS</p></a>
</div>

## Install, Mac and VM {#install}

### Which installer: Microsoft Store or the download? {#store-vs-exe}

Both are the same product. For a class laptop, pick the **Microsoft Store** version: it updates itself monthly and needs no admin rights. The **downloadable installer** (.exe) stays on its version until you update it, which suits organisations that certify one version. Install only one, or it's unclear which one opens your `.pbix`.

### There's no Power BI Desktop for Mac {#mac}

**Cause.** Desktop runs only on Windows.

**Fix.** Use a Windows 11 virtual machine, a cloud PC, or the browser path. The [Mac test kitchen](mac.html) compares the options, their cost, and which labs each supports.

### Desktop is slow, or glitches, inside a Windows-on-ARM VM {#arm}

**Cause.** On an Apple Silicon Mac, Desktop runs under **x64 emulation** in Windows 11 for ARM. It works, but slower than native, and some users report rendering glitches or misbehaving connectors.

**Fix.**

1. Give the VM at least 8 GB of RAM and 4 CPU cores, and install your VM app's guest tools.
2. Keep Windows and Desktop up to date.
3. If one connector fails, try the same step in Power Query Online (a dataflow). That separates a data problem from an emulation problem.

### Not enough disk space for the VM {#disk}

**Cause.** A Windows 11 VM with Desktop needs roughly **64 GB** free, more with snapshots.

**Fix.** Free up space, put the VM on an external SSD, or use a cloud PC or the browser path. See [the Mac page](mac.html).

### Power Query is sluggish while I work {#editor-slow}

**Cause.** The editor refreshes previews in the background. With **column profiling on the entire data set**, it re-reads all {{ans:d1_rows_clean}} sales rows after every step.

**Fix.** Profile the top 1,000 rows while you build, and switch to the entire data set only to check a number. Still slow? **File → Options and settings → Options → Data Load**, and untick *Allow data preview to download in the background*.

### Desktop keeps asking me to sign in {#sign-in}

**Cause.** Signing in links Desktop to the service. You only need that to publish.

**Fix.** Close the prompt. Days 1–4 need no sign-in. On Day 5, use your work or school account.

## Power Query {#power-query}

### *DataSource.Error: Could not find a part of the path '…'* {#path-not-found}

**Cause.** The query points at a folder that doesn't exist on *this* machine. Usually the file was built on another PC, the zip was opened instead of extracted, or `DataFolder` lacks its trailing backslash (giving `C:\BeanCounter\rawsales`).

**Fix.**

1. Extract the zip to `C:\BeanCounter\`.
2. **Home → Manage Parameters**: check that `DataFolder` ends in `\`.
3. For a file with hard-coded paths: **Home → Data source settings → Change Source**. Then make every query build its path from `DataFolder`.

**Taught in** [Lab 1.1 · Part A](lab-1-1.html).

### Combining the folder fails, or gives too many rows {#combine}

**Cause.** The folder holds two files that aren't monthly exports: `README.txt` and `sales_2025_03 - Copy.csv`.

- If the README is *first*, it becomes the sample every file is read like. The combine fails or gives one garbled column.
- If the copy gets in, March 2025 counts twice: {{ans:d1_rows_with_copy}} rows instead of {{ans:d1_rows_clean}}, with no error.

**Fix.** Filter the file list **before** you combine: `Extension` equals `.csv`, and `Name` doesn't contain `Copy`. If the helper queries came from the README, delete the *Transform File* group and combine again.

**Taught in** [Lab 1.1 · Parts B–C](lab-1-1.html).

### *Expression.Error: The column '…' of the table wasn't found.* {#column-not-found}

**Cause.** A step names a column that no longer exists at that point: the source's header changed, or an earlier step renamed or removed it. The automatic *Changed Type* step is the usual culprit, because it lists every column by name.

**Fix.**

1. Click down the **Applied steps** until the error appears. That's the step to edit.
2. Fix the column name in the formula bar.
3. If the source genuinely varies, type only the columns you use, or use `Table.SelectColumns(…, MissingField.Ignore)`.

### *DataFormat.Error: We couldn't convert to Number.* {#type-errors}

**Cause.** A type change hit a value it can't convert: `$5.30`, a `T` for trace rainfall, an empty string, a thousands separator or a decimal comma.

**Fix.** Clean first, type second.

1. To see the bad rows, add **Home → Keep Rows → Keep Errors** after the type step. Look, then delete that step.
2. Before the type step, replace the culprit: `$` with nothing, or `T` with `0` (tick **Match entire cell contents**).
3. Then change the type.

**Taught in** [Lab 1.2 · Part A](lab-1-2.html) (prices) and [Lab 1.3 · Part D](lab-1-3.html) (rainfall).

### Dates error, or day and month are swapped {#locale}

**Cause.** The source writes **dd/mm/yyyy** and your PC reads **mm/dd/yyyy**, or the reverse. `13/03/2024` errors: there's no month 13. `03/04/2024` is worse: it silently becomes the wrong date.

**Fix.** Delete any automatic *Changed Type* step that guessed. Then right-click the column → **Change Type → Using Locale…** → *Date*, with the **source's** locale: English (United Kingdom) for the loyalty file.

**Taught in** [Lab 1.2 · Part B](lab-1-2.html).

### *Formula.Firewall: Query '…' (step '…') references other queries or steps, so it may not directly access a data source. Please rebuild this data combination.* {#formula-firewall}

**Cause.** One query both reads a data source **and** combines it with another query or source. Power Query blocks this until it knows each source's **privacy level**, so private data can't leak.

**Fix.**

1. Set each source's privacy level: **File → Options and settings → Data source settings → Edit Permissions**. *Organizational* suits the course files.
2. Still there? Read each source in its own query, then combine those queries in a third.
3. *Ignore privacy levels* (**Options → Privacy**) also clears it. Use it only for files you alone use.

**More in** the [M cheat sheet](ref-m.html#privacy-levels-and-the-formulafirewall).

### Rows loaded with errors after Close & Apply {#load-errors}

**Cause.** Some values failed a type conversion. Desktop loads the rest and reports the count.

**Fix.** Click **View errors** in the load dialog to get an *Errors in …* query with the exact rows. Fix the cause in the original query (usually a type step), then delete the errors query.

### Extra tables in the model: Budget_Wide, Transform Sample File… {#enable-load}

**Cause.** Staging and helper queries still have **Enable load** ticked, so they load as tables, bloat the file and refresh twice.

**Fix.** Right-click each in the Queries pane → untick **Enable load**, then **Close & Apply**.

**Taught in** [Lab 1.3 · Part A](lab-1-3.html).

### My numbers don't match the checkpoint {#checkpoint-mismatch}

**Cause.** Usually profiling looks at the top 1,000 rows only, a filter step is missing or misplaced, or you're looking at an earlier step.

**Fix.**

1. Switch profiling to the **entire data set** (status bar, bottom-left).
2. Select the **last** applied step.
3. Compare your M with the lab's solution block, step by step.

Totals high by {{ans:d1_phantom_net}}? The copy file is back: see [Combining the folder](#combine).

## Modeling {#modeling}

### *You can't create a relationship between these two columns because one of the columns must have unique values.* {#not-unique}

**Cause.** The "one" side has duplicates. Here that's usually `Members` before de-duplication, a second `GUEST` row, or keys that differ only by a trailing space.

**Fix.** Find the duplicates with **Group By** on the key plus a row count, filtered to count > 1. Then de-duplicate in Power Query, and trim text keys.

**Taught in** [Lab 1.2 · Part B](lab-1-2.html).

### The new relationship appears as a dashed line (inactive) {#ambiguous}

**Cause.** An active path already joins the two tables, and a second would make filtering **ambiguous**, so Desktop makes the new one inactive. That's expected for `'Date'[Date] → Sales[ShipDate]`: `OrderDate` holds the active one.

**Fix.** Meant it? Leave it inactive, and switch it on in a measure with `USERELATIONSHIP` ([DAX cookbook](ref-dax.html#inactive-relationship)). Didn't? Look for a bi-directional relationship that created a loop, and set it back to *Single*.

**Taught in** [Lab 2.1 · Part D](lab-2-1.html).

### A *(Blank)* item appears in a slicer or on an axis {#blank-row}

**Cause.** Some fact rows have a key with **no match** in the dimension, so the engine groups them under an automatic blank member. Usual suspects: `GUEST` sales with no `GUEST` row in `Members`, keys with stray spaces, or text keys compared with number keys.

**Fix.** Find the orphans with a left-anti merge ([M cheat sheet](ref-m.html#merge-and-check-for-orphans)), and fix the keys in Power Query. Don't hide the blank with a visual filter: the numbers under it are real sales.

**Taught in** [Lab 2.4 · Part C](lab-2-4.html).

### Many-to-many warning when relating Products to Budget {#many-to-many}

**Cause.** `Category` repeats in both tables, so the relationship must be many-to-many. Desktop warns because that's often a mistake.

**Fix.** Here it's deliberate: Finance plans by category. Keep it, set **Cross filter direction** to *Single* (`Products` filters `Budget`), and guard budget measures below Category ([DAX cookbook](ref-dax.html#show-blank-below-a-level)). Anywhere else, the warning usually means a key you expected to be unique isn't.

**Taught in** [Lab 2.2 · Part B](lab-2-2.html).

### *A circular dependency was detected* when creating a relationship or column {#circular}

**Cause.** A relationship uses a calculated column whose formula depends on the table at the other end, through `CALCULATE` or `RELATED`.

**Fix.** Build keys and lookup columns in **Power Query**, not DAX. They refresh faster and can't go circular.

### Months sort alphabetically: Apr, Aug, Dec… {#sort-by}

**Cause.** Text sorts alphabetically unless you say otherwise.

**Fix.** Select `'Date'[Month]` → **Column tools → Sort by column → Month Number**. Sort `Weekday` by `Weekday Number` the same way. The sort column needs one value per label, so `Month Start` won't work: "Jul" has three month starts.

**Taught in** [Lab 2.1 · Part E](lab-2-1.html).

### Every date column has its own little Year / Quarter / Month hierarchy {#auto-date}

**Cause.** **Auto date/time** is on. It builds a hidden date table per date column, which bloats the model and ignores your fiscal year.

**Fix.** **File → Options and settings → Options → Current file → Data Load** → untick *Auto date/time*. Build and mark a proper Date table instead.

**Taught in** [Lab 2.1 · Parts B–C](lab-2-1.html).

### *Mark as date table* fails {#mark-date}

**Cause.** The column must be type **Date**, unique, with no blanks and no gaps.

**Fix.** Build the table over whole years (`2024-01-01` to `2026-12-31`) with `CALENDAR` or `List.Dates`. Mark it on `Date`, not `Month Start`.

**Taught in** [Lab 2.1 · Part C](lab-2-1.html).

### Budget shows the same big number on every product {#budget-repeats}

**Cause.** Not a bug: the many-to-many on Category gives every product its whole category's budget.

**Fix.** Return blank below Category with `ISINSCOPE` ([Show blank below a level](ref-dax.html#show-blank-below-a-level)).

**Taught in** [Lab 3.3 · Part G](lab-3-3.html).

## DAX {#dax}

### My measure doesn't match the checkpoint {#dax-mismatch}

**Cause.** Usually the question differs, not the formula. Look for:

- a slicer or filter still set on the page
- **Year** where the checkpoint says **Fiscal Year**. Calendar 2026 has sales for January–June only; FY2026 is July 2025 to June 2026.
- a measure written differently from the lab's

**Fix.** Run the measure in DAX query view, where no slicers apply ([templates](ref-dax.html#testing-in-dax-query-view)). Compare it with the lab's solution block or [day3-measures.dax](downloads/day3-measures.dax) (also in the zip's `extras` folder).

### The total row doesn't equal the sum of the rows {#wrong-totals}

**Cause.** The total cell has its **own** filter context: all the rows at once, not the sum of the cells above. That's correct for ratios, averages and distinct counts. A customer who visited two stores counts once in the total.

**Fix.** The total is usually right, so explain it. If the business wants a sum of row-level results, iterate: `SUMX ( VALUES ( Stores[StoreName] ), [Your Measure] )`.

**More in** the [DAX cookbook](ref-dax.html#common-errors-decoded).

### YoY % shows a huge drop for the latest year {#yoy-cliff}

**Cause.** Sales end on {{ans:d1_last_order_date}}, but the `2026` row covers the whole year. A plain `SAMEPERIODLASTYEAR` shifts every date, so six months of 2026 meet twelve months of 2025.

**Fix.** Shift only dates that have sales, as the course's `Net Sales PY` does ([DAX cookbook](ref-dax.html#time-intelligence)). Or report by fiscal year: FY2026 is complete.

**Taught in** [Lab 3.3 · Parts B–C](lab-3-3.html).

### A time-intelligence measure returns blank, or the same as Net Sales {#ti-blank}

**Cause.** The Date table isn't **marked as a date table**, the visual uses `Sales[OrderDate]` instead of a `'Date'` column, or the relationship to `'Date'` is missing or inactive.

**Fix.** Check **Mark as date table** and the relationship in Model view. Slice by `'Date'` columns only.

**Taught in** [Lab 3.3 · Part A](lab-3-3.html).

### Fiscal YTD restarts in January, or Desktop rejects `"6-30"` {#year-end}

**Cause.** `TOTALYTD` needs the fiscal **year-end** as its third argument; without it, the total restarts on 1 January. The text is read in your locale, so `"6-30"` may be rejected outside US English.

**Fix.** Use `TOTALYTD ( [Net Sales], 'Date'[Date], "6-30" )`. If your locale rejects it, write `"30 June"`.

**Taught in** [Lab 3.3 · Part D](lab-3-3.html).

### *A table of multiple values was supplied where a single value was expected.* {#multiple-values}

**Cause.** Something returns several rows where one value is needed, like a title measure `= VALUES ( Stores[StoreName] )` with two stores selected.

**Fix.** Use `SELECTEDVALUE ( Stores[StoreName], "Several stores" )`, an aggregation, or `CONCATENATEX` to list the values.

**More in** the [DAX cookbook](ref-dax.html#dynamic-titles).

### The measure shows the same value on every row {#same-value}

**Cause.** The filter from the visual's rows **doesn't reach** the table the measure reads. Typical case: `Avg High Temp` by store, because `Stores` isn't related to `Weather`. Or a relationship points the wrong way, or the measure removes the filter (`ALL`, `REMOVEFILTERS`).

**Fix.** Relate the tables, or bridge them with `TREATAS` ([DAX cookbook](ref-dax.html#virtual-relationship-treatas)). Check for filter removers you didn't intend.

**Taught in** [Lab 3.3 · Part H](lab-3-3.html).

### A measure is slow {#slow}

**Cause.** Usually one of these:

- an iterator over a big table, with heavy logic inside
- `FILTER` over a whole table instead of a column
- a sub-expression evaluated many times
- a high-cardinality column on the visual

**Fix.**

1. Find the slow visual with **Performance analyzer**. **Copy query**, and run it in DAX query view.
2. Filter **columns**, not tables, and store repeated expressions in `VAR`s.
3. Check the model diet: an unsplit datetime column is a classic cause ([Lab 2.3](lab-2-3.html)).

**Taught in** [Lab 4.4 · Part A](lab-4-4.html).

### My calculated column gives the same total on every row {#column-total}

**Cause.** A calculated column has a row context but no filter context, so `SUM ( Sales[Quantity] )` adds up the whole table on every row.

**Fix.** For row arithmetic, reference columns directly: `Sales[Quantity] * Sales[UnitPrice]`. For a total per row's key, wrap the aggregation in `CALCULATE` to trigger context transition. Better still, ask whether it should be a **measure**.

**Taught in** [Lab 3.1 · Part B](lab-3-1.html) and [Lab 3.2 · Part A](lab-3-2.html).

## Visuals {#visuals}

### The slicer doesn't filter one of the visuals {#slicer}

**Cause.** One of three things:

- the interaction for that visual is set to *None*
- the slicer's table isn't related to the visual's data (a `Weather[City]` slicer can't filter `Sales`)
- the slicer is on another page, and isn't synced

**Fix.**

1. Select the slicer → **Format → Edit interactions**, and set the visual's icon to *Filter*.
2. Slice by **dimension** columns: `Stores[City]`, not `Weather[City]`.
3. For slicers across pages: **View → Sync slicers**.

### Clicking a bar shades the other visuals instead of filtering them {#highlight}

**Cause.** The default interaction is **cross-highlight**: other visuals show your selection as a darker part of the whole.

**Fix.** Often that's what you want. To filter instead, select the source visual → **Format → Edit interactions**, and pick the *Filter* icon on each target. For the whole report: **File → Options and settings → Options → Current file → Report settings** → *Change default visual interaction from cross highlighting to cross filtering*.

**Taught in** [Lab 4.2 · Part B](lab-4-2.html).

### The hour chart has a continuous axis, not one bar per hour {#axis-type}

**Cause.** `Order Hour` is a number, so Desktop makes the axis continuous.

**Fix.** **Format → X-axis**, and set **Type** to **Categorical**.

**Taught in** [Lab 4.2 · Part A](lab-4-2.html).

### Year turns into a huge meaningless number, or IDs get summed {#summarization}

**Cause.** Numeric columns default to **Sum**, so `Year`, `Month Number` or `SquareFeet` add up when you drop them on a visual.

**Fix.** Select the column → **Column tools → Summarization → Don't summarize**. Better: build visuals from **measures**, and hide the raw numeric columns they cover.

**Taught in** [Lab 2.1 · Part E](lab-2-1.html).

### The theme won't import {#theme}

**Cause.** The JSON is invalid (often a trailing comma), or uses a property your Desktop version doesn't know.

**Fix.** Start from `extras\bean-counter-theme.json` in the course zip, change one thing at a time, and paste the file into any JSON validator to find syntax errors.

**Taught in** [Lab 4.1 · Part A](lab-4-1.html).

## Service {#service}

### I can't sign up with my Gmail or Outlook.com address {#signup}

**Cause.** The service needs a **work or school** (Microsoft Entra ID) account. It rejects personal addresses.

**Fix.** Use your organisation's account, ideally a training or sandbox tenant from your admin. Without one, a Microsoft 365 business trial creates a tenant with a work account, and from there you can start a Fabric trial. See the [Day 5 overview](day5.html) and [setup page](start.html). Every Day 5 lab also has a paper track that needs no account.

### Refresh failed: credentials {#refresh-credentials}

**Cause.** The service keeps its own credentials per data source, separate from Desktop's. After publishing, they're missing or expired.

**Fix.** Workspace → semantic model → **Settings → Data source credentials → Edit credentials**. Refresh once by hand to test, then schedule it.

**Taught in** [Lab 5.2](lab-5-2.html), service track.

### The service says I need a gateway, or the gateway is offline {#gateway}

**Cause.** The data lives where the cloud can't reach: a `C:\` path, a file share, an on-premises SQL Server. That needs an **on-premises data gateway** on a machine that can see the source. "Offline" means that machine is off, asleep or disconnected.

**Fix.** Better: move the files somewhere the cloud reaches (SharePoint or OneDrive for work, a lakehouse, a cloud database), and no gateway is needed. Otherwise install the gateway (standard mode for shared use, personal for one person) and add the data source. The **same path must exist on the gateway machine**.

**Taught in** [Lab 5.2](lab-5-2.html), service track.

### Refresh times out {#timeout}

**Cause.** A refresh may run **2 hours** on shared (Pro) capacity and **5 hours** on Premium or Fabric capacity.

**Fix.** Do less per refresh: push transformations upstream so queries fold, remove unused columns, and use **incremental refresh** so only recent data reloads.

**Taught in** [Lab 5.3](lab-5-3.html).

### *You don't have permission to view this* {#permission}

**Cause.** You're not in the workspace or the app's audience; the item was shared with someone else; or your **licence** doesn't allow it. A Free user can view only content on F64-or-larger capacity. Otherwise everyone needs Pro or PPU.

**Fix.** Ask the owner to add you to the app audience (the usual front door for consumers), or to the workspace with the right role. Check the workspace's licence mode.

**More in** the [Day 5 overview](day5.html).

### View as shows every region, or nothing at all {#view-as}

**Cause.** In Desktop's **View as** dialog, *Other user* only sets what `USERPRINCIPALNAME()` returns. Ticking the role applies the filter.

- **Every region:** only *Other user* was ticked, or the `RegionManagers`–`Stores` relationship is missing, so the filter never reaches `Stores`.
- **Nothing:** the email matches no row in `RegionManagers`. That's the safe failure, and what your own email shows.

**Fix.** Tick **both** *Other user* and the role, and type the email exactly as it appears in `RegionManagers`.

**Taught in** [Lab 5.1 · Part D](lab-5-1.html).

### Row-level security doesn't hide anything {#rls}

**Cause.** RLS restricts only **Viewers** and people with app or share access. Workspace **Admins, Members and Contributors see everything**, and as the author you're one of them. Or nobody was added to the role in the service.

**Fix.**

1. Test properly: **Modeling → View as** in Desktop ([above](#view-as)), and **Security → Test as role** on the semantic model in the service.
2. Add users or groups to roles under the semantic model's **Security** in the service.
3. Give consumers the app or the Viewer role, not Member.

**Taught in** [Lab 5.1](lab-5-1.html).

### "Publish to web" looked like an easy way to share {#publish-to-web}

!!! danger "Publish to web is public"
    *Publish to web* creates a link that **anyone on the internet** can open, with no sign-in, and that search engines can index. Never use it for company data. To share inside your organisation, use an **app**, a workspace role, or **Share**. To embed in an internal site, use the secure embed option, which respects sign-in and RLS.

## Still stuck?

Before you ask a neighbour or the instructor, collect three things. Often that alone shows you the problem.

1. **The exact message**, copied, not paraphrased. Or a screenshot with the Applied steps pane visible.
2. **Where it happens**: which query and step, or which visual and measure.
3. **What changed** since it last worked.

Then search this page for a word from the message, check the [DAX cookbook](ref-dax.html) or [M cheat sheet](ref-m.html), and compare your work with the lab's solution block.
