---
title: "Day 2 · The Roast"
nav: Day 2 overview
tag: "D2"
kicker: "Day 2 · Model · Light roast"
subtitle: "Roasting turns green beans into something worth drinking. Today Day 1's seven clean tables become a lean star schema with a fiscal calendar. Then you break a classmate's model on purpose."
duration: 6.5 hours
---

## Today at a glance

<ul class="agenda">
<li><span class="t">09:00 – 09:20</span><span class="a">Day 1 recap &amp; catch-up check</span><span class="d">Everyone has seven tables loaded, from their own file or from the clean files</span></li>
<li><span class="t">09:20 – 10:15</span><span class="a"><a href="#why-a-model-at-all">Why a model at all?</a> &amp; <a href="#relationships-and-filter-flow">relationships</a></span><span class="d">Star schema and grain, facts and dimensions, cardinality, filter direction, the blank row</span></li>
<li class="brk"><span class="t">10:15 – 10:30</span><span class="a">Break</span></li>
<li><span class="t">10:30 – 10:55</span><span class="a"><a href="#date-tables">Date tables</a></span><span class="d">Auto date/time and its hidden cost, CALENDAR vs Power Query, marking, fiscal years</span></li>
<li><span class="t">10:55 – 12:10</span><span class="a"><a href="lab-2-1.html">Lab 2.1 · Laying out the star</a></span><span class="d">Date table, five relationships, sort orders, hierarchies, a home for measures</span></li>
<li class="brk"><span class="t">12:10 – 13:00</span><span class="a">Lunch</span></li>
<li><span class="t">13:00 – 13:30</span><span class="a"><a href="#several-facts-different-grains">Several facts, different grains</a></span><span class="d">Conformed dimensions, many-to-many, the repeating-number symptom</span></li>
<li><span class="t">13:30 – 14:20</span><span class="a"><a href="lab-2-2.html">Lab 2.2 · Budget meets the weather</a></span><span class="d">Budget at month × store × category, weather by city × day, and the traps between them</span></li>
<li><span class="t">14:20 – 14:45</span><span class="a"><a href="#vertipaq-in-ten-minutes">VertiPaq in ten minutes</a> &amp; <a href="#model-hygiene">hygiene</a></span><span class="d">Columnar storage, dictionaries, why cardinality is the bill</span></li>
<li class="brk"><span class="t">14:45 – 15:00</span><span class="a">Break</span></li>
<li><span class="t">15:00 – 15:45</span><span class="a"><a href="lab-2-3.html">Lab 2.3 · The VertiPaq diet</a></span><span class="d">Measure the model, count distinct values, add Order Hour, decide what to cut</span></li>
<li><span class="t">15:45 – 16:30</span><span class="a"><a href="lab-2-4.html">Lab 2.4 · Sabotage &amp; swap</a></span><span class="d">Break three things in a copy of your model; your partner diagnoses them from symptoms alone</span></li>
<li><span class="t">16:30 – 16:45</span><span class="a"><a href="#knowledge-check">Knowledge check &amp; wrap</a></span></li>
</ul>

By the end of today you can:

- build a star schema around a marked, fiscal `Date` table, and explain why it beats one wide table ([Lab 2.1](lab-2-1.html))
- choose cardinality and cross-filter direction on purpose, and spot an ambiguous path before Desktop does ([Lab 2.1](lab-2-1.html))
- state the grain of a fact table in one sentence, and connect facts at a coarser grain without double counting ([Lab 2.2](lab-2-2.html))
- name the questions a coarse fact can't answer, and recognise Power BI answering them anyway ([Lab 2.2](lab-2-2.html))
- explain a model's size in terms of cardinality, and make it smaller without losing anything people need ([Lab 2.3](lab-2-3.html))
- diagnose a broken model from its symptoms: (Blank) rows, repeated totals, odd sort orders ([Lab 2.4](lab-2-4.html))

## Why a model at all?

On Day 1 you loaded seven tidy tables. You *could* merge them into one enormous table, with store name, city, product name, category and member tier written out on every one of the {{ans:d1_rows_clean}} sales lines. Many first reports start that way. It breaks down quickly:

