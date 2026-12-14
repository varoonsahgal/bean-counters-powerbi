---
title: "Lab 2.2 · Budget meets the weather"
nav: Budget meets the weather
tag: "2.2"
kicker: "Day 2 · Lab 2 of 4"
subtitle: "Two more fact tables join the model, and neither matches Sales' grain. Connect them through the dimensions they share, then watch Power BI confidently answer questions the data can't."
duration: 50 min
level: Core
tools: Power BI Desktop · Model view
mac: Windows VM; web model editing for relationships (work account)
lab: true
---

!!! story "The ticket"
    *"I need budget vs actual by store and by month, same as the board pack. And Ops keeps telling me hot weather sells iced drinks. Can the model hold both without me getting two different answers to the same question?"*
    — Finance Business Partner

!!! before "Before you start"
    - **Open** `BeanCounter_Day2.pbix`, saved at the end of Lab 2.1.
    - **You need** the `Date` table, the five `Sales` relationships and the `Line Count` measure.
    - **Behind?** Work through [Lab 2.1](lab-2-1.html) Parts A, C, D and F first (tables, Date table, relationships, `Line Count`). Parts B and E can wait until tonight.

## What you'll build

- Three relationships that let `Stores`, `Date` and `Products` filter `Budget`, including a deliberate **many-to-many** on Category
- A relationship from `Date` to `Weather`, and a reasoned decision **not** to relate `Weather` to `Stores`
- A list of the traps this model sets for report authors, with the numbers that prove each one

**Skills:** reading grain · many-to-many relationships · cross-filter direction · conformed dimensions · the repeating-number symptom · default summarization

## Part A · Read the grain first (5 min)

Before touching Model view, answer three questions about each new table. *Grain* means what one row represents. Look at the rows in **Table view**.

| Question | Budget | Weather |
|---|---|---|
| What does one row represent? | one store × one category × one month | one city × one day |
| Which columns identify a row? | `StoreID`, `Category`, `MonthStart` | `Date`, `City` |
| Which dimensions share those columns? | `Stores` (StoreID), `Products` (Category, *not unique there*), `Date` (MonthStart is a date) | `Date` (Date). City is in `Stores`, *not unique there* |

- [ ] Prove it. Open **DAX query view** (the fourth icon down the left edge), paste this and click **Run**:

```dax
EVALUATE
ROW (
    "Budget rows", COUNTROWS ( Budget ),
    "Store × category × month", COUNTROWS ( SUMMARIZE ( Budget, Budget[StoreID], Budget[Category], Budget[MonthStart] ) ),
    "Weather rows", COUNTROWS ( Weather ),
    "Weather cities", DISTINCTCOUNT ( Weather[City] ),
    "Store cities", DISTINCTCOUNT ( Stores[City] )
)
```

!!! check "Checkpoint A · grain proven"
    | Check | You should see |
    |---|---|
    | Budget rows | {{ans:d1_budget_rows_long}} |
    | Distinct StoreID × Category × MonthStart combinations | {{ans:d2_budget_unique_grain}} |
    | Weather rows | {{ans:d1_weather_rows}} |
    | Cities in Weather / distinct cities in Stores | {{ans:d2_weather_cities}} / {{ans:d2_store_cities}} |

    The first two numbers match, so no two budget rows describe the same store, category and month. That's grain in practice.

## Part B · Connect the budget (15 min)

- [ ] In **Model view**, drag `Budget[StoreID]` onto `Stores[StoreID]`. Check it's **Many to one**, **Single**, active.
- [ ] Drag `Budget[MonthStart]` onto `Date[Date]`. Many to one, Single.

!!! why "A month-level fact on a daily calendar?"
    `MonthStart` is always the **1st** of the month, so each budget row attaches to one real day in `Date`. Filter `Date` to July 2025, or any period that contains 1 July, and the budget arrives. Pick 2–31 July and it vanishes. So budget works at month level and above, and goes wrong at anything finer. Part C shows how.

- [ ] Drag `Budget[Category]` onto `Products[Category]`. Desktop warns that **neither column has unique values** and proposes **Many to many**: each category matches many rows on both sides. That's correct here. Read the warning, then set:

    | Property | Value |
    |---|---|
    | Cardinality | Many to many (\*:\*) |
    | Cross-filter direction | **Single (Products filters Budget)** |
    | Active | ✅ |

!!! pitfall "Why not Both?"
    With *Both*, Budget could filter Products, and Products filters Sales. `Date` would then reach `Sales` by two routes: directly, and via Budget → Products. Same for `Stores`. Desktop won't allow a second active route, so it refuses the change. Even where it would let you, a budget table deciding which products count as sold is never what you want.

- [ ] Build a **matrix**: rows `Date[Fiscal Year]`, values `BudgetAmount` (Power BI sums it automatically) and your `Line Count` measure.
- [ ] Build a **table**: `Products[Category]`, `BudgetAmount`.

