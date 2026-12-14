---
title: "Lab 4.1 · The morning briefing"
nav: The morning briefing
tag: "4.1"
kicker: "Day 4 · Lab 1 of 4"
subtitle: "Leadership meets at 8am every Monday and wants one page: are we on track, and where aren't we? Build it on brand, and make the exceptions jump out."
duration: 70 min
level: Core
tools: Power BI Desktop · Report view
mac: Windows VM, or edit the report in the browser (work account)
lab: true
---

!!! story "The ticket"
    *"Every Monday I get a 40-tab spreadsheet. I want one page: how much did we sell, are we up on last year, which stores are behind budget. If it doesn't fit on my laptop screen, I won't read it."*
    — Chief Operating Officer, Bean Counter Coffee Co.

!!! before "Before you start"
    - **Open** `BeanCounter_Day3.pbix` and save it as `BeanCounter_Day4.pbix`. You'll build all four Day 4 labs in this one file.
    - **You need** the Day 3 measures in `_Measures`, and the theme file [bean-counter-theme.json](downloads/bean-counter-theme.json) (also in `C:\BeanCounter\extras\`).
    - **Behind?** Missing measures: paste [`day3-measures.dax`](downloads/day3-measures.dax) into **DAX query view**, run it, then click **Update model with changes**. No Day 2 model at all: build one from the clean files with the catch-up tab in [Lab 2.1, Part A](lab-2-1.html#part-a-pick-your-starting-point-10-min), then run the script.

## What you'll build

An **Exec Overview** page that works at all three reading speeds (the 3-30-300 rule from the [Day 4 overview](day4.html#the-3-30-300-rule)):

- a title that names the filters, and two slicers (Fiscal Year, Channel)
- one card visual holding five KPIs: Net Sales, Net Sales YoY %, Gross Margin %, Orders, Avg Ticket
- a line chart of Net Sales against the prior year, by month
- a Region › Store matrix with three kinds of conditional formatting: data bars, rule-based icons, and font colour from a measure

**Skills:** importing a theme · the card visual · line charts with a comparison series · matrix hierarchies · conditional formatting (data bars, rules, field value) · dynamic titles · sanity-checking a page against known totals

## Part A · Theme and canvas (10 min)

- [ ] Download [bean-counter-theme.json](downloads/bean-counter-theme.json) (it's also in `C:\BeanCounter\extras\`).
- [ ] **View → Themes** (open the gallery's dropdown) **→ Browse for themes** → pick the file. Desktop confirms the import. (Error instead? See [The theme won't import](troubleshooting.html#theme).)
- [ ] Rename the first page **Exec Overview** (double-click the page tab at the bottom).
- [ ] Turn on **View → Gridlines** and **View → Snap to grid**. Visuals now click into line with each other, and alignment is half of looking professional.

!!! tip "Open the theme file in a text editor"
    It's short. `dataColors` is the series palette, in order. `good`, `neutral` and `bad` are the sentiment colours that conditional formatting offers first. `textClasses` sets the fonts, and `visualStyles` sets defaults for every visual, such as rounded borders. Change one colour, re-import, and every visual updates at once.

## Part B · Slicers and a title that says what's filtered (10 min)

- [ ] Add a **Slicer** from the Visualizations pane and drag `Date[Fiscal Year]` into its **Field** well.
- [ ] In **Format → Slicer settings → Options**, choose **Dropdown**. Under **Selection**, turn on **Single select**. Pick **FY2026** in the slicer.
- [ ] Add a second slicer with `Sales[Channel]`. Make it a dropdown too, but leave multi-select on.
- [ ] Put both slicers in the top-right corner, at the same height.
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

- [ ] **Insert → Text box**, place it in the top-left, and show `Exec Title` in it (see the hint). Change a slicer: the title should change with it, for example *Morning briefing · FY2026 · Mobile Order*.

??? hint "How do I make a text box show a measure?"
    Click inside the text box, choose **+ Value**, type `Exec Title` (or pick it), and click **Save**. It's the simplest way to get a dynamic heading with normal text formatting. A card showing only `Exec Title`, with its category label turned off, works too.

## Part C · Five KPIs in one card visual (10 min)

- [ ] From the **Visualizations** pane, add a **Card**. Use the current card visual, not the legacy one. If the visual has a single **Fields** well and holds only one value, it's the legacy card.
- [ ] Drag into its **Data** well, in this order: `Net Sales`, `Net Sales YoY %`, `Gross Margin %`, `Orders`, `Avg Ticket`. One visual now shows five values side by side.
- [ ] In the Format pane, set the layout to one row of five.
- [ ] Add `Net Sales PY` as a **reference label** for Net Sales: a smaller second value shown under the main number. Depending on your version it's a *Reference labels* field well or a Format-pane card. Readers now see this year and last year together.
- [ ] Stretch the card visual across the page, under the title.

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
    Check that the Fiscal Year slicer says FY2026 (July 2025 to June 2026), not calendar 2026, and that the Channel slicer is cleared. If Net Sales is right but YoY % is blank, `Net Sales PY` needs a marked date table (Lab 2.1) and an active relationship from `Date[Date]` to `Sales[OrderDate]`. More in [Troubleshooting](troubleshooting.html#ti-blank).

## Part D · The trend, with context (10 min)

- [ ] Click an empty part of the canvas, then add a **Line chart** under the card, on the left, about 60% of the page width.
- [ ] **X-axis:** `Date[Year Month]`. **Y-axis:** `Net Sales` and `Net Sales PY`. Two lines appear, one per measure.
- [ ] Mute the comparison. In **Format → Lines**, choose the `Net Sales PY` series, make it grey or light caramel, and make it dashed. `Net Sales` keeps the strong copper from the theme.
- [ ] Turn on **Markers** for `Net Sales` only. Readers who can't tell the line colours apart can still tell the lines apart.
- [ ] Change the title (**Format → General → Title**) to say the point: **Sales up on last year every month, but the gap is closing**.

!!! check "Checkpoint D · read the trend"
    | Question | Answer |
    |---|---|
    | Biggest month of FY26 | {{ans:d4_peak_month}} · {{ans:d4_peak_month_net}} |
    | Smallest month of FY26 | {{ans:d4_low_month}} · {{ans:d4_low_month_net}} |
    | Months where Net Sales fell below PY | {{ans:d4_months_below_py}} |
    | Growth in July 2025 vs July 2024 | {{ans:d4_jul_yoy}} |
    | Growth in June 2026 vs June 2025 | {{ans:d4_jun_yoy}} |

    The headline {{ans:core_yoy_fy26}} hides a story: growth started the year at {{ans:d4_jul_yoy}} and ended it at {{ans:d4_jun_yoy}}. A line chart shows that; a card can't.

??? hint "My months are in the wrong order"
    `Year Month` is text like `2025-07`, so it sorts correctly on its own. If you used `Month` instead, you'll see Jan…Dec, which puts January in the middle of a fiscal year that starts in July. Use `Year Month`, or `Month Start` as a continuous axis.

## Part E · The matrix that points at problems (25 min)

- [ ] Click an empty part of the canvas, then add a **Matrix** to the right of the line chart.
- [ ] **Rows:** `Stores[Region]`, then `Stores[StoreName]`. **Values:** `Net Sales`, `Net Sales YoY %`, `Budget Var %`. You see four region rows.
- [ ] Click the **expand all** button (⑂) in the visual header. The stores appear under each region.
- [ ] Click the `Net Sales` column header to sort by it, descending.

**Conditional formatting** changes how a cell looks based on its value, so the exceptions find the reader. Add three kinds, one per column: right-click each field in the **Values** well → **Conditional formatting**.

**1. Data bars on Net Sales.** These show size at a glance.

- [ ] `Net Sales` → **Data bars**. Set the positive bar colour to the theme copper. Leave **Show bar only** unticked: bars and numbers together beat either alone.

**2. Icons on Budget Var % by rules.** These show above or below target.

- [ ] `Budget Var %` → **Icons** → **Format style: Rules**. Set three rules, with **Number** (not Percent) in every box:

    | If value | and | Icon |
    |---|---|---|
    | ≥ 0 | ≤ Max | green circle with a tick |
    | ≥ -0.05 | < 0 | amber triangle with an exclamation mark |
    | ≥ Min | < -0.05 | red circle with a cross |

!!! pitfall "Percent doesn't mean what you think"
    In the rules dialog, **Percent** means *percent of the way from the column's minimum to its maximum*, not the value. Pick Percent and type 0, and every store above the worst one turns green. Always choose **Number** and type the decimal (`-0.05` for −5%).

**3. Font colour on YoY % from a measure.** A measure returns a colour code, so any business rule you can write in DAX can decide the colour.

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

- [ ] Line up the slicers, card, chart and matrix with equal gaps. **Ctrl+click** several visuals, then use **Format → Align** and **Distribute**.
- [ ] Give the matrix a title that says the point: **Budget missed almost everywhere; growth wasn't the problem**.
- [ ] Step back from the screen. What do you see first? It should be the cards, then the icons.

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

1. **Sparkline in the matrix.** A matrix can show a tiny line chart per row. Right-click `Net Sales` in the Values well → **Add a sparkline**, with Y-axis Net Sales and X-axis `Date[Year Month]`. Does it help, or is the row too busy now?
2. **Like-for-like.** Add `LFL Net Sales` (Lab 3.2) to the card's reference labels, or as a matrix column. How does the headline growth change when new and closed stores are excluded?
3. **Budget line.** Add `Budget Amount` to the line chart as a third series. Is it clearer than the matrix icons? For whom?

## What just happened

- **A theme styled everything once**, so you spent the lab on decisions instead of fonts. Change the theme and every page follows.
- **The page answers at three speeds**: cards in 3 seconds, trend and matrix in 30. The 300-second detail goes behind a click next.
- **Conditional formatting points at exceptions.** Rules use **Number**, not Percent, and a field-value measure lets any DAX rule pick the colour.
- **Good pages raise good questions.** New and closed stores distort YoY, and a budget can outlive the store it was written for. The page made both visible in under a minute.

**Next:** [Lab 4.2 · Behind the counter](lab-4-2.html) gives this matrix its next click: a store page, an hourly tooltip and a drill-down.
