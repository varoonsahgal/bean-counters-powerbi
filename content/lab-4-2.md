---
title: "Lab 4.2 · Behind the counter"
nav: Behind the counter
tag: "4.2"
kicker: "Day 4 · Lab 2 of 4"
subtitle: "The exec page flags the store to worry about. Now add the next click: a pre-filtered store page, an hourly tooltip on hover, and a chart that drills from year to month."
duration: 55 min
level: Core
tools: Power BI Desktop · Report view
mac: Windows VM, or edit the report in the browser (work account)
lab: true
---

!!! story "The ticket"
    *"When I see a store in red, my next question is always the same: what's going on there? What sells, when are they busy, are people ordering ahead? I don't want another report. I want to click the store."*
    — Regional Manager, Northwest

!!! before "Before you start"
    - **Open** `BeanCounter_Day4.pbix` from Lab 4.1.
    - **You need** the Exec Overview matrix and slicers (Lab 4.1). Also `Iced Share` and `Mobile Share` (Lab 3.2), `Sales[Order Hour]` (Lab 2.3, Part C) and the `Fiscal` hierarchy (Lab 2.1, Part E).
    - **Behind?** Build the [Lab 4.1 matrix](lab-4-1.html#part-e-the-matrix-that-points-at-problems-25-min) first: you drill and hover from it. Missing measures: run [`day3-measures.dax`](downloads/day3-measures.dax) (see [Lab 4.1](lab-4-1.html)).

## What you'll build

- A **Store Detail** drill-through page: right-click any store, anywhere in the report, and land on a page about that store
- An **Hourly rhythm** report-page tooltip: hover over a store in the exec matrix and see when its customers buy
- A column chart that **drills down** from fiscal year to quarter to month, plus the one button that confuses everybody

**Skills:** drill-through fields · keep all filters · back buttons · Top N filters · edit interactions · tooltip pages · drill-down modes · dynamic titles

## Part A · The Store Detail page (20 min)

A **drill-through** page is a detail page that readers reach by right-clicking a data point elsewhere. It opens filtered to whatever they clicked.

- [ ] Add a page (the **+** after the page tabs) named **Store Detail**.
- [ ] Click an empty part of the canvas so nothing is selected. In the **Visualizations** pane, find the **Drill through** section and drag `Stores[StoreName]` into **Add drill-through fields here**.
- [ ] Leave **Keep all filters** on. Desktop adds a **back button** (an arrow) in the top-left corner. Leave it there.

!!! why "Keep all filters"
    With it on, every filter on the visual you drill *from* comes along: both slicers, even the region row in a matrix. Turn it off and only the store comes through, so the detail page shows *all years* for that store. On means "the same question, about this store", which is what readers expect.

- [ ] Create a title measure, then show it in a text box (**+ Value**) across the top:

```dax
Store Detail Title =
VAR store = SELECTEDVALUE ( Stores[StoreName], "Several stores" )
VAR fy = SELECTEDVALUE ( 'Date'[Fiscal Year], "all years" )
RETURN
    store & " · " & fy
```

- [ ] Add a **Card** with six values: `Net Sales`, `Orders`, `Avg Ticket`, `Gross Margin %`, `Iced Share`, `Mobile Share`.
- [ ] Add a **Clustered bar chart**: Y-axis `Products[ProductName]`, X-axis `Net Sales`.
- [ ] Keep only the top five. In the **Filters** pane, under **Filters on this visual**, expand *ProductName* and choose **Filter type: Top N** → **Show items: Top 5** → **By value:** `Net Sales` → **Apply filter**. Title the chart **Top 5 products**.
- [ ] Add a **Clustered column chart**: X-axis `Sales[Order Hour]`, Y-axis `Net Sales`. Title it **When customers buy**.

??? hint "The hour axis shows 0, 5, 10, 15, 20 and the bars are thin"
    `Order Hour` is a number, so Desktop treats the axis as continuous. In **Format → X-axis**, set **Type** to **Categorical** to get one labelled bar per hour.

- [ ] Go back to **Exec Overview** and check the Fiscal Year slicer says FY2026. In the matrix, right-click **Capitol Hill** → **Drill through** → **Store Detail**. You land on Store Detail, filtered to Capitol Hill.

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

    **Ctrl+click** the back button (a plain click only selects it in Desktop), then drill through on **South Congress**. Its Iced Share is **{{ans:d4_s08_iced}}**, almost double Capitol Hill's. Austin is hot, and Lab 4.3 proves that's no coincidence.

??? question "Drill through on Bean Club Online. Why is Iced Share blank, and is that a bug?"
    Not a bug. The online store sells only whole beans and merchandise (its top product is {{ans:d4_s14_top_product}}), so there are no hot or iced drinks to divide. `DIVIDE` returns BLANK when the denominator is blank. A blank card is honest here: 0% would claim the store sells hot drinks and no iced ones.

## Part B · Make the two charts talk (5 min)

- [ ] On Store Detail (still drilled to Capitol Hill), click the **Latte** bar in *Top 5 products*. The hourly chart **highlights**: the dark part of each column is lattes, and the faded part is everything else.
- [ ] Select the bar chart, then **Format → Edit interactions** on the ribbon. Three small icons appear above the hourly chart: *Filter*, *Highlight* and *None*.
- [ ] Click **Filter**, then click Latte again. Each column now shows lattes only.
- [ ] Decide which is more useful here and leave it that way. Click **Edit interactions** again to leave edit mode.

!!! tip "Highlight shows share; filter shows shape"
    *Highlight* answers "what part of each hour is lattes?". *Filter* answers "what does the latte day look like?" Neither is right in general. Pick the one that matches the question, and keep it consistent across the report.

## Part C · A report-page tooltip (20 min)

A **report-page tooltip** is a small, usually hidden page that pops up in place of the standard tooltip when the reader hovers. It's filtered to whatever is under the mouse.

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

- [ ] On the small tooltip canvas, add a column chart of `Net Sales` by `Sales[Order Hour]` (categorical axis, no title, small fonts).
- [ ] Add a card with `Peak Hour` and `Morning Share` next to it.
- [ ] Hide the page from readers: right-click its tab → **Hide page**. Tooltip pages still work when hidden.
- [ ] Back on **Exec Overview**, select the matrix. In **Format → General → Tooltips**, set **Type** to *Report page* and **Page** to *Hourly rhythm*.
- [ ] Hover over different stores in the matrix. Your mini page appears beside the mouse.

!!! check "Checkpoint C · hover and read (FY2026)"
    | Hover over… | Peak hour | Morning Share (before 11am) |
    |---|---|---|
    | The **Total** row (whole company) | {{ans:d4_peak_hour}} | {{ans:d4_morning_share}} |
    | Capitol Hill | {{ans:d4_s01_peak}} | {{ans:d4_s01_morning}} |
    | The Loop Kiosk | {{ans:d4_s12_peak}} | {{ans:d4_s12_morning}} |
    | Bean Club Online | *(meaningless, see below)* | {{ans:d4_s14_morning}} |

    Across the company the {{ans:d4_peak_hour}} hour alone is {{ans:d4_peak_hour_share}} of sales, and 7 to 9am together is {{ans:d4_seven_eight_share}}.

??? question "Why is the online store's peak hour meaningless?"
    Its column chart is flat. Web orders arrive around the clock, so whichever hour wins is noise. The giveaway is its Morning Share of {{ans:d4_s14_morning}}: spread sales evenly over 24 hours and the 11 hours before 11am would hold {{ans:d4_uniform_morning}}. The kiosk is the opposite. At {{ans:d4_s12_morning}} before 11am it was a commuter stop, which may be why it didn't survive once office attendance changed. You saw all that without a click.

??? hint "The tooltip shows the default list, not my page"
    Check all three settings: the page has **Allow use as tooltip** on, the matrix's tooltip **Type** is *Report page*, and **Page** names your page. If it shows the whole company for every row, the tooltip page has a page filter or a slicer on it. Remove it.

## Part D · Drill down through a fiscal year (10 min)

**Drill-down** moves through a hierarchy inside one visual. The visual header has three look-alike arrows for it, and one misleads.

- [ ] Add a page called **Explore**, with no slicers on it.
- [ ] Add a **Clustered column chart** with Y-axis `Net Sales`.
- [ ] Drag the **Fiscal** hierarchy from Lab 2.1 onto the X-axis, then remove its `Date` level. The path is now `Fiscal Year` › `Fiscal Quarter` › `Year Month`. (No hierarchy? Drag those three fields in that order; they form a drill path too.) You see one column per fiscal year.
- [ ] Turn on **drill mode** with the single down arrow (↓) in the visual header, then click the **FY2026** column. You drop to its four quarters.
- [ ] Click **drill up** (↑). Now try the double arrow, **Go to the next level** (⇊).

!!! pitfall "⇊ adds up across years"
    *Go to the next level* shows FQ1, FQ2, FQ3 and FQ4, each **summed across every fiscal year**: FQ1 is July–September of 2024 *and* 2025 together. That's rarely what anyone wants, and the chart gives no hint. **Expand all down one level** (⑂, the forked arrow) keeps the parent: FY2025 FQ1, FY2025 FQ2, and so on. Use drill mode (↓) or ⑂, and treat ⇊ with suspicion.

- [ ] Drill back up to the top, then use ⑂. FY2024 has only FQ3 and FQ4, because the data starts in January 2024.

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
    - Drill-through works from any visual with `StoreName` in it. Show it from a bar chart on another page.

## Stretch goals

1. **A drill-through button.** Add a button on Exec Overview with **Action → Type: Drill through**, **Destination: Store Detail**. It's disabled until a store is selected in the matrix. Set the disabled tooltip text to tell readers what to do.
2. **Tooltip on the line chart.** Point the line chart's tooltip at Hourly rhythm too. Hover December 2025: does the peak hour change in the holiday month?
3. **Cross-report drill-through.** Read about letting other reports in the workspace drill into this page (**Report settings → Cross-report drill-through**). When would that beat copying the page into every report?

## What just happened

- **Drill-through gave every store a page of its own.** One page serves every visual with a store in it, and *Keep all filters* carries the reader's question along.
- **Edit interactions changed what a click means.** Highlight shows share; filter shows shape. Pick per pair of visuals, on purpose.
- **A report-page tooltip put 300-second detail behind a hover.** It showed the commuter kiosk and the round-the-clock web shop without adding a visual to the exec page.
- **Drill-down has three look-alike buttons.** ⇊ adds up across parents with no warning, so prefer ↓ or ⑂.

**Next:** [Lab 4.3 · The heat check](lab-4-3.html) lets readers change the question themselves, with bookmarks and field parameters.