- **Every attribute repeats.** The name of each of 14 stores is stored hundreds of thousands of times.
- **The budget doesn't fit.** Budget is set per store, per category, per month. There's no sensible way to staple it onto order lines without repeating or splitting it.
- **Every new question means a new merge.** A weather column, a manager column, a fiscal-year column… the table keeps widening and every refresh gets slower.

A **semantic model** keeps each kind of thing in its own table and connects them with relationships. The shape that works best for Power BI is the **star schema**.

### Facts and dimensions

| | Fact table | Dimension table |
|---|---|---|
| Holds | Events and measurements: things that *happened* | Descriptions: the *who, what, where, when* |
| Shape | Long and narrow. Many rows, mostly keys and numbers | Short and wide. Few rows, many descriptive columns |
| Changes | New rows arrive every day | Rows change slowly |
| Bean Counter | `Sales`, `Budget`, `Weather` | `Products`, `Stores`, `Members`, `Date`, `RegionManagers` |
| In visuals | Gets aggregated (summed, counted, averaged) | Goes on axes, rows, slicers and filters |

### Grain: the first question about any fact table

The **grain** is what one row represents. Say it out loud before you build anything:

- `Sales`: **one line of one order** (a latte on receipt BC10012345).
- `Budget`: **one store × one category × one month**.
- `Weather`: **one city × one day**.

Two facts can only be compared at a grain they share. Sales and Budget share store, category and month, so "budget vs actual by store by month" works. Budget has no product, so "budget for the oat-milk latte" is a question the data can't answer. You'll see Power BI answer it anyway, wrongly, in Lab 2.2.

