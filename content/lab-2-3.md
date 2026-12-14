---
title: "Lab 2.3 · The VertiPaq diet"
nav: The VertiPaq diet
tag: "2.3"
kicker: "Day 2 · Lab 3 of 4"
subtitle: "Someone wants to drop half the columns. Weigh the model first: find where the memory goes, add the one column Day 4 needs, and cut only with evidence."
duration: 45 min
level: Core
tools: Power BI Desktop · DAX query view · DAX Studio (optional)
mac: pbixray inspector on a saved .pbix; everything else in a Windows VM
lab: true
---

!!! story "The ticket"
    *"Someone said the model is 'too big' and suggested we drop half the columns. I'd rather not find out on Monday which half the store managers needed. Can you tell us where the weight actually is?"*
    — Head of Data, Bean Counter Coffee Co.

!!! before "Before you start"
    - **Open** `BeanCounter_Day2.pbix`, saved at the end of Lab 2.2.
    - **You need** a loaded model. The checkpoints compare *rankings*, so it needn't be perfect.
    - **Behind?** Any model with the seven tables will do, even one fresh from the *Catch-up* tab in [Lab 2.1, Part A](lab-2-1.html#part-a-pick-your-starting-point-10-min). Don't skip Part C here, though: Day 4 needs `Order Hour`.

## What you'll build

- A size report for your model, from DAX query view, DAX Studio or (on a Mac) the course's pbix inspector
- A cardinality census of `Sales`, so you can predict size instead of guessing
- A new `Sales[Order Hour]` column, which Day 4's tooltips use
- A short, evidence-based decision on what to keep, trim or drop, and a model-hygiene pass

**Skills:** `INFO` functions · VertiPaq Analyzer · `DISTINCTCOUNT` · Add Column from Time · default summarization · data categories · formats

## Part A · Weigh it first (10 min)

Pick whichever tab matches your setup. All three read the same numbers out of the VertiPaq engine.

=== "DAX query view"

    - [ ] Click the **DAX query view** icon (fourth down the left edge). Paste this query and click **Run**:

    ```dax
    // INFO.STORAGETABLECOLUMNS returns the engine's own column statistics. Columns used here:
    // "DIMENSION_NAME" (table), "ATTRIBUTE_NAME" (column), "COLUMN_TYPE", "ISROWNUMBER",
    // "DICTIONARY_SIZE" (bytes) and "COLUMN_ENCODING" (1 = hash, 2 = value)
    EVALUATE
    SELECTCOLUMNS (
        FILTER (
            INFO.STORAGETABLECOLUMNS (),
            [COLUMN_TYPE] = "BASIC_DATA" && NOT [ISROWNUMBER]
        ),
        "Table", [DIMENSION_NAME],
        "Column", [ATTRIBUTE_NAME],
        "Dictionary bytes", [DICTIONARY_SIZE],
        "Encoding", IF ( [COLUMN_ENCODING] = 1, "hash", "value" )
    )
    ORDER BY [Dictionary bytes] DESC
    ```

    - [ ] Read the top ten rows. Note which tables and columns they belong to.

    The dictionary is only part of a column's cost (the data itself and its segments are the rest), but for text and time columns it's the best single clue. The number is memory *allocated*, so it can read higher straight after a refresh.

=== "DAX Studio (Windows)"

    DAX Studio is a free, widely used community tool for Power BI developers.

    - [ ] Start it from Desktop's **External Tools** ribbon, or open DAX Studio and connect to your open `BeanCounter_Day2` model.
    - [ ] **Advanced → View Metrics.** This is *VertiPaq Analyzer*.
    - [ ] On the **Columns** tab, sort by **Total Size**. Note the cardinality, dictionary size and data size of the top ten.

    VertiPaq Analyzer shows the whole cost of each column and its share of the table. It's the tool most professionals reach for first.

=== "Mac: pbix inspector"

    Have a saved `.pbix` from a VM, a classmate or the instructor? The course's inspector (`extras/inspect_pbix.py` in the course zip) reads the VertiPaq statistics straight from the file. No Windows needed:

    ```bash
    ~/pbix-tools/bin/python inspect_pbix.py BeanCounter_Day2.pbix
    ```

    It lists every table's row count and every column's cardinality and size, plus relationships and measures. Add `--json` for machine-readable output. The one-time setup is on the [Mac test kitchen](mac.html) page, under *Self-check a .pbix on your Mac*.

!!! check "Checkpoint A · where's the weight?"
    Whichever tool you used, you should find:

    - `Sales` holds almost all of the model. The dimensions are crumbs.
    - The heaviest single column is **`Sales[OrderID]`**: {{ans:d2_distinct_orderid}} distinct text values, each stored in full in its dictionary.
    - High-cardinality columns, the ones with many distinct values (`OrderTime`, `Sales[MemberID]`, `Members[Email]`, `Members[FullName]`), rank well above columns with hundreds of thousands of *rows* but few *values*, like `Quantity`.

## Part B · A cardinality census (10 min)

*Cardinality* is the number of distinct values in a column. It predicts size, so measure it directly.

- [ ] In DAX query view, open a new query tab and run:

```dax
EVALUATE
ROW (
    "Lines", COUNTROWS ( Sales ),
    "OrderID", DISTINCTCOUNT ( Sales[OrderID] ),
    "OrderDate", DISTINCTCOUNT ( Sales[OrderDate] ),
    "OrderTime", DISTINCTCOUNT ( Sales[OrderTime] ),
    "ShipDate", DISTINCTCOUNT ( Sales[ShipDate] ),
    "MemberID", DISTINCTCOUNT ( Sales[MemberID] ),
    "UnitPrice", DISTINCTCOUNT ( Sales[UnitPrice] ),
    "DiscountAmount", DISTINCTCOUNT ( Sales[DiscountAmount] ),
    "Quantity", DISTINCTCOUNT ( Sales[Quantity] ),
    "OrderLine", DISTINCTCOUNT ( Sales[OrderLine] )
)
```

!!! check "Checkpoint B · the census"
    | Column | Distinct values |
    |---|---|
    | Lines *(rows)* | {{ans:d1_rows_clean}} |
    | OrderID | {{ans:d2_distinct_orderid}} |
    | OrderTime | {{ans:d2_distinct_ordertime}} |
    | MemberID | {{ans:d2_distinct_memberid}} |
    | OrderDate | {{ans:d2_distinct_orderdate}} |
    | ShipDate | {{ans:d2_distinct_shipdate_dax}} |
    | DiscountAmount | {{ans:d2_distinct_discount}} |
    | UnitPrice | {{ans:d2_distinct_unitprice}} |
    | OrderLine | {{ans:d2_distinct_orderline}} |
    | Quantity | {{ans:d2_distinct_quantity}} |

??? hint "Why does ShipDate say {{ans:d2_distinct_shipdate_dax}} when there are only {{ans:d2_distinct_shipdate}} ship dates?"
    `DISTINCTCOUNT` counts **blank as a value**. Every in-store and mobile line has no ship date, so blank is one of the values. `DISTINCTCOUNTNOBLANK` returns {{ans:d2_distinct_shipdate}}. Remember this tomorrow: a distinct count of members that includes "no member" is a classic off-by-one.

Read the census like a bill:

- **OrderID** is nearly unique: one distinct value per {{ans:d2_lines_per_order}} lines. It's the most expensive column in the model, and the only way to count orders.
- **OrderTime** has {{ans:d2_distinct_ordertime}} values because it keeps seconds. Who analyses coffee sales to the second?
- **Quantity**, **OrderLine** and **UnitPrice** have a handful of values across {{ans:d1_rows_clean}} rows. They cost almost nothing.

## Part C · Add Order Hour (10 min)

Day 4 needs sales by hour of day for a tooltip. That's a {{ans:d2_distinct_orderhour}}-value column, far cheaper to slice by than a time with seconds.

- [ ] **Home → Transform data**. Select the `Sales` query and click the **OrderTime** column.
- [ ] **Add Column → Time → Hour → Hour.** Rename the new column `Order Hour` (with a space) and check its type is **Whole number**.

```m
= Table.AddColumn(#"Replaced Value", "Order Hour", each Time.Hour([OrderTime]), Int64.Type)
```

(Your previous step name may differ. If Lab 1.1's stretch goal already gave you `OrderHour`, rename it to `Order Hour` instead.)

- [ ] **Close & Apply.** Then add `"Order Hour", DISTINCTCOUNT ( Sales[Order Hour] ),` to your census query and run it again.

!!! check "Checkpoint C · Order Hour"
    | Check | You should see |
    |---|---|
    | Distinct Order Hour | {{ans:d2_distinct_orderhour}} |
    | Columns in Sales | {{ans:d2_sales_cols_after}} (was {{ans:d2_sales_cols_before}}) |

    All {{ans:d2_distinct_orderhour}} hours appear: the cafés open early, and Bean Club Online takes orders around the clock.

## Part D · Diet experiments, on a copy (10 min)

You don't cut a production model on instinct. Try each option on a **copy**, measure it, and then decide.

- [ ] **File → Save as** `BeanCounter_DietTest.pbix`. Work in this copy until Part E.
- [ ] Try one or more of these in Power Query. After each one, **Close & Apply**, re-run your Part A size query and note the change.

| Experiment | How (in Power Query, on `Sales`) | Cardinality after |
|---|---|---|
| 1. Time to the minute | Replace `OrderTime` with a minute-precision time (formula below) | {{ans:d2_distinct_minutes}} |
| 2. Hour only | Remove `OrderTime` entirely, keep `Order Hour` | {{ans:d2_distinct_orderhour}} |
| 3. Numeric order ID | Turn `BC10000001` into the number `10000001` (formula below) | {{ans:d2_distinct_orderid}} (same count, cheaper encoding) |

```m
= Table.TransformColumns(#"Inserted Hour", {{"OrderTime", each #time(Time.Hour(_), Time.Minute(_), 0), type time}})
```

```m
= Table.TransformColumns(#"Rounded Time", {{"OrderID", each Number.From(Text.Middle(_, 2)), Int64.Type}})
```

(As always, the step names in these formulas are examples: use the name of the step above yours.)

!!! why "Why does experiment 3 help if the count doesn't change?"
    A text column always needs a dictionary: every one of the {{ans:d2_distinct_orderid}} receipt numbers stored as a string. A whole-number column in a tight range can use **value encoding**: no dictionary at all, just arithmetic. Same information, different storage. `DISTINCTCOUNT` works on either.

Now decide. Here's what this course's model keeps, and why. On a real project you might reasonably disagree:

| Column | Decision | Reason |
|---|---|---|
| `Sales[Order Hour]` | **Add** | Day 4 needs it; {{ans:d2_distinct_orderhour}} values cost almost nothing |
| `Sales[OrderTime]` | **Keep** (for now) | Ops wants rush-window analysis. At this volume it's affordable. At 50 million rows, round it to the minute or drop it. |
| `Sales[OrderID]` | **Keep as text** | It's the receipt number people search for, and it matches the source. A numeric copy would be a fine optimisation in a larger model. |
| `Members[Email]` | **Keep** | Marketing uses it. Who should *see* it is a security question, covered on Day 5. Don't load personal data nobody needs, though. |

- [ ] Close the test copy **without** applying anything to your real file, and reopen `BeanCounter_Day2.pbix`. (It already has `Order Hour` from Part C.)

## Part E · The hygiene pass (5 min)

Small settings, big difference to whoever builds the reports.

- [ ] **Don't summarize.** Set **Column tools → Summarization → Don't summarize** on: `Sales[Order Hour]`, `Date[Month Number]`, `Date[Weekday Number]`, `Date[Fiscal Month Number]`, `Members[BirthYear]`, `Stores[SquareFeet]`, `Stores[Latitude]`, `Stores[Longitude]`.
- [ ] **Data categories.** Set **Column tools → Data category**: `Stores[City]` → *City*, `Stores[State]` → *State or Province*, `Stores[Latitude]` → *Latitude*, `Stores[Longitude]` → *Longitude*. Do the same for `Members[City]` and `Members[State]`. Day 4's map depends on these.
- [ ] **Formats.** Set `Sales[UnitPrice]`, `Sales[DiscountAmount]`, `Products[UnitCost]`, `Products[ListPrice]` and `Budget[BudgetAmount]` to **Currency**.
- [ ] **Save.**

!!! check "Checkpoint E · hygiene ticket"
    - `Order Hour`, `Year`, `BirthYear` and the sort helpers don't sum when dragged into a visual
    - `HighTempF` and `LowTempF` average (Lab 2.2)
    - Store cities, states and coordinates have data categories (a globe icon in the Data pane)
    - Money columns show as currency
    - Keys, fact dates and sort helpers are hidden
    - `_Measures` sits at the top of the Data pane

!!! mac "On a Mac"
    No VM? You can still do the thinking. Fill in the decision table from the census in Checkpoint B and the inspector's output on the instructor's file. Then argue for one change you'd make that this course didn't.

??? instructor "Facilitation notes"
    - DAX Studio may not be installed on locked-down lab machines. DAX query view needs nothing extra and is enough for this lab.
    - Exact byte counts differ between Desktop versions and depend on when the model was last refreshed, so the checkpoints are about *ranking*, not bytes. Resist the urge to compare numbers across laptops.
    - Experiment 3 is a good place to discuss why `Value.NativeQuery` or a warehouse view would do this conversion upstream in a real project (Roche's Maxim again).

## Stretch goals

1. **Which tables are hidden weight?** Run `EVALUATE INFO.VIEW.TABLES ()` and `EVALUATE INFO.VIEW.COLUMNS ()`. Find every hidden column. Are any of them big? Hidden columns still use memory: hiding is for usability, removing is for size.
2. **Save the evidence.** In DAX Studio, **Advanced → Export Metrics** writes a `.vpax` file: a snapshot of the model's statistics without any data. Comparing two `.vpax` files is how teams prove a change made a model smaller.
3. **Scale it up.** Imagine Bean Counter opens 400 cafés and Sales reaches 50 million lines. Using the census, rank the columns you'd worry about first and say what you'd do with each.

## What just happened

- **Measure before you cut.** The weight sat where cardinality predicted: a near-unique text key and a time with seconds.
- **Cardinality, not row count, is the bill.** A column with a handful of values costs almost nothing, however many rows it has.
- **Diet decisions are trade-offs you can explain.** You added a cheap column (`Order Hour`) for a known need, and kept an expensive one (`OrderTime`) for a stated reason.
- **Hygiene makes a model hard to misuse.** That pays off every time someone builds a visual on it.

**Next:** [Lab 2.4 · Sabotage & swap](lab-2-4.html) breaks a copy of this model on purpose, so you learn to read the symptoms.
