---
title: "Lab 4.3 · The heat check"
nav: The heat check
tag: "4.3"
kicker: "Day 4 · Lab 3 of 4"
subtitle: "Marketing wants a one-click hot/iced switch, Finance wants one chart in four metrics, and the menu team has a hunch about the weather. Bookmarks, field parameters and a scatter chart answer all three."
duration: 60 min
level: Core
tools: Power BI Desktop · Report view · DAX query view
mac: Windows VM, or edit the report and model in the browser (work account)
lab: true
---

!!! story "The ticket"
    *"Every spring we argue about when to push the iced menu. Austin says March, Seattle says June. Can the data settle it? And while you're at it, can I flip the menu chart between hot and iced without asking you for a new page?"*
    — Head of Menu & Marketing

!!! before "Before you start"
    - **Open** `BeanCounter_Day4.pbix` from Lab 4.2.
    - **You need** `Iced Sales`, `Hot Sales` and `Iced Share` (Lab 3.2) and `Avg High Temp` (Lab 3.3). This lab builds two new pages, so it doesn't depend on the Lab 4.1 or 4.2 pages.
    - **Behind?** Missing measures: run [`day3-measures.dax`](downloads/day3-measures.dax) in DAX query view and click **Update model with changes**. The Top N filter used in Part A is explained step by step in [Lab 4.2, Part A](lab-4-2.html#part-a-the-store-detail-page-20-min).

## What you'll build

A **Menu Board** page and a **Heat Check** page:

- a **bookmark toggle** that flips a Top 5 products chart between hot and iced drinks
- a **metric switcher** and a **breakdown switcher** that let one bar chart answer sixteen questions (four metrics × four breakdowns)
- a **scatter chart** of average high temperature against Iced Share for every city and month, with a trend line
- two **DAX queries** that put numbers on what the scatter shows: a correlation, and Iced Share by temperature band

**Skills:** bookmarks (data vs display, groups) · bookmark navigator · field parameters · `NAMEOF` · scatter charts · the Analytics pane · DAX query view as an analysis tool

## Part A · A hot/iced toggle with bookmarks (15 min)

A **bookmark** saves the current state of a page (its filters, what's visible, sort order) so that a click can bring that state back.

- [ ] Add a page called **Menu Board**. In the **Filters** pane, drag `Date[Fiscal Year]` into **Filters on this page** and tick **FY2026**.
- [ ] Add a **Clustered bar chart**: Y-axis `Products[ProductName]`, X-axis `Net Sales`.
- [ ] Give it a Top N filter on ProductName (**Top 5 by Net Sales**), as in Lab 4.2.
- [ ] Drag `Products[Temperature]` into the visual's filters and tick **Hot** only. The chart now shows the top five hot drinks.
- [ ] **View → Bookmarks** opens the Bookmarks pane. Click **Add**, then double-click the new bookmark and rename it **Hot drinks**.
- [ ] Change the visual's Temperature filter to **Iced** only. **Add** another bookmark and call it **Iced drinks**.
- [ ] **Ctrl+click** both bookmarks, then **…** → **Group**. Rename the group **Temperature**.
- [ ] **Insert → Buttons → Navigator → Bookmark navigator**. In its format settings, under **Bookmarks**, set **Bookmark group** to *Temperature*. Two buttons appear, one per bookmark.
- [ ] **Ctrl+click** each button in turn (in Desktop, a plain click selects the button instead of pressing it). The chart flips between hot and iced.

!!! check "Checkpoint A · the menu board (FY2026)"
    | Bookmark | Top product | Net Sales |
    |---|---|---|
    | Hot drinks | {{ans:d4_top_hot_product}} | {{ans:d4_top_hot_product_net}} |
    | Iced drinks | {{ans:d4_top_iced_product}} | {{ans:d4_top_iced_product_net}} |

??? why "What does a bookmark actually remember?"
    Click **…** on a bookmark to see its options:

    - **Data** captures filters, slicers, sort order and drill state.
    - **Display** captures what's visible, plus spotlight and focus mode.
    - **Current page** decides whether clicking it navigates to its page.
    - **All visuals / Selected visuals** limits which visuals it touches.

    A toggle that should change *only* one chart wants **Selected visuals**. Otherwise a bookmark also resets every slicer on the page to how it was when you saved it, and readers think their slicer is broken.

??? hint "My bookmarks undo the Fiscal Year filter"
    That's the *Data* option capturing all filters. You can leave it: the page filter is identical in both bookmarks, so nothing visibly changes. Or select the bar chart and update each bookmark with **Selected visuals** ticked, so only that chart's state is captured.

## Part B · One chart, sixteen questions (20 min)

A **field parameter** is a small table listing fields or measures. A slicer on it lets the reader swap which one a visual shows.

- [ ] **Modeling → New parameter → Fields**.
    - **Name:** `Metric`
    - Add, in this order: `Net Sales`, `Orders`, `Avg Ticket`, `Gross Margin %`
    - Leave **Add slicer to this page** ticked → **Create**
- [ ] A new table called `Metric` appears in the Data pane, and a slicer appears on the page. Click the table and look at its DAX in the formula bar:

```dax
Metric = {
    ( "Net Sales", NAMEOF ( '_Measures'[Net Sales] ), 0 ),
    ( "Orders", NAMEOF ( '_Measures'[Orders] ), 1 ),
    ( "Avg Ticket", NAMEOF ( '_Measures'[Avg Ticket] ), 2 ),
    ( "Gross Margin %", NAMEOF ( '_Measures'[Gross Margin %] ), 3 )
}
```

Each row is a display name, the field it stands for, and a sort order. You can edit this DAX directly to rename an option or add one.

- [ ] Do the same for a second parameter called `Breakdown`, with fields `Stores[Region]`, `Stores[StoreName]`, `Products[Category]` and `Sales[Channel]`.

```dax
Breakdown = {
    ( "Region", NAMEOF ( Stores[Region] ), 0 ),
    ( "Store", NAMEOF ( Stores[StoreName] ), 1 ),
    ( "Category", NAMEOF ( Products[Category] ), 2 ),
    ( "Channel", NAMEOF ( Sales[Channel] ), 3 )
}
```

- [ ] Add a **Clustered bar chart**: Y-axis the `Breakdown` field, X-axis the `Metric` field.
- [ ] Set both parameter slicers to **Single select** (**Format → Slicer settings → Selection**). Four measures in four different units on one axis is exactly what you're avoiding.
- [ ] Turn the slicers into **button slicers** or tidy dropdowns, and put them above the chart.
- [ ] Sort the chart by the metric, descending (**…** in the visual header → **Sort axis**). Click through a few combinations: the bars, axis title and number format all follow the slicers.

!!! check "Checkpoint B · the switchboard (FY2026)"
    | Metric | Breakdown | Read off the chart |
    |---|---|---|
    | Avg Ticket | Channel | Online {{ans:d4_ticket_online}} · In-Store {{ans:d4_ticket_instore}} · Mobile Order {{ans:d4_ticket_mobile}} |
    | Gross Margin % | Category | Highest: {{ans:d4_gm_top_cat}} {{ans:d4_gm_top}} · Lowest: {{ans:d4_gm_low_cat}} {{ans:d4_gm_low}} |
    | Net Sales | Region | Same totals as the Exec Overview matrix |

??? question "Online's average ticket is three times the café's. Is online the better channel?"
    It's a different business. Online sells bags of beans and merchandise; cafés sell a latte and a croissant. Comparing tickets across channels compares baskets, not performance. That's a good reason to keep **Channel** as a slicer on most pages, so nobody compares the two by accident.

!!! tip "The axis title follows the metric"
    The X-axis title and number format change with the slicer: dollars, a count, dollars and cents, a percentage. That's the big advantage over a hand-built bookmark per metric: a field parameter carries each measure's own formatting with it.

## Part C · The heat check (15 min)

- [ ] Add a page called **Heat Check**. Don't filter the fiscal year on this page: you want all 30 months.
- [ ] Add a **Scatter chart**:

    | Well | Field |
    |---|---|
    | Values *(older versions: Details)* | `Date[Year Month]` |
    | X Axis | `Avg High Temp` |
    | Y Axis | `Iced Share` |
    | Legend | `Stores[City]` |

- [ ] In the Filters pane, drag `Iced Share` into this visual's filters and set **is not blank**. That removes months before a city had a café. Hundreds of dots remain, one per city per month.
- [ ] Open the **Analytics** pane (the magnifying-glass icon in the Visualizations pane) → **Trend line → On**. Leave **Combine series** on for one line across all cities.
- [ ] Title the chart with its finding: **The hotter the month, the bigger the iced share**.

!!! check "Checkpoint C · read the scatter"
    | Question | Answer |
    |---|---|
    | Number of points (city × month) | {{ans:d4_heat_points}} |
    | Number of cities | {{ans:d4_heat_cities}} |
    | Top-right point | {{ans:d4_heat_top}}: {{ans:d4_heat_top_share}} iced at an average high of {{ans:d4_heat_top_temp}}°F |
    | Bottom-left point | {{ans:d4_heat_bottom}}: {{ans:d4_heat_bottom_share}} iced at {{ans:d4_heat_bottom_temp}}°F |
    | City with the highest Iced Share overall | {{ans:d4_city_top_iced}} · {{ans:d4_city_top_iced_share}} |
    | City with the lowest | {{ans:d4_city_low_iced}} · {{ans:d4_city_low_iced_share}} |

??? hint "I get one dot per city, not hundreds"
    `Year Month` must be in **Values** (the well that decides what one dot is). With only City in Legend, each city is a single point averaged over all months.

??? hint "Avg High Temp is the same for every city"
    The measure must move the city filter onto the Weather table, because `Weather` isn't related to `Stores` (Day 2). Check that your Lab 3.3 measure uses `TREATAS ( VALUES ( Stores[City] ), Weather[City] )` inside `CALCULATE`.

## Part D · Put a number on it (10 min)

A chart convinces people. A number settles the argument. Switch to **DAX query view**.

- [ ] Run this query. It builds the same points as the scatter, then computes the slope of the trend line and the **correlation**, Pearson r (1 is a perfect upward line, 0 is no relationship):

```dax
EVALUATE
VAR Pts =
    FILTER (
        SUMMARIZECOLUMNS (
            Stores[City],
            'Date'[Year Month],
            "Hi", [Avg High Temp],
            "Share", [Iced Share]
        ),
        NOT ISBLANK ( [Hi] ) && NOT ISBLANK ( [Share] )
    )
VAR mx = AVERAGEX ( Pts, [Hi] )
VAR my = AVERAGEX ( Pts, [Share] )
VAR sxy = SUMX ( Pts, ( [Hi] - mx ) * ( [Share] - my ) )
VAR sxx = SUMX ( Pts, ( [Hi] - mx ) ^ 2 )
VAR syy = SUMX ( Pts, ( [Share] - my ) ^ 2 )
RETURN
    ROW (
        "Points", COUNTROWS ( Pts ),
        "Pearson r", DIVIDE ( sxy, SQRT ( sxx * syy ) ),
        "Points of iced share per °F", 100 * DIVIDE ( sxy, sxx )
    )
```

- [ ] Then run this one. It goes down to **city × day**, labels each day by its high temperature, and adds up iced and hot sales per band:

```dax
EVALUATE
VAR CityDays =
    FILTER (
        SUMMARIZECOLUMNS (
            Stores[City],
            'Date'[Date],
            "Hi", [Avg High Temp],
            "Iced", [Iced Sales],
            "Hot", [Hot Sales]
        ),
        NOT ISBLANK ( [Hi] ) && [Iced] + [Hot] > 0
    )
VAR Banded =
    ADDCOLUMNS (
        CityDays,
        "Band",
            SWITCH (
                TRUE (),
                [Hi] < 50, "1 · under 50°F",
                [Hi] < 65, "2 · 50–64°F",
                [Hi] < 80, "3 · 65–79°F",
                "4 · 80°F and up"
            )
    )
VAR Grouped =
    GROUPBY (
        Banded,
        [Band],
        "City-days", COUNTX ( CURRENTGROUP (), [Hi] ),
        "IcedSum", SUMX ( CURRENTGROUP (), [Iced] ),
        "DrinkSum", SUMX ( CURRENTGROUP (), [Iced] + [Hot] )
    )
RETURN
    SELECTCOLUMNS (
        Grouped,
        "Band", [Band],
        "City-days", [City-days],
        "Iced Share", DIVIDE ( [IcedSum], [DrinkSum] )
    )
ORDER BY [Band]
```

!!! check "Checkpoint D · the verdict"
    | Result | Value |
    |---|---|
    | Points | {{ans:d4_heat_points}} |
    | Pearson r | {{ans:d4_heat_r}} |
    | Points of iced share per °F | {{ans:d4_heat_slope_pts}} (about {{ans:d4_heat_slope_10f}} points per 10°F) |

    | Band | City-days | Iced Share |
    |---|---|---|
    | under 50°F | {{ans:d4_band_lt50_days}} | {{ans:d4_band_lt50}} |
    | 50–64°F | {{ans:d4_band_50_64_days}} | {{ans:d4_band_50_64}} |
    | 65–79°F | {{ans:d4_band_65_79_days}} | {{ans:d4_band_65_79}} |
    | 80°F and up | {{ans:d4_band_80p_days}} | {{ans:d4_band_80p}} |

    On an 80°F day, iced drinks take {{ans:d4_band_ratio}}× the share they take below 50°F. {{ans:d4_citydays_no_weather}} city-days have sales but no weather reading (the gaps you found on Day 1), and the `NOT ISBLANK ( [Hi] )` filter leaves them out.

    *Did Lab 3.3's stretch query give a city-day or two more per band?* That one counted every city-day with any sale. This one also drops days with no hot or iced drink sales (`[Iced] + [Hot] > 0`). The shares are identical.

??? question "So when should the iced menu launch?"
    When the weather turns, not on a date. Iced Share roughly doubles between the 50–64°F band and the 65–79°F band. A rule like "push the iced menu once the 7-day average high passes 65°F" works for Austin in March and Seattle in June, and ends the argument. Correlation isn't causation in general, but here the mechanism isn't in doubt: people want cold drinks when it's hot. The useful part is the threshold.

??? instructor "Why the DAX queries matter"
    The point isn't statistics. It's that DAX query view is an analysis tool, not just a measure tester. Both queries reuse model measures (`Avg High Temp`, `Iced Share`, `Iced Sales`, `Hot Sales`), so they respect the model's logic. Learners who go on to Fabric notebooks will meet the same idea as *semantic link*: using the model's measures from Python. If time is short, run the queries yourself and discuss the result.

## Stretch goals

1. **Play axis.** Move `Date[Year Month]` from Values to the scatter's **Play Axis**, put `Stores[City]` in Values, and press play. Watch the cities warm up and cool down.
2. **Hide the switchers.** Put the Metric and Breakdown slicers in a panel that a button shows and hides (two bookmarks with *Display* only, plus the Selection pane). When does hiding controls help readers, and when does it hide the fact that a filter is on?
3. **A dynamic subtitle.** Write a measure that returns *"Showing: Avg Ticket by Channel"* from `SELECTEDVALUE ( Metric[Metric] )` and `SELECTEDVALUE ( Breakdown[Breakdown] )`. Use it as the chart's subtitle (Format → Title → **fx**).

## What just happened

- **Bookmarks saved page states, and a navigator turned them into a toggle.** *Data*, *Display* and *Selected visuals* decide what a bookmark touches. Getting them wrong is the usual cause of "my slicer reset itself".
- **Field parameters turned one chart into sixteen questions**, each with its measure's own formatting. Behind the dialog is a small DAX table built with `NAMEOF`, which you can edit.
- **A scatter showed the relationship; DAX query view put numbers on it**: r = {{ans:d4_heat_r}}, and Iced Share rising from {{ans:d4_band_lt50}} to {{ans:d4_band_80p}} across temperature bands. The menu team gets a rule, not an argument.

**Next:** [Lab 4.4 · Quality control](lab-4-4.html) times, audits and stress-tests the pages you've built.