<figure class="diagram">
<svg viewBox="0 0 760 360" role="img" aria-label="The Bean Counter star schema. Sales sits in the middle, filtered by Products, Stores, Members and Date. Budget is filtered by Products on Category, by Stores and by Date. Weather is filtered by Date only and is deliberately not related to Stores. RegionManagers will filter Stores from Day 5.">
<defs>
<marker id="d2a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--muted)"/></marker>
<marker id="d2c" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--copper)"/></marker>
</defs>
<rect x="40" y="16" width="150" height="56" rx="12" fill="color-mix(in srgb, var(--copper) 12%, var(--surface))" stroke="var(--copper)"/>
<text x="115" y="40" text-anchor="middle" font-weight="700" font-size="13" fill="var(--ink)">Budget</text>
<text x="115" y="58" text-anchor="middle" font-size="11" fill="var(--ink-2)">store × category × month</text>
<rect x="300" y="16" width="150" height="56" rx="12" fill="var(--surface)" stroke="var(--line-2)"/>
<text x="375" y="40" text-anchor="middle" font-weight="700" font-size="13" fill="var(--ink)">Date</text>
<text x="375" y="58" text-anchor="middle" font-size="11" fill="var(--ink-2)">one row per day</text>
<rect x="560" y="16" width="150" height="56" rx="12" fill="color-mix(in srgb, var(--copper) 12%, var(--surface))" stroke="var(--copper)"/>
<text x="635" y="40" text-anchor="middle" font-weight="700" font-size="13" fill="var(--ink)">Weather</text>
<text x="635" y="58" text-anchor="middle" font-size="11" fill="var(--ink-2)">city × day</text>
<rect x="40" y="150" width="150" height="56" rx="12" fill="var(--surface)" stroke="var(--line-2)"/>
<text x="115" y="174" text-anchor="middle" font-weight="700" font-size="13" fill="var(--ink)">Products</text>
<text x="115" y="192" text-anchor="middle" font-size="11" fill="var(--ink-2)">{{ans:d1_products}} menu items</text>
<rect x="290" y="140" width="170" height="76" rx="14" fill="color-mix(in srgb, var(--copper) 18%, var(--surface))" stroke="var(--copper)" stroke-width="2"/>
<text x="375" y="172" text-anchor="middle" font-weight="700" font-size="15" fill="var(--ink)">Sales</text>
<text x="375" y="192" text-anchor="middle" font-size="11" fill="var(--ink-2)">one order line</text>
<rect x="560" y="150" width="150" height="56" rx="12" fill="var(--surface)" stroke="var(--line-2)"/>
<text x="635" y="174" text-anchor="middle" font-weight="700" font-size="13" fill="var(--ink)">Stores</text>
<text x="635" y="192" text-anchor="middle" font-size="11" fill="var(--ink-2)">14 cafés + online</text>
<rect x="300" y="286" width="150" height="56" rx="12" fill="var(--surface)" stroke="var(--line-2)"/>
<text x="375" y="310" text-anchor="middle" font-weight="700" font-size="13" fill="var(--ink)">Members</text>
<text x="375" y="328" text-anchor="middle" font-size="11" fill="var(--ink-2)">loyalty + GUEST</text>
<rect x="560" y="286" width="150" height="56" rx="12" fill="var(--surface-2)" stroke="var(--line-2)" stroke-dasharray="5 4"/>
<text x="635" y="310" text-anchor="middle" font-weight="700" font-size="13" fill="var(--muted)">RegionManagers</text>
<text x="635" y="328" text-anchor="middle" font-size="11" fill="var(--muted)">related on Day 5</text>
<path d="M190 178H286" stroke="var(--muted)" stroke-width="2" marker-end="url(#d2a)"/>
<path d="M560 178H464" stroke="var(--muted)" stroke-width="2" marker-end="url(#d2a)"/>
<path d="M375 286V220" stroke="var(--muted)" stroke-width="2" marker-end="url(#d2a)"/>
<path d="M362 72V136" stroke="var(--muted)" stroke-width="2" marker-end="url(#d2a)"/>
<path d="M392 72V136" stroke="var(--muted)" stroke-width="1.5" stroke-dasharray="4 4" marker-end="url(#d2a)"/>
<text x="400" y="104" font-size="10" fill="var(--muted)">ShipDate (inactive)</text>
<text x="300" y="104" font-size="10" fill="var(--muted)" text-anchor="end">OrderDate</text>
<path d="M450 44H556" stroke="var(--muted)" stroke-width="2" marker-end="url(#d2a)"/>
<path d="M300 44H194" stroke="var(--muted)" stroke-width="2" marker-end="url(#d2a)"/>
<path d="M115 150V76" stroke="var(--copper)" stroke-width="2" marker-end="url(#d2c)"/>
<text x="124" y="118" font-size="10" fill="var(--copper)">Category · many-to-many</text>
<path d="M600 150V118H160V76" stroke="var(--muted)" stroke-width="1.5" fill="none" marker-end="url(#d2a)"/>
<text x="560" y="112" font-size="10" fill="var(--muted)" text-anchor="end">StoreID</text>
<path d="M670 76V146" stroke="var(--berry)" stroke-width="1.5" stroke-dasharray="2 4"/>
<text x="680" y="108" font-size="10" fill="var(--berry)">✕ not related</text>
<text x="680" y="122" font-size="10" fill="var(--berry)">(TREATAS, Day 3)</text>
<path d="M635 286V210" stroke="var(--line-2)" stroke-width="1.5" stroke-dasharray="5 4" marker-end="url(#d2a)"/>
</svg>
<figcaption>The model you'll finish today. Arrows point the way filters flow: from the "one" side to the "many" side. Copper boxes are facts.</figcaption>
</figure>

!!! why "Why a star and not a snowflake?"
    A **snowflake** splits dimensions further: Category in its own table, City in its own table, chained together. It saves a little space but adds relationships for every filter to travel, and makes the Data pane harder for report authors. Power BI's engine is optimised for stars. Snowflake only when a level genuinely has its own attributes and its own facts, like the City bridge you'll meet as a stretch goal in Lab 2.2.

## Relationships and filter flow

A relationship says: *"this column in one table matches that column in another."* Filters then **flow** along it. Pick `Seattle` in a Stores slicer and the filter travels to `Sales` along `StoreID`, so every sales visual shows Seattle only.

### The four properties of every relationship

