---
title: "Lab 2.4 · Sabotage & swap"
nav: Sabotage & swap
tag: "2.4"
kicker: "Day 2 · Lab 4 of 4"
subtitle: "Every model breaks eventually. Build an instrument panel, hide three faults in a copy of your model, then swap with a partner and diagnose theirs from the symptoms alone."
duration: 45 min
level: Core · pairs
tools: Power BI Desktop · Model view · Power Query
mac: Windows VM (pair with someone who has one), or run the casebook as a paper exercise
lab: true
---

!!! story "The ticket"
    *"The sales report looked fine yesterday. This morning half of it is (Blank), the months are in a strange order, and the member count changes when I pick a store. Nobody admits to touching anything."*
    — every BI team's inbox, eventually

!!! before "Before you start"
    - **Open** `BeanCounter_Day2.pbix`, saved at the end of Lab 2.3.
    - **You need** a partner, plus the star from Labs 2.1 and 2.2: the `Date` table, the `Sales` and `Budget` relationships, and `Line Count`.
    - **Behind?** Finish [Lab 2.1](lab-2-1.html) and [Lab 2.2, Part B](lab-2-2.html#part-b-connect-the-budget-15-min) first. Working alone? Cover every casebook column except *What the instruments showed*, and diagnose each row on paper.
    - **Save as** `BeanCounter_Sabotage.pbix`. Part A does this, and your real file stays untouched.

## What you'll build

- An **instrument panel**: one report page whose numbers you know by heart, so any change jumps out
- Three sabotages, hidden in a copy of your own model
- A diagnosis of your partner's three, and a shared **casebook** linking each symptom to its cause

**Skills:** reading symptoms · relationship properties · sort by column · default summarization · referential integrity · Power Query applied steps · systematic debugging

## How it works

1. Work in pairs. Each of you breaks **your own copy**, then you swap laptops.
2. Pick **three** cards from the menu in Part B. Don't tell your partner which. Cards 1 and 5 can't be combined.
3. Your partner gets **15 minutes** to find and fix all three, using only what the model shows them.
4. Swap back for the debrief: each detective explains what they found, and you open the casebook together.

!!! warning "Copies only"
    Everything in this lab happens in `BeanCounter_Sabotage.pbix`. Your real `BeanCounter_Day2.pbix` stays untouched. Tomorrow starts from it.

## Part A · Build the instrument panel (10 min)

- [ ] **File → Save as** `BeanCounter_Sabotage.pbix`.
- [ ] Add a new report page named `Instruments`, and build these six visuals. Keep them small. They're gauges, not a dashboard.

| # | Visual | Fields |
|---|---|---|
| 1 | Card | `Line Count` |
| 2 | Table | `Date[Year]`, `Line Count` |
| 3 | Table | `Products[Category]`, `Line Count` |
| 4 | Table | `Date[Month]`, `Line Count` (sorted by Month) |
| 5 | Card + slicer | Card: `Members[MemberID]` set to **Count**. Slicer: `Stores[StoreName]` |
| 6 | Table | `Date[Date]`, `BudgetAmount`, with a visual-level filter `Date[Year Month]` = `2025-07` |

!!! check "Checkpoint A · baseline readings"
    | Instrument | Healthy reading |
    |---|---|
    | 1 · Line Count | {{ans:d1_rows_clean}} |
    | 2 · 2024 / 2025 / 2026 | {{ans:d2_lines_2024}} / {{ans:d2_lines_2025}} / {{ans:d2_lines_2026}} |
    | 3 · Categories | five rows, no (Blank) |
    | 4 · First month listed | Jan |
    | 5 · Members, nothing selected | {{ans:d2_members_rows}} |
    | 5 · Members, *Ballard* selected | {{ans:d2_members_rows}} (a store doesn't filter members) |
    | 6 · Rows shown / Total | one row, 2025-07-01 / {{ans:d2_budget_jul25}} |

    Write these on paper. The detective gets the same list.

## Part B · The sabotage menu (10 min)

Pick three cards and apply them. Use **Close & Apply** or **Refresh** where a card changes Power Query, close any dialogs, and leave the file open on the `Instruments` page. Write your three card numbers on paper and turn it over.

??? example "Card 1 · The ship has sailed"
    **Modeling → Manage relationships.** Untick **Active** on `Sales[OrderDate]` → `Date[Date]`, then tick **Active** on `Sales[ShipDate]` → `Date[Date]`. Close.

??? example "Card 2 · Alphabet soup"
    Select `Date[Month]` → **Column tools → Sort by column → Month** (sort it by itself).

??? example "Card 3 · The missing latte"
    **Transform data** → `Products`. Click **fx** to add a step at the end:

    ```m
    = Table.SelectRows(Seasonal, each [ProductName] <> "Latte")
    ```

    (`Seasonal` was the last step in Lab 1.2's solution. Use your own last step's name.) **Close & Apply.**

??? example "Card 4 · Everyone's a regular"
    Open the `Sales[MemberID]` → `Members[MemberID]` relationship and set **Cross-filter direction** to **Both**.

??? example "Card 5 · Unplugged"
    **Manage relationships.** Untick **Active** on `Sales[OrderDate]` → `Date[Date]`. Leave `ShipDate` inactive too.

??? example "Card 6 · Double shot"
    **Transform data** → `Stores`. Add a step that appends a second copy of the first store:

    ```m
    = Table.Combine({#"Changed Type", Table.FirstN(#"Changed Type", 1)})
    ```

    (Use your own last step's name.) **Close & Apply**, and dismiss the error that appears. Your partner will meet it again.

??? example "Card 7 · Sum of everything"
    Select `Date[Year]` → **Column tools → Summarization → Sum**. Then remove `Year` from instrument 2 and drag it back in.

??? example "Card 8 · The dud"
    Select the `Date` table → **Table tools → Mark as date table** and switch it **off**.

??? example "Card 9 · Wrong grain"
    Delete the `Date[Date]` → `Budget[MonthStart]` relationship. Create a new one from `Date[Month Start]` to `Budget[MonthStart]`. Desktop proposes **many to many**: accept it, with **Single (Date filters Budget)**.

## Part C · Swap and investigate (15 min)

Swap laptops. You're the detective now. Work through the protocol in order: most wasted time in real debugging comes from jumping to step 4.

- [ ] **1 · Refresh.** **Home → Refresh.** Does anything fail? Read the whole error message: it usually names the table and column.
- [ ] **2 · Read the instruments.** Compare each with the baseline. Write down every difference as a *symptom*, in plain words ("2025 shows the same number as 2024"), before guessing at causes.
- [ ] **3 · Classify each symptom.** Use the rules of thumb below.
- [ ] **4 · Inspect.** Go to the place the rule points to, and find the change.
- [ ] **5 · Fix and verify.** Undo the change, then re-check *every* instrument against the baseline, not just the one you were looking at.

| Symptom | First place to look |
|---|---|
| A **(Blank)** row appears | Keys: a fact value with no partner in the dimension (Power Query steps on the dimension, or the source file) |
| **The same number on every row** | Relationships: missing, inactive, or pointing the wrong way |
| Numbers **change when they shouldn't** with a slicer | Cross-filter direction: something set to *Both* |
| **Wrong order** on an axis | *Sort by column* on the text column |
| A column becomes **one big number** | *Summarization* on that column |
| **Refresh fails** | The error text, then the Power Query steps of the table it names |
| A finer-grained visual shows a **coarse total on every row** | A relationship at the wrong grain |
| Nothing at all | Not every change has a symptom *yet*. Check the model settings anyway. |

??? hint "Stuck after ten minutes? Buy a hint."
    Ask the saboteur for the **area** of one card, not the card itself: *relationships*, *Power Query*, or *column/table settings*.

## Part D · Debrief (10 min)

Swap back. For each card that was played in your pair, the detective explains the symptom and the fix; the saboteur confirms. Then open the casebook.

??? solution "The casebook: open after you've tried"
    | Card | What the instruments showed | Cause | Fix | Where it happens for real |
    |---|---|---|---|---|
    | 1 · The ship has sailed | Instrument 2: 2024 {{ans:d2_s1_2024}}, 2025 {{ans:d2_s1_2025}}, 2026 {{ans:d2_s1_2026}}, plus a **(Blank)** year with {{ans:d2_s1_blank}} lines ({{ans:d2_s1_blank_share}}). Only online orders have a ship date. | Wrong date relationship active | Make `OrderDate` active and `ShipDate` inactive | Someone "fixes" shipping reports by switching the active date for the whole model, instead of using `USERELATIONSHIP` in one measure |
    | 2 · Alphabet soup | Instrument 4 starts Apr, Aug, Dec, Feb… | Month no longer sorted by Month Number | **Sort by column → Month Number** | Any new text column (month names, size bands, tiers) added without a sort column |
    | 3 · The missing latte | Instrument 3 grows a **(Blank)** row with {{ans:d2_s3_latte_lines}} lines. Instrument 1 is unchanged. | Sales lines for {{ans:d2_s3_latte_id}} no longer find a product, so they attach to the blank row | Remove the filter step | A product launches in the tills before it reaches the product master file |
    | 4 · Everyone's a regular | Instrument 5 drops from {{ans:d2_members_rows}} to {{ans:d2_s4_ballard_members}} when Ballard is selected | Bidirectional filter: the store filters Sales, which now filters Members | Set direction back to **Single** | Someone wanted a member slicer to "only show members who bought something" and changed the whole model to get it |
    | 5 · Unplugged | Instrument 2 shows {{ans:d1_rows_clean}} on every one of the {{ans:d2_s5_years}} years | No active relationship from Date to Sales: the repeating number | Make `OrderDate` active again | A relationship deleted during a "cleanup", or a model rebuilt without it |
    | 6 · Double shot | Refresh fails: *Column 'StoreID' in Table 'Stores' contains a duplicate value 'S01' and this is not allowed for columns on the one side of a many-to-one relationship…* | A duplicate key on the one side | Remove the append step | Source systems that re-use an ID, or keep history rows in the same table |
    | 7 · Sum of everything | Instrument 2 collapses to a single row: **{{ans:d2_sum_of_year}}** | Year's default summarization set to Sum | **Summarization → Don't summarize**, then re-add the field | Numeric attributes (years, ZIP codes, store numbers) left on the default |
    | 8 · The dud | Nothing visible | Date table unmarked | Mark it again | It bites later: models keyed on an integer date key, or someone turning auto date/time back on. Marking also checks the calendar is unique and gap-free. |
    | 9 · Wrong grain | Instrument 6 lists **every day** of July 2025, each showing {{ans:d2_budget_jul25}}. The Total is still right. | Budget related on Month Start, so each day "belongs" to the whole month | Relate `Date[Date]` → `Budget[MonthStart]` again | Monthly or weekly facts joined at a grain that looks right in a monthly visual and lies in a daily one |

!!! check "Checkpoint D · back to baseline"
    - All six instruments match Checkpoint A again
    - No dashed line except `Sales[ShipDate]`, and no double-headed arrows in Model view
    - **Home → Refresh** completes without errors

??? instructor "Facilitation notes"
    - Walk the room during Part B and make sure each pair plays at least one *relationship* card (1, 4, 5 or 9) and one *Power Query* card (3 or 6). Those are the ones people meet in real life most.
    - Card 8 is a deliberate dud. If a detective says "I couldn't find a third problem, and I checked the date table is marked", that's a full-marks answer.
    - Card 6 is the only one that produces an error message. Use it to make the point that *errors are the kind failures*: the silent ones (1, 3, 4, 7, 9) are the dangerous ones.
    - If time is short, run Part D as a whole-room debrief: ask which pairs played each card, and get the detective to describe the symptom.

## Stretch goals

1. **Turn the instruments into a test.** Run this in DAX query view on a healthy model and note the results. Run it again on a sabotaged copy. Which cards does it catch, and which slip through?

    ```dax
    // A model health check: compare every value with your healthy baseline
    EVALUATE
    ROW (
        "Lines", COUNTROWS ( Sales ),
        "Lines in 2025", CALCULATE ( COUNTROWS ( Sales ), 'Date'[Year] = 2025 ),
        "Orphan products", COUNTROWS ( FILTER ( Sales, ISBLANK ( RELATED ( Products[ProductID] ) ) ) ) + 0,
        "Orphan stores", COUNTROWS ( FILTER ( Sales, ISBLANK ( RELATED ( Stores[StoreID] ) ) ) ) + 0,
        "Orphan members", COUNTROWS ( FILTER ( Sales, ISBLANK ( RELATED ( Members[MemberID] ) ) ) ) + 0,
        "Members", COUNTROWS ( Members )
    )
    ```

    Healthy: {{ans:d1_rows_clean}} lines, {{ans:d2_lines_2025}} in 2025, zero orphans of each kind, {{ans:d2_members_rows}} members. This is the same idea as the course's own test kitchen: known answers, checked automatically.

2. **Design a tenth card.** Invent a sabotage that isn't on the menu, write its symptom and fix as a casebook row, and try it on another pair.
3. **The ambiguity card.** Try setting `Products[Category]` → `Budget[Category]` to *Both*. Read Desktop's response carefully, and explain in one sentence which two routes it's protecting you from.

## What just happened

- **Read symptoms before hunting causes.** A (Blank) row, a repeating number, a wrong sort order and a suddenly enormous number each point at a different part of the model.
- **Most model failures are silent.** The numbers change and nothing errors. Known baselines, checked deliberately, are how professionals catch them.
- **A protocol beats a hunch.** Refresh, read, classify, inspect, then fix and re-check everything. Jumping straight to the fix is where debugging time goes to die.
- **You've built, extended, slimmed and repaired a model.** Tomorrow you teach it to calculate.

**Next:** [Day 3 · The Grind](day3.html), where DAX turns this model into the numbers the business asks for.
