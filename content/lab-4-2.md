---
title: "Lab 4.2 · Behind the counter"
nav: Behind the counter
tag: "4.2"
kicker: "Day 4 · Lab 2 of 4"
subtitle: "The exec page tells the COO which store to worry about. Now give them the next click: a store page that opens pre-filtered, a tooltip that shows each store's daily rhythm on hover, and a chart that drills from fiscal year down to month."
duration: 55 min
level: Core
tools: Power BI Desktop · Report view
mac: Windows VM, or edit the report in the browser (work account)
lab: true
---

!!! story "The ticket"
    *"When I see a store in red, my next question is always the same: what's going on there? What sells, when are they busy, are people ordering ahead? I don't want another report. I want to click the store."*
    — Regional Manager, Northwest

## What you'll build

- A **Store Detail** drill-through page: right-click any store, anywhere in the report, and land on its own page
- An **Hourly rhythm** report-page tooltip: hover a store in the exec matrix and see when its customers buy
- A column chart that **drills down** from fiscal year to quarter to month, and the one button that confuses everybody

**Skills:** drill-through fields · keep all filters · back buttons · Top N filters · edit interactions · tooltip pages · drill-down modes · dynamic titles

## Part A · The Store Detail page (20 min)

- [ ] Add a new page and name it **Store Detail**.
- [ ] With nothing selected on the canvas, look at the **Visualizations** pane. In the **Drill through** section, drag `Stores[StoreName]` into **Add drill-through fields here**.
- [ ] Leave **Keep all filters** on. Desktop adds a **back button** (an arrow) in the top-left corner. Leave it there.

!!! why "Keep all filters"
    With it on, every filter that applies to the visual you drill *from* comes along: the Fiscal Year slicer, the Channel slicer, even a region row in a matrix. Turn it off and only the store comes through, so the detail page would show *all years* for that store. On means "the same question, about this store". That's almost always what readers expect.

- [ ] Create a title measure, then show it in a text box (**+ Value**) across the top:

```dax
Store Detail Title =
VAR store = SELECTEDVALUE ( Stores[StoreName], "Several stores" )
VAR fy = SELECTEDVALUE ( 'Date'[Fiscal Year], "all years" )
RETURN
    store & " · " & fy
```

- [ ] Add a **Card** with six values: `Net Sales`, `Orders`, `Avg Ticket`, `Gross Margin %`, `Iced Share`, `Mobile Share`.
- [ ] Add a **Clustered bar chart**: Y-axis `Products[ProductName]`, X-axis `Net Sales`. In the **Filters** pane, on *ProductName* for this visual, choose **Filter type: Top N** → **Top 5** → **By value:** `Net Sales` → **Apply filter**. Title it **Top 5 products**.
- [ ] Add a **Clustered column chart**: X-axis `Sales[Order Hour]`, Y-axis `Net Sales`. Title it **When customers buy**.

??? hint "The hour axis shows 0, 5, 10, 15, 20 and the bars are thin"
    `Order Hour` is a number, so Desktop treats the axis as continuous. In **Format → X-axis**, set **Type** to **Categorical** to get one labelled bar per hour.

- [ ] Go back to **Exec Overview**. Make sure the Fiscal Year slicer is FY2026. In the matrix, right-click **Capitol Hill** → **Drill through** → **Store Detail**.

!!! check "Checkpoint A · Capitol Hill, FY2026"
    | Card | You should see |
    |---|---|
    | Net Sales | {{ans:d4_s01_net}} |
    | Orders | {{ans:d4_s01_orders}} |
    | Avg Ticket | {{ans:d4_s01_ticket}} |
    | Gross Margin % | {{ans:d4_s01_gm}} |
    | Iced Share | {{ans:d4_s01_iced}} |
    | Mobile Share | {{ans:d4_s01_mobile}} |
    | Top product | {{ans:d4_s01_top_product}} · {{ans:d4_s01_top_product_net}} |

    Use the back button (**Ctrl+click** it in Desktop), then drill through on **South Congress**. Its Iced Share is **{{ans:d4_s08_iced}}**, almost double Capitol Hill's. Austin is hot. Lab 4.3 proves that's not a coincidence.

