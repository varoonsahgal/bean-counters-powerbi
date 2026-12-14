---
title: "Troubleshooting"
nav: Troubleshooting
tag: "REF"
kicker: "Reference · When it goes wrong"
subtitle: "Symptom, cause, fix. Find the message or behaviour you're seeing, grouped by where it happens: install, Power Query, the model, DAX, visuals and the service."
---

**How to use this page:** press <kbd>/</kbd> and search for a word from your error message, or jump to a section. Error messages are written in *italics*. Where you see `…`, the message contains your table, column or file name.

<div class="cards">
<a class="card" href="#install"><div class="card-k">Section 1</div><h4>Install, Mac &amp; VM</h4><p>Getting Desktop running</p></a>
<a class="card" href="#power-query"><div class="card-k">Section 2</div><h4>Power Query</h4><p>Paths, combines, types, locale, firewall</p></a>
<a class="card" href="#modeling"><div class="card-k">Section 3</div><h4>Modeling</h4><p>Relationships, blank rows, sorting, dates</p></a>
<a class="card" href="#dax"><div class="card-k">Section 4</div><h4>DAX</h4><p>Totals, time intelligence, slow measures</p></a>
<a class="card" href="#visuals"><div class="card-k">Section 5</div><h4>Visuals</h4><p>Slicers, interactions, summarisation</p></a>
<a class="card" href="#service"><div class="card-k">Section 6</div><h4>Service</h4><p>Sign-up, refresh, gateways, permissions, RLS</p></a>
</div>

## Install, Mac and VM {#install}

### Which installer: Microsoft Store or the download? {#store-vs-exe}

**Both are the same product.** The **Microsoft Store** version updates itself every month and installs without admin rights, which makes it the best choice for a class laptop. The **downloadable installer** (.exe) stays on the version you installed until you update it, which suits organisations that certify one version. Pick one. Two installs side by side make it unclear which one opens your `.pbix`.

### There's no Power BI Desktop for Mac {#mac}

**Cause.** Desktop is Windows-only, and there's no native build for Apple Silicon.
**Fix.** Use a Windows 11 virtual machine, a cloud PC, or the browser-only path for the parts of the course that work in the service. The [Mac test kitchen](mac.html) compares the options, including what they cost and which labs each one supports.

### Desktop is slow, or glitches, inside a Windows-on-ARM VM {#arm}

**Cause.** On an Apple Silicon Mac, Windows 11 for ARM runs Power BI Desktop under **x64 emulation**. It works, but it's slower than native, and some users report rendering glitches or connectors that misbehave.
**Fix.** Give the VM at least 8 GB of RAM and 4 CPU cores. Install your VM app's guest tools/drivers so graphics are accelerated. Keep Windows and Desktop up to date. If a specific connector fails, try the same step in Power Query Online (a dataflow) to tell a data problem apart from an emulation problem.

### Not enough disk space for the VM {#disk}

**Cause.** A Windows 11 VM with Desktop installed needs roughly **64 GB** free, and more if you keep snapshots.
**Fix.** Free space before you start, put the VM on an external SSD, or use a cloud PC or the browser path instead. See [the Mac page](mac.html).

### Power Query is sluggish while I work {#editor-slow}

**Cause.** The editor refreshes previews in the background, and **column profiling on the entire data set** re-reads all {{ans:d1_rows_clean}} sales rows after every step.
**Fix.** Leave profiling on the top 1,000 rows while you build. Switch to the entire data set only to check a number. In **File → Options and settings → Options → Data Load**, untick *Allow data preview to download in the background* if the machine is struggling.

### Desktop keeps asking me to sign in {#sign-in}

**Cause.** Signing in connects Desktop to the service, which you need for publishing.
**Fix.** You can close the prompt and author everything in Days 1–4 without signing in. Sign in with your work or school account on Day 5.

## Power Query {#power-query}

### *DataSource.Error: Could not find a part of the path '…'* {#path-not-found}