*Cardinality* says how many rows can match on each side. *Cross-filter direction* says which way filters travel.

| Property | Options | Bean Counter default |
|---|---|---|
| **Cardinality** | Many-to-one (\*:1), one-to-one (1:1), many-to-many (\*:\*) | Many-to-one: dimension key is unique, fact key repeats |
| **Cross-filter direction** | Single, Both | **Single**: dimension filters fact, never the reverse |
| **Active** | Active (solid line) or inactive (dashed) | One active path between any two tables |
| **Columns** | Must have compatible data types | Text keys to text keys, dates to dates |

### Direction: filters flow downhill

Filters flow from the **one** side to the **many** side: Products filters Sales, never Sales filters Products. That's what you want almost every time. "Which products sold in Ballard?" is answered by *filtering Sales* and looking at the products that remain, which every visual does automatically.

**Both** (bidirectional) lets filters flow back uphill. It sounds generous, and it causes three kinds of trouble:

1. **Surprise numbers.** A card counting members starts changing when someone picks a store, because the store now filters members through Sales. Sometimes that's wanted. Usually it's a bug nobody notices.
2. **Ambiguity.** When there are two routes from one table to another, the engine can't know which to use. Desktop won't allow a second active route: a new relationship that would create one arrives inactive, and a switch to *Both* that would create one is refused.
3. **Slower queries.** Every bidirectional relationship gives the engine more filter paths to resolve.

!!! tip "Rule of thumb"
    Start every relationship as single-direction. Switch one to Both only when you can name the business question that needs it. Even then, prefer `CROSSFILTER` inside one measure (Day 3), so the rest of the model stays predictable.

### Active and inactive

`Sales` has two dates: `OrderDate` and `ShipDate`. Both could relate to `Date`, but only one relationship can be **active**, because two active routes from Date to Sales would be ambiguous. The active one (`OrderDate`) is used by every visual. The inactive one (dashed in Model view) sleeps until a measure wakes it with `USERELATIONSHIP` (Day 3, *Shipped Sales*).

### The blank row and referential integrity

What happens when a sales line has a `ProductID` that isn't in `Products`? Power BI doesn't drop the row. It adds a hidden **blank row** to `Products`, and every unmatched sales line attaches to it. In visuals, that row shows as **(Blank)**.

A (Blank) in a slicer or on an axis is the model telling you something: *some facts point at keys that don't exist*. That's why Day 1 gave walk-in customers a real `GUEST` member instead of a blank key. Every `ProductID`, `StoreID` and `MemberID` in Sales now has a partner. In Lab 2.4 you'll break this on purpose and watch the (Blank) row appear.

## Date tables

Almost every report slices by time, and time is where DIY models go wrong most often.

### Turn off auto date/time

By default, Power BI Desktop creates a **hidden date table for every date column** that isn't on the many side of a relationship. That's what gives you the automatic Year › Quarter › Month › Day hierarchy when you drag in a date.