!!! check "Checkpoint B · budget by year and category"
    | Fiscal Year | Sum of BudgetAmount |
    |---|---|
    | FY2024 *(Jan–Jun 2024 only)* | {{ans:d2_budget_fy24}} |
    | FY2025 | {{ans:d2_budget_fy25}} |
    | FY2026 | {{ans:d2_budget_fy26}} |
    | Total | {{ans:d1_budget_total}} |

    | Category | Sum of BudgetAmount |
    |---|---|
    | Espresso Bar | {{ans:d2_budget_espresso}} |
    | Bakery | {{ans:d2_budget_bakery}} |
    | Whole Bean | {{ans:d2_budget_wholebean}} |
    | Brewed & Tea | {{ans:d2_budget_brewed}} |
    | Merch | {{ans:d2_budget_merch}} |

## Part C · Four traps (10 min)

The model is right. Now see how easily a report author can still get a wrong answer. Build each visual, look at it, then delete it.

### Trap 1 · Budget by product

- [ ] In the table visual from Part B, swap `Products[Category]` for `Products[ProductName]`.

!!! check "Checkpoint C1 · the confident wrong answer"
    | Row | Shows |
    |---|---|
    | Latte | {{ans:d2_budget_latte_row}} |
    | Any other Espresso Bar product | {{ans:d2_budget_espresso}} as well |
    | Sum of all {{ans:d1_products}} product rows, if you added them up | {{ans:d2_budget_product_rowsum}} |
    | The visual's Total row | {{ans:d1_budget_total}} |

    Every product shows **its whole category's budget**. The filter on `ProductName` reaches `Budget` only as "the category this product belongs to". The rows add up to about {{ans:d2_budget_product_ratio}}× the real budget, while the Total row, calculated separately, is right. Nobody sets a budget for the latte. The data can't answer the question, and Power BI answers it anyway.

The fix is a measure that returns BLANK when a product is in scope: Day 3's `Budget Amount` does this with `ISINSCOPE`. The model can't stop people asking, but a measure can refuse to answer.

### Trap 2 · Budget by weekday

- [ ] Make a table of `Date[Weekday]` and `BudgetAmount`.

!!! check "Checkpoint C2 · nonsense, precisely"
    | Weekday | Sum of BudgetAmount |
    |---|---|
    | {{ans:d2_budget_weekday_top}} (highest) | {{ans:d2_budget_weekday_top_amt}} |
    | {{ans:d2_budget_weekday_low}} (lowest) | {{ans:d2_budget_weekday_low_amt}} |

    Each month's budget sits on the 1st, so this chart only tells you which weekdays happened to be the 1st of a month between 2024 and 2026. Same trap with `Date[Date]`: 1 July 2025 shows {{ans:d2_budget_jul25}} and the other 30 days of July show nothing. **Compare budget only at month, quarter or year.**

### Trap 3 · Budget by member tier

- [ ] Make a table of `Members[Tier]` and `BudgetAmount`.

Every row (Bean, Gold, Guest and Reserve) shows {{ans:d1_budget_total}}. That's **the repeating number**. There's no path from `Members` to `Budget`, so the tier can't filter it, and each row shows the grand total. When you see the same value on every row, look for a missing relationship.

### Trap 4 · The kiosk that kept its budget

- [ ] Make a matrix: rows `Stores[StoreName]`, columns `Date[Year Month]`, values `BudgetAmount` and `Line Count`. Filter the visual to `Year Month` 2025-09 to 2025-12, and find *The Loop Kiosk*.

!!! check "Checkpoint C4 · ghost budget"
    | Check | You should see |
    |---|---|
    | The Loop Kiosk closed on | {{ans:d2_s12_close}} |
    | Its last sale | {{ans:d2_s12_last_sale}} |
    | Budget for Nov 2025 / Dec 2025 | {{ans:d2_s12_nov}} / {{ans:d2_s12_dec}} |
    | Line Count for Nov–Dec 2025 | (blank) |

    Finance's plan didn't get the memo: {{ans:d2_s12_ghost}} of budget for a store with no doors. This isn't a modeling error. The model faithfully shows that the plan and reality disagree. It *will* show up as a variance on Day 3, and a good report explains it instead of hiding it.

## Part D · The weather problem (15 min)

- [ ] Drag `Weather[Date]` onto `Date[Date]`: Many to one, Single, active.
- [ ] Make a table of `Weather[City]` and `HighTempF`. Look at the numbers: Power BI **summed** the daily highs.

!!! pitfall "Sum of temperature"
    Seattle's "Sum of HighTempF" is {{ans:d2_weather_seattle_sum}}, the total of {{ans:d2_weather_seattle_days}} daily highs. Correct arithmetic, meaningless number. Fix it at the column so nobody else trips on it: select `Weather[HighTempF]` → **Column tools → Summarization → Average**. Do the same for `LowTempF`. (`PrecipIn` can stay as Sum: total rainfall is meaningful.)

- [ ] Remove and re-add `HighTempF` to the table so it picks up the new default.
- [ ] Now make a second table: `Stores[City]` and `HighTempF`.