**Cause.** The query points at a folder that doesn't exist on *this* machine. Usually it's a file built on someone else's PC, the zip was opened instead of extracted (the path points into a temp folder), or the `DataFolder` value is missing its trailing backslash (`C:\BeanCounter\rawsales`).
**Fix.** Extract the zip to `C:\BeanCounter\`. Check the `DataFolder` parameter ends in `\`: **Home → Manage Parameters**. For a file that hard-codes paths, use **Home → Data source settings → Change Source**. Then make every query build its path from `DataFolder`, as in [Lab 1.1](lab-1-1.html), so the next move is a one-line change.

### Combining the folder fails, or gives too many rows {#combine}

**Cause.** The folder holds files that aren't monthly exports: `README.txt` and `sales_2025_03 - Copy.csv`. If the README is the *first* file, it becomes the "sample" that every other file is read like, and the combine fails or produces one garbled column. If the copy is included, March 2025 is counted twice: {{ans:d1_rows_with_copy}} rows instead of {{ans:d1_rows_clean}}, with no error at all.
**Fix.** Filter the file list **before** you combine: `Extension` equals `.csv`, and `Name` doesn't contain `Copy`. If the helper queries were built from the README, delete the *Transform File* group and combine again. [Lab 1.1](lab-1-1.html)

### *Expression.Error: The column '…' of the table wasn't found.* {#column-not-found}

**Cause.** A step refers to a column by name, and that column no longer exists at that point. Either the source's header changed, or an earlier step renamed or removed it. The automatic *Changed Type* step is the usual culprit: it lists every column by name.
**Fix.** Click down the **Applied steps** until the error appears. That's the step to edit. Fix the name in the formula bar. If the source genuinely varies, remove the hard-coded *Changed Type* step and type the columns you actually use, or use `Table.SelectColumns(…, MissingField.Ignore)`.

### *DataFormat.Error: We couldn't convert to Number.* {#type-errors}

**Cause.** A type change hit a value it can't convert: `$3.45`, a `T` for trace rainfall, a blank string, a thousands separator, or a decimal comma.
**Fix.** Clean first, type second. Replace `$` with nothing, or `T` with `0` (tick **Match entire cell contents** for whole-value replacements), then change the type. To see the offending rows: **Home → Keep Rows → Keep Errors**. [Lab 1.2](lab-1-2.html), [Lab 1.3](lab-1-3.html)

### Dates error, or day and month are swapped {#locale}

**Cause.** The source writes **dd/mm/yyyy** and your PC reads **mm/dd/yyyy**, or the other way round. `13/03/2024` errors (there's no month 13). `03/04/2024` is worse: it converts silently to the wrong date.
**Fix.** Right-click the column → **Change Type → Using Locale…** → *Date*, and choose the **source's** locale: UK English (en-GB) for the loyalty file. Delete any earlier automatic *Changed Type* step that already guessed wrong. [Lab 1.2](lab-1-2.html)

### *Formula.Firewall: Query '…' (step '…') references other queries or steps, so it may not directly access a data source. Please rebuild this data combination.* {#formula-firewall}

**Cause.** One query both reads a data source **and** combines it with data from another query or source. Power Query blocks this until it knows the sources' **privacy levels**, so that data from a private source can't leak to another source.
**Fix.** Set a privacy level for each source: **File → Options and settings → Data source settings → Edit Permissions**. Course files are fine as *Organizational*. If it still appears, restructure: read each source in its own query, then combine those queries in a third. *Ignore privacy levels* (in Options → Privacy) also makes it go away, but only use it for files you alone use. [M cheat sheet](ref-m.html#privacy-levels-and-the-formulafirewall)

### Rows loaded with errors after Close & Apply {#load-errors}

**Cause.** Some values failed a type conversion during the load. Desktop loads the rest and reports the count.
**Fix.** Click **View errors** in the load dialog. Desktop creates an *Errors in …* query that shows the exact rows. Fix the cause in the original query (usually a type step), then delete the errors query.

### Extra tables in the model: Budget_Wide, Transform Sample File… {#enable-load}

**Cause.** Staging and helper queries still have **Enable load** ticked, so they load as tables, bloat the file and refresh twice.
**Fix.** Right-click the query in the Queries pane → untick **Enable load**. Then use **Close & Apply**. [Lab 1.3](lab-1-3.html)

### My numbers don't match the checkpoint {#checkpoint-mismatch}

**Cause.** Usually one of three things: profiling is looking at the top 1,000 rows only; a filter step is missing or in the wrong order; or you're looking at a step before the last one.
**Fix.** Switch profiling to the **entire data set** (status bar). Select the **last** applied step. Compare your M with the lab's solution block, step by step. If the totals are high by {{ans:d1_phantom_net}}, the copy file is back.

## Modeling {#modeling}

### *You can't create a relationship between these two columns because one of the columns must have unique values.* {#not-unique}

**Cause.** The column you meant as the "one" side has duplicates. In this course that's usually `Members` before de-duplication, a second `GUEST` row, or keys that differ only by a trailing space.
**Fix.** De-duplicate in Power Query and trim text keys. To find the duplicates: **Group By** the key with a row count, then filter count > 1. [Lab 1.2](lab-1-2.html)

### The new relationship appears as a dashed line (inactive) {#ambiguous}

**Cause.** There's already an active path between the two tables, and a second active one would make filtering **ambiguous**. Desktop creates the new relationship inactive instead. This is expected for `'Date'[Date] → Sales[ShipDate]`, because `OrderDate` already holds the active date relationship.
**Fix.** If it's intentional, leave it inactive and switch it on in a measure with `USERELATIONSHIP` ([DAX cookbook](ref-dax.html#inactive-relationship)). If not, look for a bi-directional relationship that created an unexpected loop, and set it back to single.

### A *(Blank)* item appears in a slicer or on an axis {#blank-row}

**Cause.** Some fact rows have a key with **no match** in the dimension, so the engine groups them under an automatic blank member. In this course: sales with `MemberID = "GUEST"` when the `GUEST` row wasn't added to `Members`, keys with stray spaces, or text keys compared with number keys.
**Fix.** Find the orphans with a left-anti merge ([M cheat sheet](ref-m.html#merge-and-check-for-orphans)) and fix the keys at the source of the problem. Don't hide the blank with a visual filter: the numbers under it are real sales.

### Many-to-many warning when relating Products to Budget {#many-to-many}

**Cause.** `Category` repeats in both tables, so the relationship has to be many-to-many. Desktop warns because a many-to-many relationship is often a mistake.
**Fix.** Here it's deliberate: Finance plans by category. Keep it, set **Cross filter direction** to *Single* so that `Products` filters `Budget`, and guard measures below Category level ([DAX cookbook](ref-dax.html#show-blank-below-a-level)). Anywhere else, a many-to-many warning usually means a key you expected to be unique isn't. [Lab 2.2](lab-2-2.html)

### *A circular dependency was detected* when creating a relationship or column {#circular}

**Cause.** A relationship uses a calculated column whose formula depends, through `CALCULATE` or `RELATED`, on the table at the other end.
**Fix.** Build keys and lookup columns in **Power Query**, not as DAX calculated columns. That's faster to refresh and can't go circular.

### Months sort alphabetically: Apr, Aug, Dec… {#sort-by}

**Cause.** Text sorts alphabetically unless you tell the model otherwise.
**Fix.** Select `'Date'[Month]` → **Column tools → Sort by column → Month Number**. Do the same for `Weekday` (by `Weekday Number`). Desktop refuses if the sort column has more than one value per label. You can't sort `Month` by `Month Start`, because "Jul" has three month starts. [Lab 2.1](lab-2-1.html)

### Every date column has its own little Year / Quarter / Month hierarchy {#auto-date}

**Cause.** **Auto date/time** is on. It creates a hidden date table for every date column, which bloats the model and ignores your fiscal year.
**Fix.** **File → Options and settings → Options → Current file → Data Load** → untick *Auto date/time*. Build and mark a proper Date table instead. [Lab 2.1](lab-2-1.html)

### *Mark as date table* fails {#mark-date}

**Cause.** The chosen column must be of type **Date**, unique, with no blanks and no gaps.
**Fix.** Build the table with `CALENDAR` (or `List.Dates`) over whole years, `2024-01-01` to `2026-12-31`, and mark it on the `Date` column, not on `Month Start`.

### Budget shows the same big number on every product {#budget-repeats}

**Cause.** Not a bug: the many-to-many on Category gives every product its whole category's budget.
**Fix.** Hide budget below Category with `ISINSCOPE`. See [Show blank below a level](ref-dax.html#show-blank-below-a-level). [Lab 3.3](lab-3-3.html)

## DAX {#dax}

### The total row doesn't equal the sum of the rows {#wrong-totals}

**Cause.** The total cell is evaluated in its **own** filter context: all the rows at once, not the sum of the cells above. That's correct for ratios, averages and distinct counts. A customer who visited two stores counts once in the total.
**Fix.** If the business really wants a sum of row-level results, iterate: `SUMX ( VALUES ( Stores[StoreName] ), [Your Measure] )`. Otherwise explain it. It's usually the total that's right. [DAX cookbook](ref-dax.html#common-errors-decoded)

### A time-intelligence measure returns blank, or the same as Net Sales {#ti-blank}

**Cause.** One of: the Date table isn't **marked as a date table**; the visual uses `Sales[OrderDate]` instead of `'Date'` columns; the relationship to `'Date'` is inactive or missing; or the year-end argument is missing, so `TOTALYTD` resets in January instead of July.
**Fix.** Always slice by `'Date'` columns. Check **Mark as date table**. Check the relationship. Use `TOTALYTD ( [Net Sales], 'Date'[Date], "6/30" )`. [Lab 3.3](lab-3-3.html)

### *A table of multiple values was supplied where a single value was expected.* {#multiple-values}

**Cause.** A column reference or `VALUES` returns several rows where one value is needed, for example a title measure written as `= VALUES ( Stores[StoreName] )` when two stores are selected.
**Fix.** Use `SELECTEDVALUE ( Stores[StoreName], "Several stores" )`, an aggregation, or `CONCATENATEX` to list them. [DAX cookbook](ref-dax.html#dynamic-titles)

### The measure shows the same value on every row {#same-value}

**Cause.** The filter from the visual's rows **doesn't reach** the table the measure reads. Typical case: `Avg High Temp` by store, where `Stores` isn't related to `Weather`. Other causes: a relationship in the wrong direction, or a measure that removes the filter (`ALL`, `REMOVEFILTERS`).
**Fix.** Relate the tables, or bridge them in the measure with `TREATAS` ([DAX cookbook](ref-dax.html#virtual-relationship-treatas)). Check the measure for filter removers you didn't intend.

### A measure is slow {#slow}

**Cause.** Usually an iterator over a big table with heavy logic inside, `FILTER` over a whole table instead of a column, the same sub-expression evaluated many times, or a high-cardinality column in the visual.
**Fix.** Use **Performance Analyzer** to find the slow visual, then **Copy query** and run it in DAX query view. Filter **columns**, not tables. Store repeated expressions in `VAR`s. Check the model diet ([Lab 2.3](lab-2-3.html)): an unsplit datetime column is a classic cause. [Lab 4.4](lab-4-4.html)

### My calculated column gives the same total on every row {#column-total}

**Cause.** A calculated column has a row context but no filter context, so `SUM ( Sales[Quantity] )` adds up the whole table on every row.
**Fix.** For row-level arithmetic, reference the columns directly (`Sales[Quantity] * Sales[UnitPrice]`). For "total per row's key", wrap the aggregation in `CALCULATE` to trigger context transition. Better still, ask whether it should be a **measure**.

## Visuals {#visuals}

### The slicer doesn't filter one of the visuals {#slicer}

**Cause.** One of three things. The interaction between the slicer and that visual is set to *None*. The slicer's field comes from a table that isn't related to the visual's data (a `Weather[City]` slicer can't filter `Sales`). Or the slicer is on another page and not synced.
**Fix.** Select the slicer → **Format → Edit interactions**, and set the visual's icon to *Filter*. Slice by **dimension** columns (`Stores[City]`, not `Weather[City]`). For multi-page slicers: **View → Sync slicers**.

### Clicking a bar shades the other visuals instead of filtering them {#highlight}

**Cause.** The default interaction is **cross-highlight**: other visuals show the selection as a darker part of the whole.
**Fix.** That's often what you want. To filter instead: select the source visual → **Format → Edit interactions** → choose the *Filter* icon on each target. To change the default for the whole report: **File → Options and settings → Options → Current file → Report settings** → *Change default visual interaction from cross highlighting to cross filtering*.

### Year turns into a huge meaningless number, or IDs get summed {#summarization}

**Cause.** Numeric columns get a **default summarisation** (Sum), so `Year`, `Month Number` or `SquareFeet` are added up when you drop them on a visual.
**Fix.** Select the column → **Column tools → Summarization → Don't summarize**. Better: build visuals from **measures**, and hide the raw numeric columns that measures already cover.

### The theme won't import {#theme}

**Cause.** The JSON is invalid (often a trailing comma) or uses a property your Desktop version doesn't know.
**Fix.** Start from `extras\bean-counter-theme.json` in the course zip and change one thing at a time. Paste the file into any JSON validator to find syntax errors. [Lab 4.1](lab-4-1.html)

## Service {#service}

### I can't sign up with my Gmail or Outlook.com address {#signup}

**Cause.** The Power BI service requires a **work or school** (Microsoft Entra ID) account. Personal email addresses are rejected.
**Fix.** Use your organisation's account, ideally a training or sandbox tenant your admin provides. Without one, a Microsoft 365 business trial creates a new tenant with a work account, and from there you can start a Fabric trial. The [Day 5 overview](day5.html) and [setup page](start.html) cover the options. Every Day 5 lab also has a paper track that needs no account.

### Refresh failed: credentials {#refresh-credentials}

**Cause.** The service stores its own credentials for each data source, separate from the ones Desktop used. After publishing they're missing, or they've expired.
**Fix.** Workspace → semantic model → **Settings → Data source credentials → Edit credentials**. Then refresh manually once to test before scheduling. [Lab 5.2](lab-5-2.html)

### The service says I need a gateway, or the gateway is offline {#gateway}

**Cause.** The data lives somewhere the cloud can't reach: a `C:\` path, a file share, an on-premises SQL Server. The service needs an **on-premises data gateway** running on a machine that can see the source. "Offline" means that machine is off, asleep or disconnected.
**Fix.** Better: move the files somewhere the cloud reaches directly (SharePoint/OneDrive for work, a lakehouse, a cloud database) and no gateway is needed. Otherwise install the gateway (standard mode for shared use, personal mode for one person), add the data source, and make sure the **same path exists on the gateway machine**. [Lab 5.2](lab-5-2.html)

### Refresh times out {#timeout}

**Cause.** A refresh on shared (Pro) capacity is limited to **2 hours**, and on Premium/Fabric capacity to **5 hours**.
**Fix.** Do less work per refresh: push transformations upstream so queries fold, remove unused columns, and use **incremental refresh** so only recent data is reloaded. [Lab 5.3](lab-5-3.html)

### *You don't have permission to view this* {#permission}

**Cause.** One of: you're not in the workspace or in the app's audience; the item was shared with someone else; or your **licence** doesn't allow it. A Free user can only view content that's on F64-or-larger capacity, otherwise everyone needs Pro or PPU.
**Fix.** Ask the owner to add you to the app audience (the usual front door for consumers) or the workspace with the right role. Check the workspace's licence mode. [Day 5](day5.html)

### Row-level security doesn't hide anything {#rls}

**Cause.** RLS only restricts people with **Viewer** permission (or app/share access). Workspace **Admins, Members and Contributors see everything**, whatever their role says. As the author, you're one of them. It's also possible the users were never added to the role in the service.
**Fix.** Test properly. In Desktop use **Modeling → View as**, and in the service use the semantic model's **Security → Test as role**. Add users or groups to roles in the service, under the semantic model's **Security**. Give consumers access through the app or Viewer role, not as Members. [Lab 5.1](lab-5-1.html)

### "Publish to web" looked like an easy way to share {#publish-to-web}

!!! danger "Publish to web is public"
    *Publish to web* creates a link that **anyone on the internet** can open, with no sign-in, and that search engines can index. Never use it for company data. To share inside your organisation, use an **app**, a workspace role, or **Share**. To embed in an internal site, use the secure embed option, which respects sign-in and RLS.

## Still stuck?

Before you ask a neighbour or the instructor, collect three things. That alone solves half of all problems.

1. **The exact message**, copied, not paraphrased. Or a screenshot of it with the Applied steps pane visible.
2. **Where it happens**: which query and which step, or which visual and which measure.
3. **What changed** since it last worked.

Then search this page for a word from the message, check the [DAX cookbook](ref-dax.html) or the [M cheat sheet](ref-m.html), and compare your work with the lab's solution block.
