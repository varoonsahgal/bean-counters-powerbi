---
title: "Lab 3.2 · Dialing in"
nav: Dialing in
tag: "3.2"
kicker: "Day 3 · Lab 2 of 4"
subtitle: "A barista dials in the grinder one notch at a time. CALCULATE is your grinder: build the mix, share-of-total and like-for-like measures leadership keeps asking for."
duration: 75 min (split across lunch)
level: Core
tools: Power BI Desktop · DAX query view
mac: Windows VM, or web modeling in the service
lab: true
---

!!! story "The ticket"
    *"Three questions for Monday's leadership meeting. How much of our drink business is iced, and does it really follow the weather? What share of sales does each store bring in, compared with the whole company and with its own region? And how much of this year's growth is real, as opposed to just opening new cafés?"*
    — VP of Retail Operations

!!! before "Before you start"
    - **Open** `BeanCounter_Day3.pbix`, saved at the end of Lab 3.1.
    - **You need** Net Sales and the other Lab 3.1 measures in `_Measures`.
    - **Behind?** In DAX query view, run the queries from [Lab 3.1, Part C](lab-3-1.html#part-c-the-nine-core-measures-20-min) and [Part D](lab-3-1.html#part-d-members-and-baskets-10-min), clicking **Update model with changes** after each. It takes five minutes. Formats can wait.

## What you'll build

Ten measures, all built on `[Net Sales]` with `CALCULATE` (one of them a rewrite):

| Folder | Measures |
|---|---|
| `3 · Customers` | Member Sales (rewritten) |
| `4 · Mix` | Iced Sales, Hot Sales, Iced Share, Mobile Share, Online Sales |
| `5 · Share of total` | % of All Stores, % of Category, % of Selected, LFL Net Sales |

**Skills:** context transition · `CALCULATE` with boolean filters · `KEEPFILTERS` · `REMOVEFILTERS` · `ALLSELECTED` · `VALUES` · `FILTER` over a dimension · variables

## Part A · The column that lied (10 min)

Before writing measures, watch the most important idea of the day happen in front of you.

- [ ] In **Table view**, select `Stores` and add two calculated columns (**Table tools → New column**, once for each):

```dax
Lifetime Net Naive = SUMX ( Sales, Sales[Quantity] * Sales[UnitPrice] - Sales[DiscountAmount] )
```

```dax
Lifetime Net = [Net Sales]
```

- [ ] Look at both columns, row by row.

!!! check "Checkpoint A · two columns, same arithmetic"
    | Store | Lifetime Net Naive | Lifetime Net |
    |---|---|---|
    | Capitol Hill | {{ans:core_net}} | {{ans:d3_capitol_lifetime}} |
    | North Loop | {{ans:core_net}} | {{ans:d3_northloop_lifetime}} |
    | *every other store* | {{ans:core_net}} | *its own total* |

??? answer "Why does the naive column show the company total on every row?"
    A calculated column has a **row context**: it knows which store row it's on. But a row context doesn't filter anything. `SUMX ( Sales, … )` iterates every visible row of `Sales`. Nothing is filtering `Sales`, so every store gets the grand total.

    `[Net Sales]` is a **measure reference**, and every measure reference is wrapped in an invisible `CALCULATE`. `CALCULATE` performs **context transition**: it turns the current row (this store) into a filter on `Stores`, which flows along the relationship to `Sales`. Now the sum sees only this store's sales.

    You could also write `CALCULATE ( SUMX ( Sales, … ) )` explicitly and get the same result as `Lifetime Net`.

- [ ] Delete both columns. They were a demonstration. Store totals belong in a measure, sliced by `Stores[StoreName]`.

## Part B · Iced vs hot (20 min)

- [ ] In DAX query view, define the first version of Iced Sales and look at it **by temperature**:

```dax
DEFINE
    MEASURE '_Measures'[Iced Sales] = CALCULATE ( [Net Sales], Products[Temperature] = "Iced" )
EVALUATE
SUMMARIZECOLUMNS (
    Products[Temperature],
    "Net Sales", [Net Sales],
    "Iced Sales", [Iced Sales]
)
```

- [ ] Run it. Look at the Iced Sales column.

!!! check "Checkpoint B1 · something's off"
    | Temperature | Net Sales | Iced Sales |
    |---|---|---|
    | Hot | {{ans:d3_hot_sales}} | {{ans:d3_iced_sales}} |
    | Iced | {{ans:d3_iced_sales}} | {{ans:d3_iced_sales}} |
    | N/A | {{ans:d3_food_bean_sales}} | {{ans:d3_iced_sales}} |

    The *Hot* row claims iced drinks sold {{ans:d3_iced_sales}}. Technically true, and useless on a row labelled Hot.

The boolean filter `Products[Temperature] = "Iced"` **replaces** whatever filter was on `Temperature`, including the one from the current row. So every row computes "all iced sales". When a measure means *the iced part of whatever I'm looking at*, you want the filter to **intersect** instead.

- [ ] Rewrite it with `KEEPFILTERS`, add Hot Sales and Iced Share, and run again:

```dax
DEFINE
    MEASURE '_Measures'[Iced Sales] = CALCULATE ( [Net Sales], KEEPFILTERS ( Products[Temperature] = "Iced" ) )
    MEASURE '_Measures'[Hot Sales] = CALCULATE ( [Net Sales], KEEPFILTERS ( Products[Temperature] = "Hot" ) )
    MEASURE '_Measures'[Iced Share] = DIVIDE ( [Iced Sales], [Iced Sales] + [Hot Sales] )
EVALUATE
SUMMARIZECOLUMNS (
    Products[Temperature],
    "Iced Sales", [Iced Sales],
    "Hot Sales", [Hot Sales],
    "Iced Share", [Iced Share]
)
```

Read the new Iced Sales aloud: *Net Sales for the iced part of whatever this cell already shows.* Now the Hot row shows no iced sales, the Iced row shows only iced sales, and N/A (food, beans and merch) is blank for both. The total doesn't change.

- [ ] Click **Update model with changes**.
- [ ] Put the three measures in display folder `4 · Mix`, and format Iced Share as a percentage with 1 decimal.

!!! why "Iced Share is iced ÷ (iced + hot), not iced ÷ net sales"
    Croissants and bags of beans aren't drinks. Dividing by Net Sales would make iced share fall whenever the bakery has a good week. The denominator is *drinks that have a temperature*. Decide what a ratio's denominator means before you write it, then put that in the measure's description.

- [ ] On a report page, build a quick matrix: `Date[Year Month]` on rows, `Iced Share` in values. Then swap the rows for `Stores[Region]`.

!!! check "Checkpoint B2 · does it follow the weather?"
    | Slice | Iced Share |
    |---|---|
    | All time | {{ans:d3_iced_share}} |
    | FY2024 / FY2025 / FY2026 | {{ans:d3_iced_share_fy24}} / {{ans:d3_iced_share_fy25}} / {{ans:d3_iced_share_fy26}} |
    | July 2025 | {{ans:d3_iced_share_jul25}} |
    | January 2026 | {{ans:d3_iced_share_jan26}} |
    | South region | {{ans:d3_iced_share_south}} |
    | Northwest region | {{ans:d3_iced_share_northwest}} |
    | Online region | {{ans:d3_iced_share_online}} |

    Strongly seasonal, and much higher in Texas than in Seattle. The Online row is blank because the web shop sells only beans and merch. Iced + hot = 0 there, and `DIVIDE` returns BLANK instead of an error. In Lab 3.3 you'll bring in the actual temperature.

## Part C · Channels and members (10 min)

- [ ] Define the channel measures and rewrite Member Sales with `CALCULATE`:

```dax
DEFINE
    MEASURE '_Measures'[Mobile Share] =
        DIVIDE ( CALCULATE ( [Net Sales], KEEPFILTERS ( Sales[Channel] = "Mobile Order" ) ), [Net Sales] )
    MEASURE '_Measures'[Online Sales] = CALCULATE ( [Net Sales], KEEPFILTERS ( Sales[Channel] = "Online" ) )
    MEASURE '_Measures'[Member Sales] = CALCULATE ( [Net Sales], KEEPFILTERS ( Sales[MemberID] <> "GUEST" ) )
EVALUATE
SUMMARIZECOLUMNS (
    'Date'[Year],
    "Mobile Share", [Mobile Share],
    "Online Sales", [Online Sales],
    "Member Sales", [Member Sales]
)
ORDER BY 'Date'[Year]
```

- [ ] Run it. Above Member Sales, CodeLens offers **Update model: Overwrite measure**, because the measure already exists. Check that Member Sales still matches Lab 3.1.
- [ ] Click **Update model with changes**. Put Mobile Share and Online Sales in folder `4 · Mix`.

!!! check "Checkpoint C · the app is eating the counter"
    | Year | Mobile Share |
    |---|---|
    | 2024 | {{ans:d3_mobile_share_2024}} |
    | 2025 | {{ans:d3_mobile_share_2025}} |
    | 2026 (Jan–Jun) | {{ans:d3_mobile_share_2026}} |

    | Check | You should see |
    |---|---|
    | Online Sales, all time | {{ans:d3_online_sales}} |
    | Member Sales, all time (unchanged from Lab 3.1) | {{ans:d3_member_sales}} |

!!! why "Why KEEPFILTERS on these too?"
    Put `Sales[Channel]` on the rows of a matrix with the plain version of Mobile Share. The *Online* row would divide all mobile sales by online sales, which is more than 100%. With `KEEPFILTERS`, the Online row shows 0% and the Mobile Order row shows 100%, which is what someone reading the matrix expects. Use `KEEPFILTERS` when the filter picks out **a part of whatever is on screen**. Leave it off when you mean "regardless of what's on screen", as you will for the denominators in Part D.

**Lunch.** Six measures done, counting the Member Sales rewrite. After lunch: shares of a total, and the growth question.

## Part D · Shares of a total (20 min)

A "% of total" is a ratio whose **denominator removes some filters**. Which filters you remove decides which question it answers:

| Measure | Denominator | The question it answers |
|---|---|---|
| % of All Stores | `REMOVEFILTERS ( Stores )` | What share of the whole company is this? |
| % of Selected | `ALLSELECTED ( Stores )` | What share of the stores I picked is this? |
| % of Category | `REMOVEFILTERS ( Products )`, `VALUES ( Products[Category] )` | What share of its own category is this product? |

- [ ] Define all three and test them by store:

```dax
DEFINE
    MEASURE '_Measures'[% of All Stores] =
        DIVIDE ( [Net Sales], CALCULATE ( [Net Sales], REMOVEFILTERS ( Stores ) ) )
    MEASURE '_Measures'[% of Category] =
        DIVIDE ( [Net Sales], CALCULATE ( [Net Sales], REMOVEFILTERS ( Products ), VALUES ( Products[Category] ) ) )
    MEASURE '_Measures'[% of Selected] =
        DIVIDE ( [Net Sales], CALCULATE ( [Net Sales], ALLSELECTED ( Stores ) ) )
EVALUATE
SUMMARIZECOLUMNS (
    Stores[StoreName],
    "Net Sales", [Net Sales],
    "% of All Stores", [% of All Stores]
)
ORDER BY [Net Sales] DESC
```

- [ ] Click **Update model with changes**. Put all three in folder `5 · Share of total` and format them as percentages with 1 decimal.

### D1. % of All Stores

`REMOVEFILTERS ( Stores )` removes every filter on the `Stores` table (store, region, city…). So the denominator is the whole company *for the same dates and products*.

!!! check "Checkpoint D1 · who carries the company?"
    | Store | % of All Stores |
    |---|---|
    | Bean Club Online | {{ans:d3_pct_all_online}} |
    | Capitol Hill | {{ans:d3_pct_all_capitol}} |
    | LoDo | {{ans:d3_pct_all_lodo}} |

### D2. % of Selected

- [ ] On a report page, add a **slicer** on `Stores[Region]` and a **table** with `Stores[StoreName]`, `% of All Stores` and `% of Selected`. Select **Mountain** in the slicer.

!!! check "Checkpoint D2 · same store, two answers"
    | Store (Region = Mountain) | % of All Stores | % of Selected |
    |---|---|---|
    | LoDo | {{ans:d3_pct_all_lodo}} | {{ans:d3_pct_sel_lodo_mountain}} |

    The Mountain region's three stores add up to {{ans:d3_mountain_net}}. `ALLSELECTED` removes the table visual's own filter (the store on each row) but keeps the slicer's, so LoDo is compared with its region. `REMOVEFILTERS` ignores the slicer too.

### D3. % of Category

- [ ] Add a **matrix**: `Products[Category]` then `Products[ProductName]` on rows, and `Net Sales` and `% of Category` in values. Expand Espresso Bar.

!!! check "Checkpoint D3 · within the category"
    | Product | % of Category |
    |---|---|
    | Latte (within Espresso Bar) | {{ans:d3_pct_cat_latte}} |
    | Breakfast Sandwich (within Bakery) | {{ans:d3_pct_cat_sandwich}} |
    | Cold Brew (within Brewed & Tea) | {{ans:d3_pct_cat_coldbrew}} |
    | *each category row* | 100.0% |

??? why "Why REMOVEFILTERS ( Products ), VALUES ( Products[Category] ) and not just REMOVEFILTERS ( Products[ProductName] )?"
    `REMOVEFILTERS ( Products[ProductName] )` removes the filter on that one column only. Put `Products[ProductID]` or `Products[Subcategory]` on the rows instead and the "category total" is still filtered to the row, giving 100% everywhere. The robust pattern **removes every filter on Products, then puts back only the category**. `VALUES ( Products[Category] )` is evaluated *before* the filters are removed, so it captures the categories visible in the current cell. Whatever product attribute is on the rows, the denominator is that row's whole category.

## Part E · Like-for-like (15 min)

FY2026 grew {{ans:core_yoy_fy26}}. But during the comparison window the company opened two cafés and closed a kiosk. Retailers answer "how much of that is real?" with **like-for-like** (LFL, also called *same-store*) sales: sales from stores that traded for the **whole** comparison period.

Our rule for the FY2025 vs FY2026 comparison: **a store is LFL if it opened on or before 1 Jul 2024 and didn't close before 30 Jun 2026.**

- [ ] Define the measure:

```dax
DEFINE
    MEASURE '_Measures'[LFL Net Sales] =
        VAR WindowStart = DATE ( 2024, 7, 1 )
        VAR WindowEnd = DATE ( 2026, 6, 30 )
        VAR LFLStores =
            FILTER (
                Stores,
                Stores[OpenDate] <= WindowStart
                    && ( ISBLANK ( Stores[CloseDate] ) || Stores[CloseDate] >= WindowEnd )
            )
        RETURN
            CALCULATE ( [Net Sales], LFLStores )
EVALUATE
SUMMARIZECOLUMNS (
    'Date'[Fiscal Year],
    "Net Sales", [Net Sales],
    "LFL Net Sales", [LFL Net Sales]
)
ORDER BY 'Date'[Fiscal Year]
```

Read it aloud: *Net Sales, counting only stores that were open for the whole window.*

- [ ] Run it and compare with Checkpoint E. Then **Update model with changes** (folder `5 · Share of total`, currency, 0 decimals).

!!! check "Checkpoint E · how much growth is real?"
    | Check | You should see |
    |---|---|
    | LFL stores | {{ans:d3_lfl_store_count}} of {{ans:d3_store_count}} |
    | Excluded | {{ans:d3_lfl_excluded}} |
    | LFL Net Sales FY2025 | {{ans:d3_lfl_fy25}} |
    | LFL Net Sales FY2026 | {{ans:d3_lfl_fy26}} |
    | **LFL growth** | **{{ans:d3_lfl_growth}}** |
    | Total growth, for comparison | {{ans:core_yoy_fy26}} |

    So {{ans:d3_growth_from_new}} of the year's growth came from store openings and closures, not from existing cafés selling more. Both numbers are true. The VP needs both, clearly labelled.

??? why "Why FILTER ( Stores, … ) here, when Part B used a simple boolean?"
    The condition involves **two columns** (`OpenDate` and `CloseDate`) and a variable. A boolean shorthand filters one column at a time, so this needs a table filter. `FILTER ( Stores, … )` iterates the visible store rows ({{ans:d3_store_count}} at most), keeps those that pass, and hands that table to `CALCULATE` as a filter. Iterating a tiny dimension like this is cheap. Iterating the fact table (`FILTER ( Sales, … )`) inside `CALCULATE` is the version to avoid.

??? solution "All Lab 3.2 measures, final versions"
    ```dax
    Member Sales = CALCULATE ( [Net Sales], KEEPFILTERS ( Sales[MemberID] <> "GUEST" ) )
    Iced Sales = CALCULATE ( [Net Sales], KEEPFILTERS ( Products[Temperature] = "Iced" ) )
    Hot Sales = CALCULATE ( [Net Sales], KEEPFILTERS ( Products[Temperature] = "Hot" ) )
    Iced Share = DIVIDE ( [Iced Sales], [Iced Sales] + [Hot Sales] )
    Mobile Share = DIVIDE ( CALCULATE ( [Net Sales], KEEPFILTERS ( Sales[Channel] = "Mobile Order" ) ), [Net Sales] )
    Online Sales = CALCULATE ( [Net Sales], KEEPFILTERS ( Sales[Channel] = "Online" ) )
    % of All Stores = DIVIDE ( [Net Sales], CALCULATE ( [Net Sales], REMOVEFILTERS ( Stores ) ) )
    % of Category = DIVIDE ( [Net Sales], CALCULATE ( [Net Sales], REMOVEFILTERS ( Products ), VALUES ( Products[Category] ) ) )
    % of Selected = DIVIDE ( [Net Sales], CALCULATE ( [Net Sales], ALLSELECTED ( Stores ) ) )
    LFL Net Sales =
    VAR WindowStart = DATE ( 2024, 7, 1 )
    VAR WindowEnd = DATE ( 2026, 6, 30 )
    VAR LFLStores =
        FILTER (
            Stores,
            Stores[OpenDate] <= WindowStart
                && ( ISBLANK ( Stores[CloseDate] ) || Stores[CloseDate] >= WindowEnd )
        )
    RETURN
        CALCULATE ( [Net Sales], LFLStores )
    ```

??? instructor "Teaching notes"
    - Part A lands best if you ask the room to *predict* the naive column before anyone creates it. Most people predict per-store totals.
    - The KEEPFILTERS discussion often leads to "so should I always use it?". A fair answer: use it for "the X part of what's on screen", leave it off for "X, regardless of what's on screen". Then show that the totals are identical either way. Only the rows of a visual that slices by the same column differ.
    - LFL rules vary by company (13 months open, exclude refits, exclude e-commerce…). The point is to **state the rule in the measure**, not to argue about the perfect one. Some people will want to exclude Bean Club Online. Let them try it as a stretch goal.

## Stretch goals

1. **LFL cafés only.** Add `&& Stores[StoreType] <> "Online"` to the LFL rule. How much does LFL growth change?
2. **ALL vs REMOVEFILTERS vs ALLSELECTED.** Add the Region slicer to the D1 table and write down which of the three measures changes when you change the slicer, and why.
3. **A slicer-proof subset.** With a slicer on `Products[Temperature]` set to *Hot*, what does `Iced Sales` show, and why? Would the plain (non-KEEPFILTERS) version show something different?

## What just happened

- **Context transition** turns a row into a filter. It happens every time you reference a measure from a row context. It explains both the lying column and why measures work inside iterators.
- **`CALCULATE` filter arguments replace by default; `KEEPFILTERS` intersects.** Choose deliberately, or a Hot row will report iced sales.
- **A % of total is defined by what its denominator removes**: everything (`REMOVEFILTERS`), only the visual's own filters (`ALLSELECTED`), or everything except one attribute (`REMOVEFILTERS` + `VALUES`).
- **LFL** splits growth between existing cafés and new ones. The rule is a business decision, written as code.

**Next:** [Lab 3.3 · The roast log](lab-3-3.html), where the filters you change are dates: last year, year to date, and the last 28 days.
