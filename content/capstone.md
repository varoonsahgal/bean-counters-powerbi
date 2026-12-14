---
title: "Capstone · FY26 Year in Review"
nav: "Capstone: FY26 review"
tag: "★"
kicker: "Day 5 · Capstone"
subtitle: "The books on FY26 are closed and the board meets next week. Build a three-page story of the year from your model, check every number, and present it in five minutes."
duration: 1 h 25 min build + 5-min presentation
level: Capstone
tools: Everything from the week
mac: Build in your Windows VM; the board questions and answers can be prepared anywhere
service: Optional (publish, or hand in the paper distribution plan from Lab 5.2)
lab: true
---

!!! story "The brief"
    *"FY26 is closed. I don't want forty charts. I want to walk into the board meeting knowing how we did, where the growth really came from, what closing the Loop kiosk cost us, whether North Loop is working, and whether we can trust our own budget. Give me something I can click through in five minutes, and that each region manager can open afterwards and see their own patch."*
    — CEO, Bean Counter Coffee Co.

!!! before "Before you start"
    - **Open** `BeanCounter_Day5.pbix`, the full-history file from Lab 5.1, and save it as `FY26 Year in Review.pbix`.
    - **You need** the Day 3 measures, the Day 4 theme and pages, and the `Region Manager` role from Lab 5.1.
    - **Behind?** Missing measures? Run [`day3-measures.dax`](downloads/day3-measures.dax) in DAX query view and click **Update model with changes**. Only have the Lab 5.3 file? It loads just May–June 2026 in Desktop. Set `RangeStart` back to 1 January 2024 and **Close & Apply** to get all thirty months. Theme missing? Import [`bean-counter-theme.json`](downloads/bean-counter-theme.json).
    - **Service** Optional. Publish an app (the Lab 5.2 service track), or hand in the Lab 5.2 paper plan instead.

## The deliverable

A Power BI report called **FY26 Year in Review**, built on *your* week's model, with:

1. **Three pages**, each answering one question:
    - **The year**: how FY26 went against FY25 and against budget, company-wide.
    - **The regions**: where growth came from, including the store openings and the closure.
    - **The plan**: budget accuracy, and the budget-hygiene problem you'll find.
