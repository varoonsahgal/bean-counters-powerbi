---
title: "Lab 3.1 · First pull"
nav: First pull
tag: "3.1"
kicker: "Day 3 · Lab 1 of 4"
subtitle: "The first shot of the morning tells you if the grinder is set right. Write the core measures every report uses, prove them in DAX query view, then file them neatly."
duration: 60 min
level: Core
tools: Power BI Desktop · DAX query view
mac: Windows VM, or web modeling in the service (check measures with a table visual)
lab: true
---

!!! story "The ticket"
    *"Finance says revenue is one number, Ops says another, and Marketing has a third from a spreadsheet. I don't care whose is right. I want one definition of each number, written down once, that every report uses."*
    — Chief Financial Officer, Bean Counter Coffee Co.

!!! before "Before you start"
    - **Open** `BeanCounter_Day2.pbix`, saved at the end of Day 2.
    - **You need** the seven tables, a `Date` table marked as a date table, the Sales and Budget relationships, and the `_Measures` table from Lab 2.1.
    - **Behind?** Build the minimum model described in the [Day 2 wrap](day2.html#wrap-and-catch-up). Start from the clean files in [Lab 2.1, Part A](lab-2-1.html#part-a-pick-your-starting-point-10-min).
    - **Save as** `BeanCounter_Day3.pbix` in Part A. You'll use this one file all day.

## What you'll build

Twelve explicit, formatted measures in `_Measures`, filed in display folders: the nine core sales and margin measures, plus Member Sales, Member Share and Items per Order. You prove each one in DAX query view against the numbers on this page before it goes into the model.

**Skills:** calculated column vs measure · implicit vs explicit measures · `SUM`, `SUMX`, `DISTINCTCOUNT`, `DIVIDE`, `RELATED`, `FILTER` · DAX query view: `DEFINE MEASURE`, `EVALUATE`, `SUMMARIZECOLUMNS`, CodeLens · format strings · display folders

## Part A · Set up the bench (5 min)

- [ ] Open `BeanCounter_Day2.pbix` and immediately **File → Save as** `BeanCounter_Day3.pbix`.
- [ ] In the **Data** pane, check the model from Day 2: `Sales`, `Products`, `Stores`, `Members`, `Date`, `Budget`, `Weather` and `_Measures` (holding Day 2's `Line Count`). `Date` should be marked as a date table.
- [ ] Open **DAX query view** (fourth icon down the left edge). You'll do most of today's work here.

!!! mac "On a Mac without a VM"
    Open the published semantic model in the service and choose **Open data model** to edit it in the browser. You can create measures there (**New measure**) and check them with a table visual on a report. DAX query view is a Desktop feature first. If your tenant offers DAX queries in the browser, use them. If not, build each checkpoint as a table visual instead.

## Part B · A column vs a measure (10 min)

Do it the tempting way first, so you can see what it costs.

- [ ] Go to **Table view**, select `Sales`, then **Table tools → New column** and enter:

```dax
Line Net = Sales[Quantity] * Sales[UnitPrice] - Sales[DiscountAmount]
```

- [ ] Look at the new column. It holds a value for each of the {{ans:d1_rows_clean}} rows, computed at refresh and **stored** in the model.
- [ ] Switch to **Report view** and drag `Line Net` into a new **card**. Power BI shows *Sum of Line Net*. That's an **implicit measure**: Power BI decided to sum it for you.

!!! check "Checkpoint B · the tempting way"
    | Visual | You should see |
    |---|---|
    | Card: Sum of Line Net | {{ans:core_net}} |

    The number is right. The approach isn't: a value stored for every row, plus an unnamed "sum of" that each report author can recreate differently (average? count?).

- [ ] Delete the card, then delete the `Line Net` column (right-click it in the Data pane → **Delete from model**). A measure gives you the same total without storing anything.

!!! why "When *is* a column right?"
    When you need to **slice or group** by the value: put it on an axis, in a slicer, or in a relationship. "Price band", "Is weekend" and "Order hour" are good columns (and ideally made in Power Query or upstream). "Line net amount" is only ever summed, so it's a measure.

## Part C · The nine core measures (20 min)

Define all nine in one query, check the results, then add them to the model in one click.

- [ ] In DAX query view, paste this and press **Run** (or <kbd>F5</kbd>):

```dax
DEFINE
    MEASURE '_Measures'[Gross Sales] = SUMX ( Sales, Sales[Quantity] * Sales[UnitPrice] )
    MEASURE '_Measures'[Discounts] = SUM ( Sales[DiscountAmount] )
    MEASURE '_Measures'[Net Sales] = [Gross Sales] - [Discounts]
    MEASURE '_Measures'[Units Sold] = SUM ( Sales[Quantity] )
    MEASURE '_Measures'[Orders] = DISTINCTCOUNT ( Sales[OrderID] )
    MEASURE '_Measures'[Avg Ticket] = DIVIDE ( [Net Sales], [Orders] )
    MEASURE '_Measures'[COGS] = SUMX ( Sales, Sales[Quantity] * RELATED ( Products[UnitCost] ) )
    MEASURE '_Measures'[Gross Profit] = [Net Sales] - [COGS]
    MEASURE '_Measures'[Gross Margin %] = DIVIDE ( [Gross Profit], [Net Sales] )
EVALUATE
SUMMARIZECOLUMNS (
    'Date'[Fiscal Year],
    "Net Sales", [Net Sales],
    "Orders", [Orders],
    "Avg Ticket", [Avg Ticket],
    "Gross Margin %", [Gross Margin %]
)
ORDER BY 'Date'[Fiscal Year]
```

- [ ] Compare the result grid with Checkpoint C below. (The grid may show raw decimals. Formatting comes in Part E.)

!!! check "Checkpoint C · the first pull, by fiscal year"
    | Fiscal Year | Net Sales | Orders | Avg Ticket | Gross Margin % |
    |---|---|---|---|---|
    | FY2024 | {{ans:core_net_fy24}} | {{ans:core_orders_fy24}} | {{ans:core_ticket_fy24}} | {{ans:core_gm_fy24}} |
    | FY2025 | {{ans:core_net_fy25}} | {{ans:core_orders_fy25}} | {{ans:core_ticket_fy25}} | {{ans:core_gm_fy25}} |
    | FY2026 | {{ans:core_net_fy26}} | {{ans:core_orders_fy26}} | {{ans:core_ticket_fy26}} | {{ans:core_gm_fy26}} |

    Only three rows. FY2027 exists in the `Date` table (it runs to December 2026) but has no sales, so `SUMMARIZECOLUMNS` drops it. FY2024 is small because the data starts in January 2024, so it's a six-month fiscal year.

??? hint "My numbers are different"
    - **Net Sales too high by a few percent?** Check that your Day 1 `Sales` query still filters out `sales_2025_03 - Copy.csv`.
    - **Orders far too high?** You used `COUNTROWS ( Sales )` (lines) instead of `DISTINCTCOUNT ( Sales[OrderID] )` (orders). An order has {{ans:d3_items_per_order}} items on average, spread over one or more lines.
    - **COGS errors with "column cannot be found"?** `RELATED` needs a relationship from `Sales` to `Products` and a row context. It works inside `SUMX`, not on its own in a measure.
    - **Every fiscal year shows the same total?** `Date` isn't related to `Sales[OrderDate]`, or the relationship is inactive. Check Model view.
    - **Still stuck?** [Troubleshooting: my numbers don't match the checkpoint](troubleshooting.html#checkpoint-mismatch).

- [ ] Click **Update model with changes**, the CodeLens link just above `DEFINE`. All nine measures appear in `_Measures` in the Data pane.

!!! why "Why SUMX for Gross Sales but SUM for Discounts?"
    `DiscountAmount` is already an amount per line, so adding it up is a plain `SUM`. Gross sales don't exist as a column. Each line's quantity × price has to be computed *before* adding, and that needs an iterator. `SUM ( Sales[Quantity] ) * SUM ( Sales[UnitPrice] )` would multiply two totals and give {{ans:d3_wrong_gross}}, which is nonsense.

!!! check "Checkpoint C2 · all-time totals"
    Add a table visual with the nine measures and no other fields:

    | Measure | All time |
    |---|---|
    | Gross Sales | {{ans:core_gross}} |
    | Discounts | {{ans:core_discounts}} |
    | Net Sales | {{ans:core_net}} |
    | Units Sold | {{ans:core_units}} |
    | Orders | {{ans:core_orders}} |
    | Avg Ticket | {{ans:core_avg_ticket}} |
    | COGS | {{ans:core_cogs}} |
    | Gross Profit | {{ans:core_gp}} |
    | Gross Margin % | {{ans:core_gm}} |

## Part D · Members and baskets (10 min)

The loyalty team wants to know how much of the business comes from members. Walk-in customers are the `GUEST` member you created on Day 1.

- [ ] Write Member Sales with an **iterator over a filtered table**. In DAX query view, run:

```dax
DEFINE
    MEASURE '_Measures'[Member Sales] =
        SUMX (
            FILTER ( Sales, Sales[MemberID] <> "GUEST" ),
            Sales[Quantity] * Sales[UnitPrice] - Sales[DiscountAmount]
        )
    MEASURE '_Measures'[Member Share] = DIVIDE ( [Member Sales], [Net Sales] )
    MEASURE '_Measures'[Items per Order] = DIVIDE ( [Units Sold], [Orders] )
EVALUATE
SUMMARIZECOLUMNS (
    'Date'[Fiscal Year],
    "Member Sales", [Member Sales],
    "Member Share", [Member Share],
    "Items per Order", [Items per Order]
)
ORDER BY 'Date'[Fiscal Year]
```

Read Member Sales aloud: *keep only the sales rows that aren't GUEST, then add up each row's net amount.*

- [ ] Compare the result with Checkpoint D, then click **Update model with changes**.

!!! check "Checkpoint D · members and baskets"
    | Check | You should see |
    |---|---|
    | Member Sales, all time | {{ans:d3_member_sales}} |
    | Member Share, all time | {{ans:d3_member_share}} |
    | Member Share, FY2025 → FY2026 | {{ans:d3_member_share_fy25}} → {{ans:d3_member_share_fy26}} |
    | Items per Order (every fiscal year) | {{ans:d3_items_per_order}} |

    Members are a growing share of sales, but basket size hasn't moved. That's worth telling the Loyalty Manager: the program brings people back, but it doesn't make baskets bigger.

!!! note "You'll rewrite Member Sales after lunch"
    `FILTER ( Sales, … )` iterates every visible sales row. It's correct, and it's the clearest way to see what an iterator does. In Lab 3.2 you'll rewrite it with `CALCULATE`. That version is shorter, faster on big tables, and reuses `[Net Sales]` instead of repeating its logic.

## Part E · Format and file (10 min)

A measure without a format is a number nobody trusts. A model with fifty unfoldered measures is a model nobody can use.

- [ ] Go to **Model view**. In the Data pane, expand `_Measures`. Hold <kbd>Ctrl</kbd> and click several measures to select them together: the **Properties** pane then edits them all at once.
- [ ] Set formats:

    | Measures | Format |
    |---|---|
    | Gross Sales, Discounts, Net Sales, COGS, Gross Profit, Member Sales | Currency, 0 decimals |
    | Avg Ticket | Currency, 2 decimals |
    | Units Sold, Orders | Whole number, thousands separator |
    | Items per Order | Decimal, 2 decimals |
    | Gross Margin %, Member Share | Percentage, 1 decimal |

- [ ] Set **Display folder**:

    | Folder | Measures |
    |---|---|
    | `1 · Sales` | Gross Sales, Discounts, Net Sales, Units Sold, Orders, Avg Ticket, Items per Order |
    | `2 · Margin` | COGS, Gross Profit, Gross Margin % |
    | `3 · Customers` | Member Sales, Member Share |

    You'll add `4 · Mix`, `5 · Share of total`, `6 · Time`, `7 · Budget & weather` and `8 · Ranking & labels` as the day goes on.

- [ ] Give `Net Sales` a **Description**: *Quantity × unit price, minus discounts. Excludes tax. The company's definition of revenue.* Descriptions show as tooltips in the Data pane, and Copilot and other tools read them.
- [ ] Hide the raw number columns so nobody sums them directly. In `Sales`, right-click `Quantity`, `UnitPrice` and `DiscountAmount` → **Hide in report view**.
- [ ] Select the model itself in Model view and set **Discourage implicit measures** to **On** in Properties.

!!! check "Checkpoint E · the menu board"
    - [ ] `_Measures` shows three folders holding your twelve new measures (Day 2's `Line Count` sits outside them)
    - [ ] A card with `Net Sales` shows a dollar sign and no decimals
    - [ ] Dragging `Sales[Quantity]` onto the canvas is no longer possible (it's hidden)
    - [ ] Hovering over `Net Sales` in the Data pane shows your description

## Part F · Prove it on a page (5 min)

- [ ] Build a **matrix**: `Products[Category]` on rows, and `Net Sales`, `Gross Margin %` in values.
- [ ] Build a **table**: `Stores[StoreName]` and `Net Sales`, sorted by Net Sales, descending.

!!! check "Checkpoint F · category and store"
    | Category | Net Sales | Gross Margin % |
    |---|---|---|
    | Espresso Bar | {{ans:d3_net_espresso}} | {{ans:d3_gm_espresso}} |
    | Bakery | {{ans:d3_net_bakery}} | {{ans:d3_gm_bakery}} |
    | Whole Bean | {{ans:d3_net_bean}} | {{ans:d3_gm_bean}} |
    | Brewed & Tea | {{ans:d3_net_brewed}} | {{ans:d3_gm_brewed}} |
    | Merch | {{ans:d3_net_merch}} | {{ans:d3_gm_merch}} |

    Top of the store table: **{{ans:d3_top_store}}** with {{ans:d3_top_store_net}}, then **{{ans:d3_second_store}}** with {{ans:d3_second_store_net}}. The best "store" isn't a café at all. Hold that thought for Lab 3.2.

??? instructor "Teaching notes"
    - Part B is worth the five minutes. Several people will defend the column ("it works!"). Let the Day 2 VertiPaq numbers do the arguing.
    - The most common mistake in Part C is a typo in a table name. DAX query view underlines it. Show people how to read the error panel.
    - If someone's Day 2 model is broken, give them the Day 2 catch-up and the [Day 3 catch-up script](downloads/day3-measures.dax) rather than debugging relationships now.
    - Brewed & Tea has the best margin but the smallest sales of the drink categories. That's a good discussion prompt about which number matters.

## Stretch goals

1. **List your measures with DAX.** In DAX query view, run `EVALUATE INFO.VIEW.MEASURES()`. You get one row per measure with its expression, format string and display folder. That's documentation you can paste into a wiki.
2. **Average units per line.** Write `Units per Line = DIVIDE ( [Units Sold], COUNTROWS ( Sales ) )` and compare it with Items per Order. What does the difference tell you about how orders are structured?
3. **A margin without COGS.** Rewrite `Gross Margin %` with variables (`VAR Profit = …`, `VAR Revenue = …`), as on the [day page](day3.html#var-return-and-divide). Confirm it returns {{ans:core_gm}}.

## What just happened

- **Measures, not columns**, for anything you add up. You deleted a stored column and lost nothing.
- **Iterators** (`SUMX`) compute row by row, then add up. That's why Gross Sales and COGS come out right. `RELATED` reads across a relationship inside that row context.
- **Query first, visual second.** DAX query view showed a whole table of results to check against known answers before anything reached a visual.
- **Formats, folders, descriptions and hidden columns** turned a pile of formulas into a model other people can use safely.

**Next:** [Lab 3.2 · Dialing in](lab-3-2.html), where `CALCULATE` reshapes the filter context these measures run in.
