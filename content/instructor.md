---
title: "Instructor guide"
nav: Instructor guide
tag: "Guide"
kicker: "Reference · For whoever is at the front of the room"
subtitle: "How to run the five days: setup, timings, demos, where learners get stuck and how to unstick them, and how to keep the numbers honest when you change the course."
---

## The course on one page

| Day | Theme | Labs | Learners leave with |
|---|---|---|---|
| [1 · Green Beans](day1.html) | Connect & shape | [1.1](lab-1-1.html) The receiving dock · [1.2](lab-1-2.html) Sorting the beans · [1.3](lab-1-3.html) The sideways budget · [1.4](lab-1-4.html) Folding detective | `BeanCounter_Day1.pbix`: seven clean queries driven by one `DataFolder` parameter |
| [2 · The Roast](day2.html) | Model | [2.1](lab-2-1.html) Laying out the star · [2.2](lab-2-2.html) Budget meets the weather · [2.3](lab-2-3.html) The VertiPaq diet · [2.4](lab-2-4.html) Sabotage & swap | A star schema with a Date table, two fact tables at different grains, and a lean model |
| [3 · The Grind](day3.html) | DAX | [3.1](lab-3-1.html) First pull · [3.2](lab-3-2.html) Dialing in · [3.3](lab-3-3.html) The roast log · [3.4](lab-3-4.html) House specials | A tested `_Measures` table |
| [4 · The Pour](day4.html) | Visualize | [4.1](lab-4-1.html) The morning briefing · [4.2](lab-4-2.html) Behind the counter · [4.3](lab-4-3.html) The heat check · [4.4](lab-4-4.html) Quality control | A multi-page report someone would actually open |
| [5 · The Café](day5.html) | Publish, secure & scale | [5.1](lab-5-1.html) Staff only · [5.2](lab-5-2.html) Opening the doors · [5.3](lab-5-3.html) The night shift · [Capstone](capstone.html) | A secured, published model and a capstone "FY26 year in review" |

**The rhythm of a day:** 09:00 to 16:45, with a lunch of 45 to 50 minutes and two short breaks (15 minutes, except a 10-minute afternoon break on Day 5). Talk blocks run 10 to 55 minutes, and more than half of every day is hands-on. Each day below starts with a run-sheet copied from its day page's timetable. Treat the times as a plan, not a contract.