2. A model that follows the [Day 2 model hygiene](day2.html#model-hygiene) rules, with **at least 10 measures** in `_Measures`, all formatted and in display folders.
3. **Dynamic RLS** from Lab 5.1, so each region manager sees only their region.
4. A **distribution plan**: either published to a workspace and app (Lab 5.2 service track), or the Lab 5.2 paper worksheet completed for this report.
5. A **five-minute presentation** (see [Presentation format](#presentation-format)).

## Requirements checklist

- [ ] Model: star schema, `Date` marked as the date table, auto date/time off, keys hidden, `Month` sorted by `Month Number`
- [ ] Measures: at least 10, including `Net Sales`, `Net Sales PY`, `Net Sales YoY %`, `Budget Amount`, `Budget Var %`, `Iced Share` and one ranking or `SWITCH` measure
- [ ] Every number on a page is a **measure**, never an implicit sum of a column
- [ ] Page 1 *The year*: KPI cards (Net Sales, YoY %, Budget Var %, Gross Margin %), a monthly trend against prior year, a title that states the finding
- [ ] Page 2 *The regions*: region and store comparison, with drill-through to a store page or a report-page tooltip
- [ ] Page 3 *The plan*: budget against actual by region and month, with the budget-hygiene finding called out
- [ ] Theme applied, alt text on every visual, tab order set, nothing that relies on colour alone
- [ ] RLS tested with **View as** for at least two managers (screenshot or demo)
- [ ] Distribution: published app, or completed paper plan
- [ ] Performance Analyzer run on each page, with no visual slower than you can explain

## Timebox

The in-class build is 1 h 25 min. A full-day version, for a sixth day or a take-home assessment, is in the second tab.

=== "In class (Day 5 afternoon)"

    | Time | Do | Checkpoint |
    |---|---|---|
    | 14:40 | Read the brief and the board questions. Sketch three pages on paper. | Sketch approved by a neighbour |
    | 14:50 | Measures: add the ones you're missing, then check them against the answers below | Your FY26 Net Sales and YoY match |
    | 15:15 | Build page 1 and page 3, reusing your Day 4 visuals | Two pages with finding-style titles |
    | 15:40 | Build page 2, test RLS as two managers, run Performance Analyzer | **Pencils down at 16:00** |
    | 16:00 | Save and pick your one-sentence headline | |
    | 16:05 | Presentations, five minutes each | |

=== "Full-day version (09:00 – 15:30)"

    For a sixth day, a follow-up workshop, or a take-home assessment.

    | Time | Do | Checkpoint |
    |---|---|---|
    | 09:00 | Brief, questions, paper sketch of three pages | **CP1 09:30**: sketch reviewed with the instructor |
    | 09:30 | Model check: Day 2 rules, Date table, relationships, RLS | **CP2 10:30**: model passes the requirements checklist's first line |
    | 10:30 | Measures, verified against the board-question answers | **CP3 11:45**: at least 10 measures, numbers match |
    | 11:45 | Lunch | |
    | 12:30 | Pages 1–3, theme, drill-through and tooltips | **CP4 14:00**: three pages, peer feedback swap |
    | 14:00 | Polish: accessibility, Performance Analyzer, RLS test, publish or paper plan | **CP5 14:45**: hand in |
    | 14:45 | Presentations, five minutes each, plus feedback | 15:30 close |

## Questions the board will ask

Answer each from your model *before* opening the answer. If your number differs, the difference is your best clue: a filter you forgot, a relationship pointing the wrong way, or a definition you chose differently. Say which definition you used. Still stuck? Work through [My numbers don't match the checkpoint](troubleshooting.html#checkpoint-mismatch).

??? hint "Measures you may still need"
    ```dax
    Net Sales FY26 = CALCULATE ( [Net Sales], 'Date'[Fiscal Year] = "FY2026" )

    S12 Same Months Last Year =
    CALCULATE (
        [Net Sales],
        Stores[StoreID] = "S12",
        DATESBETWEEN ( 'Date'[Date], DATE ( 2024, 11, 1 ), DATE ( 2025, 6, 30 ) )
    )

    Budget Without Sales =
    SUMX (
        FILTER (
            SUMMARIZE ( Budget, Stores[StoreID], 'Date'[Month Start] ),
            ISBLANK ( [Net Sales] )
        ),
        [Budget Amount]
    )
    ```
    `Budget Without Sales` returns budget that sits in a store and month with no sales at all. It groups by the **dimension** columns (`Stores[StoreID]`, `'Date'[Month Start]`), not by `Budget`'s own columns, because only dimension filters reach `Sales`. Grouping by `Budget[StoreID]` would compare every budget row against total company sales. Put it in a matrix by store and month and see what lights up.

### 1. How did FY26 go?

??? answer "Answer"
    FY26 Net Sales were **{{ans:cap_net_fy26}}**, up **{{ans:cap_yoy_fy26}}** on FY25 ({{ans:cap_net_fy25}}).

    Part of that growth is new cafés, so the board will ask about **like-for-like** growth. Count only the {{ans:cap_lfl_stores}} stores that traded through the whole of both years. That leaves out Deep Ellum (opened September 2024), the Loop Kiosk (closed) and North Loop (opened April 2025). Like-for-like growth is **{{ans:cap_lfl_yoy}}**. It's the same rule as the `LFL Net Sales` measure from Lab 3.2, so that measure's FY2026 vs FY2025 change gives you this number directly.

### 2. Which region grew fastest, and which slowest?

??? answer "Answer"
    | Region | FY25 | FY26 | YoY |
    |---|---|---|---|
    | Northwest | {{ans:cap_net25_northwest}} | {{ans:d5_net_northwest}} | {{ans:cap_yoy_northwest}} |
    | Mountain | {{ans:cap_net25_mountain}} | {{ans:d5_net_mountain}} | {{ans:cap_yoy_mountain}} |
    | South | {{ans:cap_net25_south}} | {{ans:d5_net_south}} | {{ans:cap_yoy_south}} |
    | Midwest | {{ans:cap_net25_midwest}} | {{ans:d5_net_midwest}} | {{ans:cap_yoy_midwest}} |
    | Online | {{ans:cap_net25_online}} | {{ans:d5_net_online}} | {{ans:cap_yoy_online}} |

    **Fastest: {{ans:cap_region_best}} ({{ans:cap_region_best_yoy}}). Slowest: {{ans:cap_region_worst}} ({{ans:cap_region_worst_yoy}}).** But don't stop at the ranking:

    - The Midwest's growth is almost all **North Loop**, which sold {{ans:cap_s13_fy26}} in FY26 against {{ans:cap_s13_fy25}} in its first quarter of trading in FY25. Meanwhile the kiosk closed. The one Midwest café that traded through both years, Wicker Park, grew **{{ans:cap_midwest_lfl_yoy}}**, below the company's like-for-like rate.
    - The Northwest is "slowest" but still the biggest region, with {{ans:d5_share_northwest}} of FY26 sales.

    A good page 2 shows *both*: the growth rate, and what drove it.

### 3. What did closing the Loop kiosk cost us?

??? answer "Answer"
    The kiosk closed on **{{ans:cap_s12_close_date}}**. Its last month, {{ans:cap_s12_last_month}}, brought in {{ans:cap_s12_last_month_net}}. Its sales fell from {{ans:cap_s12_fy25}} in FY25 to {{ans:cap_s12_fy26}} in FY26.

    The fairest measure of what FY26 lost is what the kiosk sold in the **same months a year earlier** (November 2024 to June 2025): **{{ans:cap_s12_lost}}**. Some of those customers may now buy at Wicker Park or North Loop. That's a good stretch question for the loyalty data (see the stretch goals).

### 4. Is North Loop working?

??? answer "Answer"
    North Loop opened on **{{ans:cap_s13_open}}**, so May 2025 is its first full month. It averaged **{{ans:cap_s13_first3}}** a month over its first three full months (May–July 2025) and **{{ans:cap_s13_last3}}** a month in April–June 2026, a ramp of **{{ans:cap_s13_ramp}}**.

    For context, established neighbourhood cafés (open since before July 2024) averaged **{{ans:cap_neigh_avg_month}}** a month in that same April–June 2026 quarter. North Loop is close to a mature café after about a year. That's a "yes, it's working" with evidence.

### 5. Did we hit budget?

??? answer "Answer"
    No region did. The company finished **{{ans:cap_bunder_fy26}} under** the FY26 budget of {{ans:cap_bud_fy26}} ({{ans:cap_bvarpct_fy26}}).

    | Region | Budget | Under by | Budget Var % |
    |---|---|---|---|
    | Northwest | {{ans:cap_bud_northwest}} | {{ans:cap_bunder_northwest}} | {{ans:cap_bvarpct_northwest}} |
    | Mountain | {{ans:cap_bud_mountain}} | {{ans:cap_bunder_mountain}} | {{ans:cap_bvarpct_mountain}} |
    | South | {{ans:cap_bud_south}} | {{ans:cap_bunder_south}} | {{ans:cap_bvarpct_south}} |
    | Midwest | {{ans:cap_bud_midwest}} | {{ans:cap_bunder_midwest}} | {{ans:cap_bvarpct_midwest}} |
    | Online | {{ans:cap_bud_online}} | {{ans:cap_bunder_online}} | {{ans:cap_bvarpct_online}} |

    The Midwest looks worst, which leads straight to question 9.

### 6. When does iced coffee take over?

??? answer "Answer"
    Across FY26, iced drinks were **{{ans:cap_iced_fy26}}** of hot-plus-iced drink sales. The peak was **{{ans:cap_iced_peak_month}}** at **{{ans:cap_iced_peak}}**. Iced outsold hot in {{ans:cap_iced_over_half_n}} months ({{ans:cap_iced_over_half_months}}). The low was **{{ans:cap_iced_low_month}}** at {{ans:cap_iced_low}}.

    Pair this with `Avg High Temp` (Day 3) or the Day 4 heat-check scatter. The board will remember a chart that shows temperature driving the menu mix, which matters for stock, staffing and summer promotions.

### 7. Are our top loyalty tiers our top customers?

??? answer "Answer"
    Loyalty members drove **{{ans:cap_member_share_fy26}}** of FY26 sales ({{ans:cap_member_sales_fy26}}). Gold and Reserve members make up {{ans:cap_goldres_members_pct}} of the membership and brought in **{{ans:cap_goldres_share}}** of member sales, which is slightly *less* than their share of heads.

    Per member who bought in FY26, spend was {{ans:cap_spend_bean}} for Bean, {{ans:cap_spend_gold}} for Gold and **{{ans:cap_spend_reserve}}** for Reserve. **Tier doesn't track spend.** That's a real finding: the tiers may reward tenure or sign-up offers rather than value, and the loyalty programme deserves a review. It's the kind of insight a board remembers.

### 8. How big is online?

??? answer "Answer"
    Bean Club Online (the `Online` channel, which is store S14) brought in **{{ans:cap_online_net_fy26}}**, or **{{ans:cap_online_share_fy26}}** of FY26 Net Sales. The bigger digital story is **Mobile Order**, at {{ans:cap_mobile_share_fy26}} of FY26 sales, collected in the cafés.

### 9. Can we trust the budget?

??? answer "Answer: the budget-hygiene finding"
    Not entirely. Finance budgeted the Loop Kiosk for **{{ans:cap_s12_phantom_months}} months after it closed** (November and December 2025): **{{ans:cap_s12_phantom_budget}}** of budget with no possible sales behind it. That makes the Midwest look {{ans:cap_bvarpct_midwest}} against budget. Remove the phantom budget and it's **{{ans:cap_bvarpct_midwest_ex}}**, in line with the other regions.

    The recommendation writes itself: tie the budget process to the store master data (open and close dates), and add a `Budget Without Sales` check to the monthly pack. The `Budget Without Sales` measure in the hint above finds this in seconds.

## Rubric

Score yourself before you present. Each area lists what full marks look like; take off points for each item you can't show.

| Area | What earns full marks | Score |
|---|---|---|
| **Model** | Clean star schema; correct cardinality and direction; marked date table; inactive ship-date relationship used through `USERELATIONSHIP`; keys hidden; tidy names | ___ / 20 |
| **Measures** | 10 or more explicit, formatted measures in display folders; time intelligence correct; budget measure guarded against meaningless levels | ___ / 20 |
| **Accuracy** | Board-question numbers match the answer key, or differ only because of a stated, sensible definition | ___ / 15 |
| **Report design** | Three focused pages; finding-style titles; consistent theme; drill-through or tooltip; nothing decorative that doesn't inform | ___ / 20 |
| **Accessibility & performance** | Alt text, tab order, contrast, no colour-only meaning; Performance Analyzer run and explained | ___ / 5 |
| **Security & distribution** | Dynamic RLS tested for two managers; email not exposed; app or paper plan with audiences and roles used correctly | ___ / 10 |
| **Presentation** | Under five minutes; leads with the answer; one memorable finding; handles a question with the model live | ___ / 10 |
| **Total** | | **___ / 100** |

!!! mac "Marking on a Mac"
    Instructors can check a submitted `.pbix` without Windows. `.venv/bin/python tools/inspect_pbix.py student.pbix --rubric` lists the tables, relationships, measures and column cardinalities, and flags gaps against the course's expected model: a missing date table, a bidirectional relationship, fewer than 10 measures, and so on. It reads the file only. The visuals still need a human eye.

## Presentation format

Five minutes, strictly. Use the report itself, not slides.

1. **The headline (30 s).** One sentence, for example: "FY26 sales were up {{ans:cap_yoy_fy26}}, and {{ans:cap_lfl_yoy}} like-for-like. New cafés did the rest."
2. **The year and the regions (2 min).** Click through pages 1 and 2. Show one drill-through.
3. **The finding (1 min).** Page 3, or the loyalty-tier insight: something the CEO didn't know.
4. **Security (30 s).** **View as** one region manager. Show that their numbers add up to their region only.
5. **Questions (1 min).** Answer from the model, live.

??? instructor "Running the presentations"
    Keep time visibly, with a phone timer on the projector. Ask every presenter the same follow-up so the room can compare: *"How do you know that number is right?"* The best answers point to a reconciliation (to the checkpoint totals, to the budget file, to a second measure written another way). That habit is the course's real outcome. With large groups, run presentations in two parallel rooms or have pairs present.

## Stretch goals

1. **Where did the kiosk's customers go?** Find members who bought at S12 in FY25. Where did they buy in FY26, if anywhere? (A calculated table, or a measure with `TREATAS` over their `MemberID` values.)
2. **Forecast FY27.** Use the line chart's **Analytics** pane forecast on monthly Net Sales. Is it believable, given North Loop's ramp and the kiosk closure?
3. **The one-page version.** Build a mobile layout of page 1 for executives reading on their phones.
4. **Ship it properly.** Save as PBIP, commit to Git, and write a short `README.md` in the repo that explains each measure's business definition.

## Last call

That's the week. You started with thirty months of messy exports and finished with a secured, versioned model and a story a board can act on. For ways to keep the skills sharp, see [what to take home](day5.html#wrap-what-to-take-home). The [DAX reference](ref-dax.html) and [troubleshooting guide](troubleshooting.html) stay online after the course.