!!! check "Checkpoint D · whose weather?"
    | Visual | Row | Average of HighTempF |
    |---|---|---|
    | by `Weather[City]` | {{ans:d2_weather_hottest}} (warmest) | {{ans:d2_weather_hottest_avg}} |
    | by `Weather[City]` | Seattle | {{ans:d2_weather_seattle_avg}} |
    | by `Weather[City]` | {{ans:d2_weather_coldest}} (coolest) | {{ans:d2_weather_coldest_avg}} |
    | by `Stores[City]` | *every* row | {{ans:d2_weather_avg_all}} |

    The second table is the repeating number again: `Stores` can't filter `Weather`.

So why not drag `Stores[City]` onto `Weather[City]`?

- **City repeats on both sides.** {{ans:d2_multi_store_cities}} of the {{ans:d2_store_cities}} cities have more than one store, and Seattle has {{ans:d2_seattle_stores}}. Weather repeats each city every day. It would be another many-to-many.
- **The online store has an address, not a climate.** `Bean Club Online` is registered in Seattle. A relationship would hand it Seattle's weather, and every "temperature vs sales" chart would include online orders shipped across the country.
- **It invites ambiguity.** One careless switch to *Both* and `Date` reaches `Sales` through `Weather` and `Stores` as well as directly.

| Option | How | Verdict |
|---|---|---|
| Many-to-many `Stores[City]`–`Weather[City]` | One drag | Works for simple visuals; fragile, and wrong for the online store |
| A `Cities` bridge dimension | A small table of cities filtering both `Stores` and `Weather` | Clean when you slice by city; see stretch goal 1 |
| **No relationship; `TREATAS` in a measure** | Day 3's `Avg High Temp` passes the selected stores' cities to `Weather` | **What this course does.** The logic lives in one visible measure, and the measure can exclude the online store |

- [ ] Leave `Weather` related to `Date` only.

## Part E · Tidy up (5 min)

- [ ] Hide the fact-side columns that dimensions now supply:

    | Table | Hide |
    |---|---|
    | Budget | `StoreID`, `Category`, `MonthStart` |
    | Weather | `Date` |

    Leave `Weather[City]` visible: it's the honest way to slice weather on its own.

- [ ] Open **Manage relationships** one last time.

!!! check "Checkpoint E · the finished star"
    | Check | You should see |
    |---|---|
    | Relationships | {{ans:d2_rel_total}} ({{ans:d2_rel_21}} from Lab 2.1 + {{ans:d2_rel_22_new}} new) |
    | Active / inactive | {{ans:d2_rel_active}} / {{ans:d2_rel_inactive}} |
    | Many-to-many | 1: `Budget[Category]` ↔ `Products[Category]`, Products filters Budget |
    | Bidirectional | none |
    | `RegionManagers` | still unrelated (it joins `Stores` on Day 5, for security) |

??? instructor "Facilitation notes"
    - Trap 1 is the moment of the day. Ask the room to predict the Latte row *before* they build the visual. Most people expect blank or an error.
    - Expect someone to ask "so should I add ProductID to the budget?" The answer is a conversation with Finance, not a modeling trick. A model can't invent a grain the business doesn't plan at.
    - If a learner's many-to-many relationship was autodetected as *Both*, Desktop may have made another relationship inactive to avoid ambiguity. Check for unexpected dashed lines.

## Stretch goals

1. **A Cities bridge.** **Modeling → New table**:

    ```dax
    Cities = DISTINCT ( Stores[City] )
    ```

    Relate `Cities[City]` → `Stores[City]` and `Cities[City]` → `Weather[City]` (both one-to-many, single). Slice by `Cities[City]`: both sales and weather respond. Now slice by `Stores[StoreName]`: weather doesn't, because filters flow *down* from Cities, not up from Stores. That's why Day 3 reaches for `TREATAS`. Delete the bridge when you're done, so your model matches tomorrow's.

2. **Kill the many-to-many.** Do the same for Category, related one-to-many to both `Products[Category]` and `Budget[Category]`:

    ```dax
    Categories = DISTINCT ( Products[Category] )
    ```

    Compare the two designs. Which one would you rather explain to a new colleague? (Many teams prefer the bridge. This course keeps the many-to-many so you see how one behaves. Delete the bridge afterwards.)

3. **Predict, then check.** Without building it: what does a table of `Stores[StoreType]` and `BudgetAmount` show? Is it trustworthy? Why does it work when the Members one didn't?

??? answer "Stretch 3"
    It works and it's trustworthy: `Stores` filters `Budget` through `StoreID`, so each store type shows the budget of its stores. Members has no route to Budget at all.

## What just happened

- **Coarser facts meet through shared dimensions.** Budget vs actual now works by store, category and month, and nowhere finer.
- **Many-to-many is a tool, not a mistake,** when neither side is unique. Keeping it single-direction kept the model unambiguous.
- **Three symptoms to know on sight:** the *repeating number* (no path), the *confident wrong answer* (a question below the fact's grain) and the *meaningless sum* (default summarization). You'll diagnose them for the rest of your career.
- **Not relating is a decision too.** Weather stays off `Stores`, for reasons you can explain.

**Next:** [Lab 2.3 · The VertiPaq diet](lab-2-3.html) weighs the model you've just finished and decides what it can lose.