Your Day 1 file, before any relationships existed, had {{ans:d2_autodate_tables}} date columns (`OrderDate`, `ShipDate`, `LaunchDate`, `OpenDate`, `CloseDate`, `JoinDate`, `MonthStart` and Weather's `Date`). Each hidden table spans full calendar years, so together they hold **{{ans:d2_autodate_rows}} rows** you never asked for. They can't be shared between tables, can't hold a fiscal year, and can't be referenced in DAX. Turn the feature off and build one proper `Date` table instead.

### What a good Date table needs

- **One row per day**, with no gaps, from the first date you care about to the last.
- **A unique `Date` column** of type Date. That's what relationships attach to.
- **The attributes people slice by**: year, quarter, month name *with a sort column*, weekday, and your **fiscal** calendar. Bean Counter's fiscal year starts on 1 July, so July 2025 is fiscal month 1 of **FY2026**.
- **Marked as a date table** (*Table tools → Mark as date table*). That tells Power BI which column is the calendar, checks it's unique and gap-free, and switches off the hidden hierarchy for that table.

### Where to build it

| Option | Pros | Cons |
|---|---|---|
| A table in the **warehouse** | One calendar for every model in the organisation; holidays and fiscal rules maintained once | Needs someone upstream to own it |
| **Power Query** (M) | Lives with your other queries, refreshes with them, can fold or come from a file | More typing for each column |
| **DAX** calculated table | Fast to write, easy to read, easy to tweak live | Model-only; recalculated on refresh |

Roche's Maxim from Day 1 (shape data as far upstream as possible) applies: warehouse first if you have one. In this course you'll write it in DAX, because it's quick to read and change, and the lab includes the Power Query version too.

!!! pitfall "Why not `CALENDARAUTO()`?"
    `CALENDARAUTO()` scans *every* date column in the model and builds a calendar wide enough for all of them. In this model the earliest date is a store opening on {{ans:d2_earliest_date}}, so it would start on {{ans:d2_calendarauto_first}} and produce {{ans:d2_calendarauto_rows}} rows, mostly years with no sales. State the range explicitly with `CALENDAR`.

!!! tip "Run the calendar past your last order"
    Sales stop on 30 June 2026, but {{ans:d2_ship_after_june}} online orders ship in early July, up to {{ans:d2_max_ship}}. A calendar that stops on 30 June sends those lines to (Blank) the moment someone analyses ship dates. Bean Counter's calendar runs to **31 December 2026**: full calendar years, and room for whatever comes next.

!!! note "Calendar-based time intelligence (preview)"
    Power BI is previewing *calendars* defined on the date table, which let time-intelligence functions understand fiscal and retail (4-4-5) calendars directly. It's promising but still in preview in late 2026. This course uses the classic, generally available approach: fiscal columns in the Date table, plus a year-end argument in functions like `TOTALYTD` (Day 3).

## Several facts, different grains

Real models have more than one fact table. Bean Counter has three, each at its own grain, and they meet through **shared (conformed) dimensions**: `Date`, `Stores` and `Products` filter all the facts that carry their key.

| Fact | Grain | Connects to |
|---|---|---|
| `Sales` | order line | Products (ProductID), Stores (StoreID), Members (MemberID), Date (OrderDate; ShipDate inactive) |
| `Budget` | store × category × month | Stores (StoreID), Date (MonthStart), Products **on Category** |
| `Weather` | city × day | Date (Date). *Not* Stores. |

Two complications are worth understanding before the lab:

**Budget meets Products on Category, not ProductID.** Category repeats in `Products` ({{ans:d2_espresso_products}} espresso-bar items share "Espresso Bar") and in `Budget` (every store, every month). Neither side is unique, so the relationship is **many-to-many**. It works, as long as the filter flows one way (Products → Budget) and nobody asks Budget a product-level question.

**Weather has a city, but cities aren't stores.** Seattle has {{ans:d2_seattle_stores}} Bean Counter stores, including the online store's registered address. Relating `Stores[City]` to `Weather[City]` would be another many-to-many, and a fragile one. Day 3 connects them inside one measure with `TREATAS`, where the logic is visible.

!!! warning "The repeating number"
    If every row of a visual shows **the same value**, equal to the grand total, the field on the rows can't filter the value. Usually there's no relationship between the two tables, or the filter is flowing the wrong way. It's the most common modeling symptom in Power BI. Learn to recognise it on sight.

## VertiPaq in ten minutes

Import models live in **VertiPaq**, Power BI's in-memory columnar engine. It's fast for analytics because it stores data **by column, not by row**, and compresses each column separately.

<figure class="diagram">
<svg viewBox="0 0 760 210" role="img" aria-label="Dictionary encoding: a column of repeated store names is stored as a small dictionary of distinct names plus a column of small integers. A column where almost every value is unique gets no benefit, because the dictionary is as long as the column.">
<text x="20" y="24" font-weight="700" font-size="13" fill="var(--ink)">What you load</text>
<rect x="20" y="34" width="150" height="160" rx="10" fill="var(--surface)" stroke="var(--line-2)"/>
<text x="34" y="58" font-family="var(--font-mono)" font-size="11" fill="var(--ink-2)">Capitol Hill</text>
<text x="34" y="80" font-family="var(--font-mono)" font-size="11" fill="var(--ink-2)">Ballard</text>
<text x="34" y="102" font-family="var(--font-mono)" font-size="11" fill="var(--ink-2)">Capitol Hill</text>
<text x="34" y="124" font-family="var(--font-mono)" font-size="11" fill="var(--ink-2)">LoDo</text>
<text x="34" y="146" font-family="var(--font-mono)" font-size="11" fill="var(--ink-2)">Capitol Hill</text>
<text x="34" y="168" font-family="var(--font-mono)" font-size="11" fill="var(--ink-2)">Ballard …</text>
<path d="M176 114H226" stroke="var(--muted)" stroke-width="2" marker-end="url(#ar2)"/>
<defs><marker id="ar2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--muted)"/></marker></defs>
<text x="236" y="24" font-weight="700" font-size="13" fill="var(--ink)">Dictionary</text>
<rect x="236" y="34" width="150" height="84" rx="10" fill="var(--surface-2)" stroke="var(--line-2)"/>
<text x="250" y="58" font-family="var(--font-mono)" font-size="11" fill="var(--ink)">1 → Capitol Hill</text>
<text x="250" y="80" font-family="var(--font-mono)" font-size="11" fill="var(--ink)">2 → Ballard</text>
<text x="250" y="102" font-family="var(--font-mono)" font-size="11" fill="var(--ink)">3 → LoDo</text>
<text x="404" y="24" font-weight="700" font-size="13" fill="var(--ink)">Stored column</text>
<rect x="404" y="34" width="90" height="160" rx="10" fill="var(--surface-2)" stroke="var(--line-2)"/>
<text x="449" y="58" text-anchor="middle" font-family="var(--font-mono)" font-size="11" fill="var(--ink)">1</text>
<text x="449" y="80" text-anchor="middle" font-family="var(--font-mono)" font-size="11" fill="var(--ink)">2</text>
<text x="449" y="102" text-anchor="middle" font-family="var(--font-mono)" font-size="11" fill="var(--ink)">1</text>
<text x="449" y="124" text-anchor="middle" font-family="var(--font-mono)" font-size="11" fill="var(--ink)">3</text>
<text x="449" y="146" text-anchor="middle" font-family="var(--font-mono)" font-size="11" fill="var(--ink)">1</text>
<text x="449" y="168" text-anchor="middle" font-family="var(--font-mono)" font-size="11" fill="var(--ink)">2 …</text>
<text x="520" y="62" font-size="12" fill="var(--sage)" font-weight="700">✔ 14 store names</text>
<text x="520" y="80" font-size="11" fill="var(--ink-2)">tiny dictionary, tiny integers:</text>
<text x="520" y="96" font-size="11" fill="var(--ink-2)">compresses beautifully</text>
<text x="520" y="136" font-size="12" fill="var(--berry)" font-weight="700">✘ {{ans:d1_distinct_datetimes}} datetimes</text>
<text x="520" y="154" font-size="11" fill="var(--ink-2)">dictionary almost as long as</text>
<text x="520" y="170" font-size="11" fill="var(--ink-2)">the column: nothing saved</text>
</svg>
<figcaption>Dictionary encoding. The cost of a column depends far more on how many <em>distinct</em> values it has than on how many rows.</figcaption>
</figure>

Three ideas explain almost every size question:

1. **Dictionary (hash) encoding.** Text and many other columns store each distinct value once, plus a small integer per row pointing at it.
2. **Value encoding.** Whole numbers within a narrow range can be stored as arithmetic offsets with no dictionary at all.
3. **Run-length encoding.** Long runs of the same value ("Capitol Hill, Capitol Hill, Capitol Hill…") collapse to "Capitol Hill × 3".

The consequence: **cardinality is the bill**. That's why Day 1 split `OrderDateTime` ({{ans:d1_distinct_datetimes}} distinct values) into `OrderDate` ({{ans:d1_distinct_dates}}) and `OrderTime` ({{ans:d1_distinct_times}}). Same information, a fraction of the dictionary.

## Model hygiene

A model is a product. Its users are report authors, analysts using *Analyze in Excel*, and Copilot. Hygiene is what makes it easy to use correctly and hard to use wrongly:

- **Hide keys and plumbing.** Foreign keys in facts (`Sales[StoreID]`), sort helpers (`Month Number`) and fact date columns (`Sales[OrderDate]`) are for the model, not for report authors.
- **Sort text by a number.** `Month` sorted by `Month Number`; otherwise April comes first.
- **Set default summarization.** `Year`, `BirthYear` and `Order Hour` are numbers, but summing them is nonsense. Set them to *Don't summarize*. Temperatures should average, not sum.
- **Format at the source.** Currency, percentages, thousands separators and date formats set once on the column or measure, not per visual.
- **One home for measures.** A `_Measures` table at the top of the Data pane, with display folders once there are more than a dozen.
- **Describe things.** A description on a measure shows as a tooltip in the Data pane and helps Copilot answer questions correctly.
- **Names for humans.** `Net Sales`, not `SumNetAmt_v2`. Spaces are fine.

## Knowledge check

??? question "1. A colleague says: “Our Sales table has {{ans:d1_rows_clean}} rows, so that's its grain.” What's the grain, really?"
    Grain isn't a row count. It's **what one row represents**: one line of one order. Stating the grain tells you which questions the table can answer and how it can be compared with other facts. Budget's grain (store × category × month) is coarser, so the two meet only at store, category and month.

??? question "2. Every row of a table visual shows {{ans:d1_budget_total}} next to each member tier. What's wrong, and is the number itself wrong?"
    The **repeating number**: `Members` has no relationship to `Budget`, so the tier can't filter the budget and every row shows the grand total. The number is correct, but useless. The fix isn't a relationship, because budget isn't set per tier. Keep those two fields out of the same visual, or use a measure that returns BLANK when the tier is filtered.

??? question "3. Why does Sales → Date use OrderDate as the active relationship and ShipDate as inactive, rather than both active?"
    Two active relationships between the same pair of tables would be **ambiguous**: a filter on `Date` could reach `Sales` two ways. The business mostly reports by order date, so that one is active. Measures that need ship date activate the other with `USERELATIONSHIP` for that calculation only.

??? question "4. A Category slicer suddenly has a (Blank) item. Name two possible causes."
    1. **Sales holds a ProductID that isn't in Products**, so the unmatched lines attach to the blank row. Typically a product was removed or renamed upstream, or reached the tills before the product file. That's a referential-integrity problem: reconcile the keys.
    2. **A product row has an empty Category** in the source. Fix it at the source, or in Power Query.

??? question "5. Which costs more memory: the {{ans:d1_rows_clean}}-row Quantity column with {{ans:d2_distinct_quantity}} distinct values, or the {{ans:d2_members_rows}}-row Email column with {{ans:d1_members_final}} distinct values?"
    Almost certainly the **Email column**, despite having far fewer rows. Quantity's dictionary has {{ans:d2_distinct_quantity}} entries and compresses to almost nothing. Every email is a unique string that must be stored in full in the dictionary. Cardinality, and the length of the values, are the bill, not row count.

## Wrap and catch-up

**Done today:** a star schema with {{ans:d2_tables}} tables, {{ans:d2_rel_total}} relationships ({{ans:d2_rel_active}} active, {{ans:d2_rel_inactive}} inactive), a marked fiscal Date table, two extra fact tables and a tidier, leaner model. Save it as `BeanCounter_Day2.pbix`.

**Behind?** Day 3 is all DAX, and it needs a working model, not a perfect one. The minimum:

- [Lab 2.1](lab-2-1.html): the `Date` table, the five `Sales` relationships and `Line Count`.
- [Lab 2.2](lab-2-2.html): Part B (the three `Budget` relationships) and the first step of Part D (`Weather[Date]` → `Date[Date]`).
- [Lab 2.3, Part C](lab-2-3.html#part-c-add-order-hour-10-min): the `Order Hour` column. Day 4's tooltips need it.

Skip the traps, the diet experiments and the sabotage if you must, and read them tonight.
