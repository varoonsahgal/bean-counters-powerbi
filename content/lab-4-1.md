---
title: "Lab 4.1 · The morning briefing"
nav: The morning briefing
tag: "4.1"
kicker: "Day 4 · Lab 1 of 4"
subtitle: "The leadership team meets at 8am every Monday. They want one page that answers 'are we on track, and where aren't we?' in three seconds, and then shows them where to look. Build it, on brand, and make the exceptions jump out."
duration: 70 min
level: Core
tools: Power BI Desktop · Report view
mac: Windows VM, or edit the report in the browser (work account)
lab: true
---

!!! story "The ticket"
    *"Every Monday I get a 40-tab spreadsheet. I want one page: how much did we sell, are we up on last year, which stores are behind budget. If it doesn't fit on my laptop screen, I won't read it."*
    — Chief Operating Officer, Bean Counter Coffee Co.

## What you'll build

An **Exec Overview** page that works at all three speeds:

- a title and two slicers (Fiscal Year, Channel)
- one card visual holding five KPIs: Net Sales, Net Sales YoY %, Gross Margin %, Orders, Avg Ticket
- a line chart of Net Sales against the prior year, by month
- a Region › Store matrix with three kinds of conditional formatting: data bars, rule-based icons and colour from a measure

**Skills:** importing a theme · the card visual · line charts with a comparison series · matrix hierarchies · conditional formatting (data bars, rules, field value) · dynamic titles · sanity-checking a page against known totals

!!! note "Start from your Day 3 file"
    Open `BeanCounter_Day3.pbix` and save it as `BeanCounter_Day4.pbix`. You need the Day 3 measures. If you're missing some, go to **DAX query view**, open [downloads/day3-measures.dax](downloads/day3-measures.dax), run it, and click **Update model with changes**.

## Part A · Theme and canvas (10 min)