??? question "Drill through on Bean Club Online. Why is Iced Share blank, and is that a bug?"
    Not a bug. The online store sells only whole beans and merchandise (its top product is {{ans:d4_s14_top_product}}), so there are no hot or iced drinks to divide. `DIVIDE` returns BLANK when the denominator is blank. A blank card is honest here. A card showing 0% would claim it sells hot drinks and no iced ones.

## Part B · Make the two charts talk (5 min)

- [ ] On Store Detail (drilled to Capitol Hill), click the **Latte** bar in *Top 5 products*. The hourly chart **highlights**: the darker part of each column is lattes, and the faded part is everything else.
- [ ] Select the bar chart, then **Format → Edit interactions**. Above the hourly chart, three small icons appear: *Filter*, *Highlight* and *None*. Try **Filter**, then click Latte again. Now the column heights are lattes only.
- [ ] Decide which is more useful here and leave it that way. Then click **Edit interactions** again to turn edit mode off.

!!! tip "Highlight shows share; filter shows shape"
    *Highlight* answers "what part of each hour is lattes?". *Filter* answers "what does the latte day look like?" Neither is right in general. Pick the one that matches the question, and keep it consistent across the report.

## Part C · A report-page tooltip (20 min)

- [ ] Add a new page and name it **Hourly rhythm**.
- [ ] With nothing selected, open the **Format** pane (page settings):
    1. **Page information → Allow use as tooltip**: **On**
    2. **Canvas settings → Type**: **Tooltip** (a small canvas, about 320 × 240)
- [ ] Create two measures:

```dax
Morning Share =
DIVIDE (
    CALCULATE ( [Net Sales], Sales[Order Hour] < 11 ),
    [Net Sales]
)
```

```dax
Peak Hour =
VAR byHour =
    ADDCOLUMNS ( VALUES ( Sales[Order Hour] ), "@sales", [Net Sales] )
VAR h =
    MAXX ( TOPN ( 1, byHour, [@sales], DESC ), Sales[Order Hour] )
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( h ), BLANK (),
        h = 0, "12 am",
        h < 12, h & " am",
        h = 12, "12 pm",
        ( h - 12 ) & " pm"
    )
```

- [ ] On the tooltip canvas, add a column chart of `Net Sales` by `Sales[Order Hour]` (categorical axis, no title, small fonts) and a card with `Peak Hour` and `Morning Share`.
- [ ] Hide the page from readers: right-click its tab → **Hide page**. Tooltip pages still work when hidden.
- [ ] Back on **Exec Overview**, select the matrix. **Format → General → Tooltips** → **Type: Report page** → **Page: Hourly rhythm**.
- [ ] Hover over different stores in the matrix.

!!! check "Checkpoint C · hover and read (FY2026)"
    | Hover over… | Peak hour | Morning Share (before 11am) |
    |---|---|---|
    | The **Total** row (whole company) | {{ans:d4_peak_hour}} | {{ans:d4_morning_share}} |
    | Capitol Hill | {{ans:d4_s01_peak}} | {{ans:d4_s01_morning}} |
    | The Loop Kiosk | {{ans:d4_s12_peak}} | {{ans:d4_s12_morning}} |
    | Bean Club Online | *(meaningless, see below)* | {{ans:d4_s14_morning}} |

    Across the company the {{ans:d4_peak_hour}} hour alone is {{ans:d4_peak_hour_share}} of sales, and 7 to 9am together is {{ans:d4_seven_eight_share}}.

??? question "Why is the online store's peak hour meaningless?"
    Look at its column chart: it's flat. Web orders arrive around the clock, so whichever hour wins is noise. The giveaway is its Morning Share of {{ans:d4_s14_morning}}: if sales were spread perfectly evenly over 24 hours, the 11 hours before 11am would hold {{ans:d4_uniform_morning}}. The kiosk is the opposite. At {{ans:d4_s12_morning}} before 11am, it was a commuter stop, which may explain why it didn't survive once office attendance changed. A tooltip let you see all of that without a single click.