**The design idea:** one fictional company, one dataset, five days. Each lab builds on the last, so learners finish with *one* coherent model and report. The [catch-up paths](#catch-up-paths-at-a-glance) mean nobody is stranded by Tuesday's mistakes.

## Before the course

### Two weeks out

- [ ] **Decide everyone's environment.** Windows PCs, Mac VMs, cloud PCs or a provider's lab VMs. Mac users should read the [Mac guide](mac.html) *now*, not on the morning of Day 1. A VM needs about 64 GB of free disk.
- [ ] **Decide the Day 5 accounts.** This has the longest lead time. Pick one:
    - *Your organisation's tenant*, with a Pro or Premium Per User licence per learner, or a training workspace on Fabric capacity.
    - *Fabric trials*, if your tenant admin allows users to start them. Check before you rely on it.
    - *No service access.* Labs 5.1 and 5.3 still run in Desktop. Lab 5.2 becomes an instructor demo plus a paper exercise.
- [ ] **Create a training workspace** if you'll publish. You are Admin. Add learners as **Contributor** so they can publish. Add one or two test users as **Viewer** to demonstrate row-level security, which doesn't apply to Contributors.
- [ ] **Pick Lab 1.4's track.** Track A needs a SQL Server that learners can reach (one instructor-hosted server is fine; the load script is in `extras\`). Track B needs only internet access to a public OData feed. Track C runs in the browser.
- [ ] **Send the pre-course email** (template below).

### The pre-course email

```text
Subject: Power BI bootcamp — 20 minutes of setup before Day 1

Hi all,

Our five-day Power BI course starts on [DATE] at 09:00. To make sure Day 1 starts
with data rather than installers, please do the 20-minute setup before then:

  [COURSE SITE URL]/start.html

It covers installing Power BI Desktop, unzipping the course data to
C:\BeanCounter\ and a two-minute smoke test.

On a Mac? Power BI Desktop is Windows-only. Please read [COURSE SITE URL]/mac.html
this week: the VM route needs about 64 GB of free disk and some setup time.

For Day 5 (publishing and security) you'll need [ACCOUNT ARRANGEMENT, e.g. "your
work account with a Power BI Pro licence" / "a training account we'll send you"].

If anything in the setup fails, reply to this email before [DATE - 2 DAYS] and
we'll sort it out together.

See you on [DATE],
[YOUR NAME]
```

### The day before

- [ ] Every machine runs the **same monthly release** of Power BI Desktop (**File → About**). Menus move between releases, and a mixed room means two sets of instructions.
- [ ] `C:\BeanCounter\` exists with `raw\`, `clean\` and `extras\`. Keep `BeanCounter.zip` on a USB stick for when the Wi-Fi fails.
- [ ] *Auto date/time* is still **on**. Lab 2.1 counts its hidden tables, then turns it off, and that reveal needs it on.
- [ ] You've done **every lab yourself, on the room's setup**, and your checkpoint numbers match the tickets. If yours don't match, theirs won't either.
- [ ] Projector: 1920×1080, Desktop at 100–125% zoom, and Power Query's formula bar turned on. Learners copy what they can read.

## Teaching it

- **Checkpoint tickets are sync points.** When most of the room has a ticket's numbers, move on and send the stragglers down the catch-up path. Never wait for the last person, and never leave anyone without a path.
- **Predict, then run.** Before clicking, ask the room "how many rows will this return?" Five seconds of prediction turns a demo into a lesson.
- **Hints before solutions.** Every lab folds hints above solutions. Point people at the hint first.
- **Stretch goals absorb the fast finishers.** Nobody should be bored, or grab a neighbour's mouse.
- **Say why, every time.** "We split the datetime because VertiPaq stores distinct values" sticks. "Click Split Column" doesn't.

### Day 1 · Green Beans

**Run-sheet:** 09:00 The Power BI landscape · 09:45 Getting data in · 10:15 *break* · 10:30 **Lab 1.1** · 11:30 Power Query, the shaping engine · 12:15 *lunch* · 13:00 **Lab 1.2** · 14:15 **Lab 1.3** · 15:00 *break* · 15:15 Upstream thinking & query folding · 15:45 **Lab 1.4** · 16:30 Knowledge check & wrap

**Goal:** clean, repeatable Power Query that someone else could open on another PC tomorrow, plus the instinct to push heavy work upstream.

**Talking points:** the four artifacts (model, report, dashboard, app). Few models, many reports. Import is the default, and DirectQuery needs a reason. Power Query steps rerun on every refresh, which is why cleaning there beats cleaning in Excel. Roche's Maxim: transform data as far upstream as possible, and as far downstream as necessary.

**Demo (Lab 1.1 set-up, 10 minutes):** create the `DataFolder` parameter, connect with **Folder**, and ask the room to predict the row count before you combine. Combine *everything* first, trap files included, and show the total that "felt high". Then filter out the copy and show the drop. The phantom-sales moment (**{{ans:d1_phantom_net}}** that never happened) is the hook for the whole day.

| Lab | Watch for | What to say |
|---|---|---|
| 1.1 | **The `- Copy` file** combined anyway: {{ans:d1_rows_with_copy}} rows instead of {{ans:d1_rows_clean}} | "Filter the file list by rule *before* you combine. Next month's stray file won't announce itself." |
| 1.1 | `DataFolder` without its trailing backslash, so paths like `C:\BeanCounter\rawsales` | Show the path the formula builds. One character, one place to fix it. |
| 1.1 | Replace "" → `GUEST` **without "Match entire cell contents"** | Check the step's M: it should say `Replacer.ReplaceValue`, not `Replacer.ReplaceText`. |
| 1.1 | Column profile "looks fine" | The status bar says *based on top 1000 rows*. Switch to the entire data set. |
| 1.2 | Splitting names after the **automatic Changed Type** step has already guessed the types | Delete auto Changed Type first, and set types on purpose. |
| 1.2 | `dd/mm/yyyy` dates parsed as US dates: some become errors, others are wrong without any warning | **Change Type → Using Locale → English (United Kingdom)**. Locale describes the data, not the PC. |
| 1.2 | Remove Duplicates after a sort, expecting it to keep the newest row | It isn't guaranteed. Group By with `Table.Max(_, "Last Updated")` says what you mean. |
| 1.3 | Unpivoting before removing **Total**, so `Total` turns up as a month | Step order matters. Remove the column, then unpivot. |
| 1.3 | **Unpivot Columns** (selected) instead of **Unpivot Other Columns** | Ask what happens when Finance adds July. "Other columns" survives new months. |
| 1.4 | "View Native Query is greyed out, so it's broken" | Greyed out means *not folding* (or a source that can't fold). Files never fold. That's the point of Tracks A–C. |

**If someone's behind:** Day 2 can start from the `clean\` folder, which holds every table already shaped. Lab 2.1 Part A has a catch-up tab for it: point `DataFolder` at `C:\BeanCounter\clean\` and load the CSVs. Using it isn't failing. It's how teams pick up someone else's work.

### Day 2 · The Roast

**Run-sheet:** 09:00 Recap & catch-up check · 09:20 Why a model? Relationships · 10:15 *break* · 10:30 Date tables · 10:55 **Lab 2.1** · 12:10 *lunch* · 13:00 Several facts, different grains · 13:30 **Lab 2.2** · 14:20 VertiPaq & hygiene · 14:45 *break* · 15:00 **Lab 2.3** · 15:45 **Lab 2.4** · 16:30 Knowledge check & wrap

**Goal:** a star schema learners can explain: the grain of each table, which way filters flow, and why.

**Talking points:** facts are verbs and dimensions are nouns. One flat table hurts. A Date table is non-negotiable, and auto date/time adds a hidden table behind every date column. Single-direction filters are the default for good reasons. VertiPaq (the engine that stores imported data) keeps each column's *distinct values*, so cardinality is cost.

**Demo:** draw the star on a whiteboard *before* opening Model view. Then show one bad relationship, a bidirectional filter, producing a number that looks plausible but is wrong. Fix it and compare.

| Lab | Watch for | What to say |
|---|---|---|
| 2.1 | Relationships auto-detected on load, some of them wrong | Check each relationship's columns and cardinality. Autodetect guesses. |
| 2.1 | Month names sorting alphabetically: Apr, Aug, Dec… | **Sort by column** → Month Number. Same for weekdays. |
| 2.1 | Forgetting **Mark as date table** | Time intelligence on Day 3 depends on it. |
| 2.2 | Wanting to relate Weather straight to Stores on City | Several stores share a city, so it's many-to-many. Day 3 solves it with `TREATAS`. |
| 2.2 | Budget at product level showing the category total on every product | Budget's grain is store × category × month. Below that grain there's nothing to show. Day 3 adds a guard. |
| 2.2 | Setting relationships to **Both** "to make it work" | Ask what else now filters what. Ambiguous paths and slow models start here. |
| 2.3 | Skipping the measurement | Measure first (on Windows with DAX Studio / VertiPaq Analyzer, or the `INFO` functions in DAX query view; on a Mac with `tools/inspect_pbix.py`), then change one thing, then measure again. |
| 2.4 | Pairs "fixing" by rebuilding from scratch | The skill is diagnosis: symptom → cause → fix. Make them say the cause out loud. |

**If someone's behind:** Day 3 needs a working model, not a perfect one. The minimum is Lab 2.1 (the Date table and the five Sales relationships) plus Lab 2.2 Part B (the three Budget relationships). They can skip the traps and the diet and read those solutions tonight. A neighbour's saved Day 2 file also works.

### Day 3 · The Grind

**Run-sheet:** 09:00 How DAX thinks · 09:40 DAX query view · 10:00 **Lab 3.1** · 11:00 *break* · 11:15 CALCULATE · 11:50 **Lab 3.2** (Parts A–C) · 12:30 *lunch* · 13:15 **Lab 3.2** (Parts D–E) · 13:50 Time intelligence · 14:20 **Lab 3.3** · 15:30 *break* · 15:45 Ranking, functions & visual calculations · 15:55 **Lab 3.4** · 16:35 Knowledge check & wrap

**Goal:** measures that are correct at every level of every visual, and learners who can explain *why* in terms of row context, filter context and context transition.

**Talking points:** measures, not calculated columns, for anything that aggregates. `SUM` vs `SUMX`. `CALCULATE` means "change the filters, then evaluate." Context transition is why a measure inside an iterator behaves differently from the same expression written inline. Time intelligence assumes a marked, contiguous Date table.

**Demo:** build `Net Sales` in **DAX query view** with `EVALUATE SUMMARIZECOLUMNS` and test it at year, store and product level. Then use the CodeLens **Update model: Add new measure**. Testing before committing is the habit you want them to keep.

| Lab | Watch for | What to say |
|---|---|---|
| 3.1 | Implicit measures (dragging a numeric column into a visual) | Explicit measures can be reused, formatted and secured. Hide numeric columns that shouldn't be summed. |
| 3.1 | Measures scattered across fact tables | Home every measure in `_Measures`. Future-you will search for them there. |
| 3.2 | `ALL` vs `REMOVEFILTERS` vs `ALLSELECTED`: "they look the same" | Put all three in one matrix with a slicer, then move the slicer. |
| 3.2 | A filter argument wiping out the visual's filter when they wanted to intersect | That's the moment to introduce `KEEPFILTERS`. |
| 3.3 | Fiscal year-to-date not resetting in July | The year-end argument: the fiscal year ends 30 June. |
| 3.3 | Time intelligence returning blanks | Usually an unmarked Date table, or a Date table with gaps. Check both. |
| 3.3 | `USERELATIONSHIP` "not working" | It only activates a relationship that exists, as inactive, in the model. |
| 3.4 | `RANKX` ranking every store 1 | The table argument needs `ALL(...)`/`ALLSELECTED(...)`. Otherwise each row is ranked against itself. |
| 3.4 | User-defined functions missing from the menu | UDFs need a current Desktop release (**File → About**) and a model at compatibility level 1702 or higher. |

**If someone's behind:** `downloads/day3-measures.dax` (also in the zip's `extras\`) defines every Day 3 measure and the `BC.PctChange` function. Paste it into **DAX query view**, **Run** it (the check query returns three fiscal years), then click **Update model with changes**. Formats and display folders are set by hand, as in [Lab 3.1, Part E](lab-3-1.html).

### Day 4 · The Pour

**Run-sheet:** 09:00 Design before pixels · 09:40 Visuals, colour & themes · 10:15 *break* · 10:30 **Lab 4.1** · 11:40 Interactivity · 12:15 *lunch* · 13:00 **Lab 4.2** · 13:55 Bookmarks, buttons & field parameters · 14:20 *break* · 14:35 **Lab 4.3** · 15:35 Performance & accessibility · 15:55 **Lab 4.4** · 16:35 Knowledge check & wrap

**Goal:** a report that answers its audience's questions in seconds, built with a theme rather than by hand-formatting 40 visuals.

**Talking points:** start from the audience and their three questions, not from the visual gallery. Big numbers top-left, detail lower and right. Colour carries meaning, so stop decorating with it. Interactivity (drill-through, tooltips, field parameters) beats extra pages. Performance and accessibility are design requirements, not polish.

**Demo:** show a cluttered "everything" page (twelve visuals, five colours, three fonts) and ask the room what the page says. Then rebuild it in five minutes with the theme and four visuals.

| Lab | Watch for | What to say |
|---|---|---|
| 4.1 | **Too many visuals** on the overview | "What's the one question this visual answers? If you can't say it, delete it." |
| 4.1 | Hand-formatting each visual | Import the theme JSON first. Format once, apply everywhere. |
| 4.2 | Drill-through button greyed out | The drill-through field must be on the *target* page's drill-through well, and the source visual must use that field. |
| 4.2 | Tooltip page showing as a normal page, or at the wrong size | Page information → **Allow use as tooltip**. Page size → Tooltip. |
| 4.3 | A bookmark that "forgets" or overwrites a slicer selection | Each bookmark captures **Data**, **Display** and **Current page** separately. Untick what it shouldn't control. |
| 4.3 | Reading the heat-check scatter as causation | It's a relationship between temperature and iced share, not proof. Ask what else changes in summer. |
| 4.4 | Optimising without measuring | Performance Analyzer first: copy the query, find the slow visual, change one thing, re-measure. |
| 4.4 | Accessibility treated as optional | Alt text, tab order, contrast, and never colour alone. Run the checks on their *own* report. |

**If someone's behind:** Day 5 needs a report to protect, not a perfect one. If measures are missing, run the Day 3 catch-up script first. Then have them build at least the Lab 4.1 exec page.

### Day 5 · The Café

**Run-sheet:** 09:00 Workspaces, apps & sharing · 09:40 Row-level & object-level security · 10:00 **Lab 5.1** · 10:55 *break* · 11:10 Keeping it fresh · 11:40 **Lab 5.2** · 12:25 *lunch* · 13:10 Scaling up · 13:40 **Lab 5.3** · 14:30 *break* · 14:40 **Capstone** · 16:05 Presentations · 16:35 Knowledge check & farewell

**Goal:** a model that can be trusted in production: the right people see the right rows, data refreshes without anyone babysitting it, and changes are reviewable.

**Talking points:** workspaces are for building and apps are for consuming. Licensing decides who can see what. Row-level security (RLS) is model logic, enforced by the service. Gateways exist because the cloud can't see your file share. Incremental refresh is a partition policy. PBIP, TMDL and Git make a model reviewable like any other code.

**Demo:** open the report as yourself, then **Modeling → View as** a region role and watch the totals shrink. Then add a table visual on `Members`: it still lists every member, emails included, because a filter on `Stores` reaches `Sales` but never travels back to `Members`. Lab 5.1 Part E weighs the fixes.

| Lab | Watch for | What to say |
|---|---|---|
| 5.1 | "RLS isn't working for me in the service" | **RLS doesn't apply to workspace Admins, Members or Contributors.** Test with **View as** in Desktop, **Test as role** in the service, or a Viewer account. |
| 5.1 | Dynamic RLS matching no rows | Compare the email in `RegionManagers` to what `USERPRINCIPALNAME()` returns. **View as → Other user** shows what the filter sees. |
| 5.1 | Expecting a role on `Stores` to secure every table | Filters flow along relationships. Ask what a filter on `Stores` does to `Members`, then check. |
| 5.2 | Scheduled refresh failing on a published file | Local files need an **on-premises data gateway**. Cloud sources don't. Draw the decision tree. |
| 5.2 | Sharing reports one by one | Publish an **app** with audiences. One front door, versioned, and you can update it without re-sharing. |
| 5.3 | `RangeStart`/`RangeEnd` "not found" | They're case-sensitive and must be **Date/Time** parameters. |
| 5.3 | Rows counted twice at partition edges | One boundary inclusive, one exclusive: `>= RangeStart` and `< RangeEnd`. |
| 5.3 | Expecting incremental refresh to speed up Desktop | Desktop loads only the parameter window. The policy creates partitions *after* publishing. |
| 5.3 | Fear of the PBIP folder | Open it in VS Code. It's text: show a one-measure change as a Git diff. |

**Capstone:** brief it at 14:40 and follow the in-class timebox on the [capstone page](capstone.html): pencils down at 16:00, presentations from 16:05. Thirty minutes fits six five-minute presentations, so in a bigger room have people build in pairs or pick volunteers. Keep the hidden-question answers folded until the presentations are over. The page also has a full-day version.

## Catch-up paths at a glance

| Starting… | If a learner is behind or their file is broken | Use |
|---|---|---|
| Day 2 | Day 1 queries incomplete or broken | Point `DataFolder` at `clean\` ([Lab 2.1, Part A](lab-2-1.html)) |
| Day 3 | Model missing relationships or the Date table | Lab 2.1 from `clean\`, plus Lab 2.2 Part B. Or a neighbour's saved Day 2 file. |
| Day 4 | Measures missing or wrong | `downloads/day3-measures.dax` in DAX query view → **Update model with changes** |
| Day 5 | Report incomplete | Fine: Day 5 needs a report to protect, not a perfect one. Build at least the Lab 4.1 exec page. |
| Any time | "I want to know whether my model is right" | `inspect_pbix.py --rubric --day N` on a Mac or PC ([Mac guide](mac.html#self-check-a-pbix-on-your-mac)) |

## Assessment

- **Checkpoint tickets**, in every lab: immediate and self-marking.
- **Knowledge checks**: five questions at the end of each day page, with folded answers. Use them as a 10-minute closing quiz: pairs answer first, then the room discusses.
- **Model rubric**: `tools/inspect_pbix.py --rubric` marks a `.pbix` against the course model (tables, row counts, Date table, relationships, hygiene, core measures) and prints a score. For a pile of submissions:

```bash
for f in submissions/*.pbix; do
  .venv/bin/python tools/inspect_pbix.py "$f" --rubric --day 5 --json > "${f%.pbix}.json"
done
```

- **Capstone**: the rubric on the [capstone page](capstone.html) covers correctness (numbers that match the hidden answers), model design, report design and the story told in the presentation.

## Maintaining the course

### How the repository fits together

```text
content/          one Markdown file per page (what you edit)
tools/
  generate_data.py  seeded synthetic data: data/raw (messy) and data/clean (star schema)
  checks/           one module per day: DuckDB "DAX twin" answers + data tests
  validate.py       recomputes every answer, lints every DAX/M/SQL block
  build_site.py     Markdown → this site, in docs/
  inspect_pbix.py   .pbix inspector and rubric
site/             CSS, JS, images, downloads (theme JSON, catch-up scripts)
sql/              optional SQL Server load script
docs/             the built site that GitHub Pages serves
```

### Regenerate the data

The generator is seeded (`SEED` near the top of `tools/generate_data.py`): the same seed always gives the same files and numbers. To stop last cohort's answers circulating, change the seed, then run `generate_data.py` and `build_site.py` (commands in the [data dictionary](data.html#regenerating-the-data)). Every checkpoint number updates on its own, and if a new seed trips a data test, the build stops and names it.

### Add or change a checkpoint number

Never type a number into a page. Compute it.

1. In the right `tools/checks/dayN.py`, add a key to `answers()`. Use SQL against the twin's tables (`sales`, `products`, `stores`, `members`, `dates`, `budget`, `weather`, or the joined view `s`):

```python
a["d3_top_store"] = (one(con, """
    select StoreName from s where FY = 'FY2026'
    group by StoreName order by sum(net) desc limit 1"""), "text")
```

2. In the Markdown, write <code>&#123;&#123;ans:d3_top_store&#125;&#125;</code> wherever the value should appear.
3. Run `.venv/bin/python tools/validate.py`. An unknown key, a failing test or a broken snippet means **RESULT: FAIL**, and `build_site.py` refuses to publish.

Formats include `money` ($1,234), `money2` ($12.34), `moneyk` ($1.23M), `int`, `dec1`, `pct1` (12.3%), `spct1` (+12.3%) and `text`.

### Add a DAX, M or SQL snippet

Fence it as `dax`, `m` or `sql`, and the validator checks it on the next run. If a DAX snippet uses a column or table the labs create, declare it in that day's check module as `EXTRA_COLUMNS` or `EXTRA_TABLES`. While editing one day, `tools/validate.py --only day3 -v` checks just that day's pages and shows warnings.

### Rebrand it

- **Name and links:** the `COURSE` dictionary at the top of `tools/build_site.py`
- **Colours and fonts:** the CSS variables at the top of `site/assets/css/site.css` (`--roast-1` … `--roast-5` are the day colours, and there's a dark-mode block below)
- **Power BI report theme:** `site/downloads/bean-counter-theme.json`
- **The story:** company, store and product names live in `tools/generate_data.py`. Change them there and rebuild, and the numbers follow.

### Publish

`build_site.py` writes a static site to `docs/`. Commit it, and in the repository's GitHub settings choose **Pages → Deploy from a branch → main → /docs**. GitHub only serves the files.

### Keep it current

Power BI Desktop ships monthly. Once a quarter, do one lab per day on the current release and fix any menu names that have moved (one-line edits in `content/`). The [Setup page](start.html) names the releases the labs follow: update that line when you re-verify. The [Mac guide](mac.html#what-we-did-not-test) lists what the automated checks can't see.

??? instructor "If you only have four days"
    Merge Day 4 into Days 3 and 5. Teach Lab 4.1 on the afternoon of Day 3 using the Day 3 measures, and fold Lab 4.2 into the capstone. Keep Day 2 whole. A bad model makes every later day harder, and it's the day learners most often say changed how they work.