- [ ] Download [bean-counter-theme.json](downloads/bean-counter-theme.json) (it's also in `C:\BeanCounter\extras\`).
- [ ] **View → Themes** (open the gallery's dropdown) **→ Browse for themes** → pick the file. Desktop confirms the import.
- [ ] Rename the first page **Exec Overview** (double-click the page tab).
- [ ] Turn on **View → Gridlines** and **Snap to grid**. Alignment is half of looking professional.

!!! tip "Open the theme file in a text editor"
    It's short. `dataColors` is the series palette in order. `good`, `neutral` and `bad` are the sentiment colours that conditional formatting offers first. `textClasses` set the fonts, and `visualStyles` sets defaults such as rounded borders for every visual. Change one colour, re-import, and watch every visual update at once.

## Part B · Slicers and a title that says what's filtered (10 min)

- [ ] Add a slicer with `Date[Fiscal Year]`. In **Format → Slicer settings → Options**, choose **Dropdown**, and under **Selection** turn on **Single select**. Select **FY2026**.
- [ ] Add a second slicer with `Sales[Channel]`. Make it a dropdown too, but leave multi-select on.
- [ ] Put both slicers in the top-right corner, the same height.
- [ ] Create this measure in `_Measures` for the page title:

```dax
Exec Title =
VAR fy = SELECTEDVALUE ( 'Date'[Fiscal Year], "All years" )
VAR channels =
    IF (
        ISFILTERED ( Sales[Channel] ),
        " · " & CONCATENATEX ( VALUES ( Sales[Channel] ), Sales[Channel], ", " ),
        ""
    )
RETURN
    "Morning briefing · " & fy & channels
```

- [ ] Add a **Text box** in the top-left, or a card showing only `Exec Title` with the category label turned off. Either way, the title should change when you change a slicer.

??? hint "How do I make a text box show a measure?"
    In a text box, choose **+ Value**, type `Exec Title` (or pick it), and click **Save**. It's the simplest way to get a dynamic heading with normal text formatting.

## Part C · Five KPIs in one card visual (10 min)

- [ ] From the **Visualizations** pane, add a **Card**. Use the current card visual, not the legacy one: if the visual has a single **Fields** well and holds only one value, it's the legacy card.
- [ ] Drag into its **Data** well, in this order: `Net Sales`, `Net Sales YoY %`, `Gross Margin %`, `Orders`, `Avg Ticket`. One visual now holds five cards.
- [ ] In the Format pane, set the layout to one row of five. Then add `Net Sales PY` as a **reference label** for Net Sales (a *Reference labels* field well or Format-pane card, depending on your version). Readers see "this year" and "last year" side by side.
- [ ] Stretch the card visual across the page under the title.

!!! check "Checkpoint C · the 3-second answer (Fiscal Year = FY2026, all channels)"
    | Card | You should see |
    |---|---|
    | Net Sales | {{ans:core_net_fy26}} |
    | Net Sales YoY % | {{ans:core_yoy_fy26}} |
    | Gross Margin % | {{ans:core_gm_fy26}} |
    | Orders | {{ans:core_orders_fy26}} |
    | Avg Ticket | {{ans:core_ticket_fy26}} |

    Now set the Channel slicer to **Mobile Order** only. Net Sales drops to **{{ans:d4_fy26_mobile_net}}**, which is {{ans:d4_fy26_mobile_share}} of the year. Clear the Channel slicer before you go on.

??? hint "My numbers are slightly off"
    Check the Fiscal Year slicer says FY2026 (July 2025 to June 2026), not calendar 2026. Check the Channel slicer is cleared. If Net Sales is right but YoY % is blank, `Net Sales PY` needs a marked date table (Lab 2.1) and an active relationship from `Date[Date]` to `Sales[OrderDate]`.

## Part D · The trend, with context (10 min)

- [ ] Add a **Line chart** under the card on the left, about 60% of the width.
- [ ] **X-axis:** `Date[Year Month]`. **Y-axis:** `Net Sales` and `Net Sales PY`.
- [ ] Make the comparison quiet. In **Format → Lines**, choose the `Net Sales PY` series, make it grey or a light caramel, and make it dashed. `Net Sales` keeps the strong copper from the theme.
- [ ] Turn on **Markers** for `Net Sales` only. Markers help readers who can't tell the line colours apart.
- [ ] Change the title to say the point: **Sales up on last year every month, but the gap is closing**.

!!! check "Checkpoint D · read the trend"
    | Question | Answer |
    |---|---|
    | Biggest month of FY26 | {{ans:d4_peak_month}} · {{ans:d4_peak_month_net}} |
    | Smallest month of FY26 | {{ans:d4_low_month}} · {{ans:d4_low_month_net}} |
    | Months where Net Sales fell below PY | {{ans:d4_months_below_py}} |
    | Growth in July 2025 vs July 2024 | {{ans:d4_jul_yoy}} |
    | Growth in June 2026 vs June 2025 | {{ans:d4_jun_yoy}} |

    The headline {{ans:core_yoy_fy26}} hides a story: growth started the year at {{ans:d4_jul_yoy}} and ended it at {{ans:d4_jun_yoy}}. That's the sort of thing a line chart shows and a card can't.

??? hint "My months are in the wrong order"
    `Year Month` is text like `2025-07`, so it sorts correctly on its own. If you used `Month` instead, you'll see Jan…Dec, which puts January in the middle of a fiscal year that starts in July. Use `Year Month`, or `Month Start` as a continuous axis.

## Part E · The matrix that points at problems (25 min)

- [ ] Add a **Matrix** to the right of the line chart.
- [ ] **Rows:** `Stores[Region]`, then `Stores[StoreName]`. **Values:** `Net Sales`, `Net Sales YoY %`, `Budget Var %`.
- [ ] Use the **expand all** button (⑂) in the visual header to show the stores under each region.
- [ ] Sort by `Net Sales` descending (click the column header).

Now add three kinds of conditional formatting, one per column. Right-click each field in the **Values** well → **Conditional formatting**.

**1. Data bars on Net Sales.** These show size at a glance.

- [ ] `Net Sales` → **Data bars**. Positive bar colour: the theme copper. Leave **Show bar only** unticked: bars and numbers together beat either alone.

**2. Icons on Budget Var % by rules.** These show above or below target.

- [ ] `Budget Var %` → **Icons** → **Format style: Rules**. Set three rules, with **Number** (not Percent) in every box:

    | If value | and | Icon |
    |---|---|---|
    | ≥ 0 | ≤ Max | green circle with a tick |
    | ≥ -0.05 | < 0 | amber triangle with an exclamation mark |
    | ≥ Min | < -0.05 | red circle with a cross |

!!! pitfall "Percent doesn't mean what you think"
    In the rules dialog, **Percent** means *percent of the way from the column's minimum to its maximum*, not the value. Pick Percent and type 0, and every store above the worst one turns green. Always choose **Number** and type the decimal (`-0.05` for −5%).

**3. Font colour on YoY % from a measure.** This lets you encode any business rule.

- [ ] Create the measure:

```dax
YoY Colour =
VAR y = [Net Sales YoY %]
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( y ), BLANK (),
        y < 0, "#A3393D",       // shrinking: berry
        y >= 0.25, "#3B6A8A",   // suspiciously high: blue, "look twice"
        "#2A1A12"               // normal: ink
    )
```

- [ ] `Net Sales YoY %` → **Font color** → **Format style: Field value** → **What field should we base this on?** `YoY Colour`.

!!! check "Checkpoint E · the 30-second answer (FY2026)"
    | Question | Answer |
    |---|---|
    | Fastest-growing region | {{ans:d4_region_best}} · {{ans:d4_region_best_yoy}} |
    | Slowest-growing region | {{ans:d4_region_low}} · {{ans:d4_region_low_yoy}} |
    | Fastest-growing store | {{ans:d4_best_yoy_store}} · {{ans:d4_best_yoy}} |
    | Fastest-shrinking store | {{ans:d4_worst_yoy_store}} · {{ans:d4_worst_yoy}} |
    | Stores at or above budget (green) | {{ans:d4_stores_over_budget}}: {{ans:d4_over_budget_store}}, {{ans:d4_over_budget_var}} |
    | Within 5% below budget (amber) | {{ans:d4_stores_within5}} |
    | More than 5% below budget (red) | {{ans:d4_stores_below5}} |
    | Company total Budget Var % | {{ans:d4_fy26_budget_var_pct}}, a {{ans:d4_fy26_budget_short}} shortfall |

??? question "Every continuing store grew by double digits, yet only one beat budget. Is the business doing well?"
    Both things are true, and the page should show both. Sales grew {{ans:core_yoy_fy26}}, but Finance set the FY26 budget higher still. Total budget was {{ans:d4_fy26_budget}}. That's why the YoY column is mostly ink and the budget column is mostly amber and red. The COO's real question is whether the budget was unrealistic or the stores underdelivered. The page doesn't answer that, but it gets the right question asked in under a minute.

??? question "North Loop is up {{ans:d4_best_yoy}}. Should it get an award?"
    No. North Loop opened in April 2025, so FY25 had about three months of its sales and FY26 had twelve. The Loop Kiosk's {{ans:d4_worst_yoy}} is the same effect in reverse: it closed at the end of October 2025. Deep Ellum ({{ans:d4_s10_yoy}}) opened in September 2024, part-way through FY25. That's what the blue "look twice" font colour flags. Among the {{ans:d4_lfl_store_count}} stores open for the whole of both years, the real range is {{ans:d4_lfl_worst_store}} at {{ans:d4_lfl_worst_yoy}} to {{ans:d4_lfl_best_store}} at {{ans:d4_lfl_best_yoy}}. This is why the like-for-like measure from Lab 3.2 exists.

??? question "Why is The Loop Kiosk {{ans:d4_worst_budget_var}} against budget?"
    Finance budgeted the kiosk through December 2025, but it closed on 31 October. November and December have budget and no sales. Budget models often lag real-world decisions. This is a good example of a number that is *correct* but needs a footnote, or a tooltip.

## Part F · Polish (5 min)

- [ ] Align the slicers, card, chart and matrix to the grid with equal gaps between them (select several visuals, then **Format → Align** and **Distribute**).
- [ ] Give the matrix a title that says the point: **Budget missed almost everywhere; growth wasn't the problem**.
- [ ] Look at the page from across the room. What do you see first? It should be the cards, then the icons.

??? solution "Reference build: what's where"
    | Visual | Fields | Formatting that matters |
    |---|---|---|
    | Text box | `Exec Title` (as a value) | Theme title font, about 18 pt |
    | Slicer | `Date[Fiscal Year]` | Dropdown, single select, FY2026 |
    | Slicer | `Sales[Channel]` | Dropdown, multi-select |
    | Card | Net Sales, Net Sales YoY %, Gross Margin %, Orders, Avg Ticket | One row; reference label Net Sales PY |
    | Line chart | X: `Date[Year Month]`; Y: Net Sales, Net Sales PY | PY dashed and muted; markers on Net Sales |
    | Matrix | Rows: Region › StoreName; Values: Net Sales, Net Sales YoY %, Budget Var % | Data bars · font colour from `YoY Colour` · icons by Number rules |

??? instructor "Timing and common stumbles"
    - Allow 10 minutes of slack: someone always picks the legacy card, or drags a field in while another visual is selected and changes that visual by accident.
    - The Percent vs Number trap in conditional formatting catches about half the room. Let it happen, then ask "why is a store that missed budget green?"
    - If people finish early, send them to stretch goal 2. The like-for-like conversation is the best discussion of the day.

## Stretch goals

1. **Sparkline in the matrix.** Matrix and table values can show a sparkline for a measure across a date field (right-click `Net Sales` in the Values well → **Add a sparkline**, Y-axis Net Sales, X-axis `Date[Year Month]`). Does it help, or is the row too busy now?
2. **Like-for-like.** Add `LFL Net Sales` (Lab 3.2) to the card's reference labels, or as a matrix column. How does the headline growth change when new and closed stores are excluded?
3. **Budget line.** Add `Budget Amount` to the line chart as a third series. Is it clearer than the matrix icons? For whom?

## What just happened

- A **theme** did the styling work once. You spent the lab on decisions, not on fonts.
- The page answers at three speeds: cards (3 s), trend and matrix (30 s), and, from Lab 4.2, drill-through (300 s).
- **Conditional formatting** turned a table of numbers into a page that points at exceptions. Rules use **Number**, not Percent. Field-value formatting lets any DAX rule decide the colour.
- The numbers raised real questions: new and closed stores distort YoY, and a budget can outlive the store it was written for. A good page makes those questions quick to ask.