??? hint "The tooltip shows the default list, not my page"
    Check all three settings: the page has **Allow use as tooltip** on, the matrix's tooltip **Type** is *Report page*, and **Page** names your page. If the tooltip appears but shows the whole company for every row, the tooltip page has a page-level filter or a slicer on it. Remove it.

## Part D · Drill down through a fiscal year (10 min)

- [ ] Add a page called **Explore** (no slicers on it).
- [ ] Add a **Clustered column chart**. Drag the **Fiscal** hierarchy you built in Lab 2.1 onto the X-axis, then remove its `Date` level so the path is `Fiscal Year` › `Fiscal Quarter` › `Year Month`. (No hierarchy? Drag those three fields in that order; they form a drill path too.) Y-axis: `Net Sales`.
- [ ] Turn on **drill mode** with the single down arrow (↓) in the visual header. Click the **FY2026** column. You drop to its four quarters.
- [ ] Click **drill up** (↑). Now try the double arrow, **Go to the next level** (⇊).

!!! pitfall "⇊ adds up across years"
    *Go to the next level* shows FQ1, FQ2, FQ3 and FQ4, each **summed across every fiscal year**. FQ1 is July–September of 2024 *and* 2025 together. That's rarely what anyone wants, and the chart gives no hint. **Expand all down one level** (⑂, the forked arrow) keeps the parent: FY2025 FQ1, FY2025 FQ2, and so on. Use drill mode (↓) or ⑂, and treat ⇊ with suspicion.

- [ ] Use ⑂ from the top level. Notice that FY2024 has only FQ3 and FQ4, because the data starts in January 2024.

!!! check "Checkpoint D · drilling"
    | Question | Answer |
    |---|---|
    | Biggest quarter of FY2026 | {{ans:d4_fy26_best_fq}} · {{ans:d4_fy26_best_fq_net}} |
    | Same chart with `Date[Year]`, `Date[Quarter]`, `Date[Year Month]`: biggest quarter of calendar 2025 | {{ans:d4_2025_best_q}} · {{ans:d4_2025_best_q_net}} |

    They're the same number: October–December 2025 is calendar Q4 *and* fiscal FQ2. If your two numbers differ, one of your hierarchies is mislabelled.

??? hint "Months appear in a strange order inside a fiscal year"
    If you used `Date[Month]` as the third level, a fiscal year shows Jan, Feb… Dec, because `Month` is sorted by the calendar `Month Number`. That's why the Lab 2.1 `Fiscal` hierarchy uses `Year Month`, which sorts as text and is therefore chronological within any fiscal year.

??? instructor "Talking points"
    - Ask the room to predict the kiosk's morning share before hovering. Commuter-heavy sites are a real retail pattern, and the data was built to show it.
    - The ⇊ trap is worth a live demo with the numbers on screen. Ask "what does FQ1 mean on this chart?" and let people argue.
    - Drill-through targets can be used from any page with a `StoreName` in the clicked visual. Show it from a bar chart on another page to make the point.

## Stretch goals

1. **A drill-through button.** Add a button on Exec Overview with **Action → Type: Drill through**, **Destination: Store Detail**. It's disabled until a store is selected in the matrix. Set the disabled tooltip text to tell readers what to do.
2. **Tooltip on the line chart.** Point the line chart's tooltip at Hourly rhythm too. Hover December 2025: does the peak hour change in the holiday month?
3. **Cross-report drill-through.** Read about letting other reports in the same workspace drill into this Store Detail page (**Report settings → Cross-report drill-through**). When would that beat copying the page into every report?

## What just happened

- **Drill-through** gave every store a page of its own, with the reader's filters carried along by *Keep all filters*. It's one page, reachable from anywhere.
- **Edit interactions** changed what a click means. Highlight shows share; filter shows shape.
- A **report-page tooltip** put 300-second detail behind a hover, and showed patterns (commuter kiosk, round-the-clock web orders) without adding a single visual to the exec page.
- **Drill-down** has three buttons that look alike and behave differently. ⇊ silently adds up across parents.
