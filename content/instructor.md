---
title: "Instructor guide"
nav: Instructor guide
tag: "Guide"
kicker: "Reference · For whoever is at the front of the room"
subtitle: "How to run the five days: what to set up beforehand, what to say, where learners get stuck, how to get them unstuck without doing it for them, and how to keep the course's numbers honest when you change it."
---

## The course on one page

| Day | Theme | Labs | Learners leave with |
|---|---|---|---|
| [1 · Green Beans](day1.html) | Connect & shape | [1.1](lab-1-1.html) receiving dock · [1.2](lab-1-2.html) sorting the beans · [1.3](lab-1-3.html) sideways budget · [1.4](lab-1-4.html) folding detective | `BeanCounter_Day1.pbix`: seven clean queries driven by one `DataFolder` parameter |
| [2 · The Roast](day2.html) | Model | [2.1](lab-2-1.html) build the star · [2.2](lab-2-2.html) two facts · [2.3](lab-2-3.html) VertiPaq diet · [2.4](lab-2-4.html) sabotage & swap | A star schema with a Date table, two fact tables at different grains, and a lean model |
| [3 · The Grind](day3.html) | DAX | [3.1](lab-3-1.html) core measures · [3.2](lab-3-2.html) CALCULATE · [3.3](lab-3-3.html) time intelligence · [3.4](lab-3-4.html) ranking, UDFs, visual calcs | A `_Measures` table everyone's report will stand on |
| [4 · The Pour](day4.html) | Visualize | [4.1](lab-4-1.html) exec overview · [4.2](lab-4-2.html) drill-through & tooltips · [4.3](lab-4-3.html) bookmarks, field parameters, heat check · [4.4](lab-4-4.html) performance & accessibility | A multi-page report someone would actually open |
| [5 · The Café](day5.html) | Publish, secure & scale | [5.1](lab-5-1.html) row-level security · [5.2](lab-5-2.html) publish & share · [5.3](lab-5-3.html) incremental refresh, PBIP & Git · [capstone](capstone.html) | A secured, published model and a capstone "FY26 year in review" |

**The rhythm of a day:** 09:00 to 16:45, with two 15-minute breaks and 45 minutes for lunch. No talk block runs longer than 45 minutes, and about half of each day is lab time. Each day page opens with its agenda. Treat the times as a plan, not a contract.

**The design idea:** one fictional company, one dataset, five days. Every lab builds on the one before, so learners finish with *one* coherent model and report, not twenty disconnected exercises. The catch-up paths below keep anyone from being stranded by Tuesday's mistakes.

## Before the course

### Two weeks out

- [ ] **Decide everyone's environment.** Windows PCs, Mac VMs, cloud PCs or a provider's lab VMs. Mac users should read the [Mac guide](mac.html) *now*, not on the morning of Day 1. A VM needs about 64 GB of free disk.
- [ ] **Decide the Day 5 accounts.** This has the longest lead time. Pick one:
    - *Your organisation's tenant*, with a Pro or Premium Per User licence per learner, or a training workspace on Fabric capacity.
    - *Fabric trials*, if your tenant admin allows users to start them. Check this before you rely on it.
    - *No service access.* Labs 5.1 and 5.3 still run in Desktop. Lab 5.2 becomes an instructor demo plus a design exercise.
- [ ] **Create a training workspace** if you'll publish. You are Admin. Add learners as **Contributor** so they can publish, and add one or two test users as **Viewer** to demonstrate row-level security (see the Day 5 notes on why the role matters).
- [ ] **Pick Lab 1.4's track.** Track A needs a SQL Server that learners can reach (one instructor-hosted server is fine; the load script is in `extras\`). Track B needs only internet access to a public OData feed. Track C runs in the browser.
- [ ] **Send the pre-course email** (template below).

### The pre-course email

```text
Subject: Power BI bootcamp — 20 minutes of setup before Day 1

Hi all,

Our five-day Power BI course starts on [DATE] at 09:00. To make sure Day 1 starts
with data rather than installers, please do the 20-minute setup before then:

  [COURSE SITE URL]/start.html

That page covers:
  1. Installing Power BI Desktop (Microsoft Store version recommended)
  2. Downloading the course data (one zip) and unzipping it to C:\BeanCounter\
  3. A two-minute smoke test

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
- [ ] `C:\BeanCounter\` exists with `raw\`, `clean\` and `extras\`. Keep a copy of `BeanCounter.zip` on a USB stick for when the Wi-Fi falls over.
- [ ] *Auto date/time* is off (see [Setup](start.html)).
- [ ] You've done **every lab yourself, on the room's setup**, and your checkpoint numbers match the tickets. If yours don't match, theirs won't either.
- [ ] Projector: 1920×1080, Desktop at 100–125% zoom, and Power Query's formula bar turned on. Learners copy what they can read.

## Teaching it

Some habits that make the five days work:

- **Checkpoint tickets are sync points.** When most of the room has a ticket's numbers, move on, and let the stragglers use the catch-up path. Never wait for the last person, and never leave anyone without a path.
- **Predict, then run.** Before clicking, ask the room "how many rows will this return?" Five seconds of prediction turns a demo into a lesson.
- **Hints before solutions.** Every lab folds its hints above its solutions. Point people at the hint first.
- **Stretch goals absorb the fast finishers.** Every lab has them. Your fastest learner shouldn't be bored, and shouldn't be helping their neighbour by grabbing the mouse.
- **Say why, every time.** "We split the datetime because VertiPaq stores distinct values" sticks. "Click Split Column" doesn't.

### Day 1 · Green Beans

**Goal:** clean, repeatable Power Query that someone else could open on another PC tomorrow, plus the instinct to push heavy work upstream.

**Talking points:** the four artifacts (model, report, dashboard, app). Few models, many reports. Import is the default and DirectQuery needs a reason. Power Query steps rerun on every refresh, which is why cleaning there beats cleaning in Excel. Roche's Maxim.

**Demo outline (Lab 1.1 set-up, 10 minutes):** create the `DataFolder` parameter, connect with **Folder**, and ask the room to predict the row count before you combine. Combine *everything* first, including the trap files, and show the total that "felt high". Then filter out the copy and show the drop. The phantom-sales moment (**{{ans:d1_phantom_net}}** that never happened) is the hook for the whole day.

| Lab | Watch for | What to say |
|---|---|---|
| 1.1 | **The `- Copy` file** combined anyway: {{ans:d1_rows_with_copy}} rows instead of {{ans:d1_rows_clean}} | "Filter the file list by rule *before* you combine. Next month's stray file won't announce itself." |
| 1.1 | `DataFolder` without its trailing backslash, so paths like `C:\BeanCounter\rawsales` | Show the path the formula builds. One character, one place to fix it. |
| 1.1 | Replace "" → `GUEST` **without "Match entire cell contents"** | Check the step's M: it should say `Replacer.ReplaceValue`, not `Replacer.ReplaceText`. |
| 1.1 | Column profile "looks fine" | The status bar says *based on top 1000 rows*. Switch to the entire data set. |
| 1.2 | Splitting names after the **automatic Changed Type** step has already guessed the types | Delete auto Changed Type first, and set types on purpose. |
| 1.2 | `dd/mm/yyyy` dates parsed as US dates: some become errors, others are silently wrong | **Change Type → Using Locale → English (United Kingdom)**. Locale describes the data, not the PC. |
| 1.2 | Remove Duplicates after a sort, expecting it to keep the newest row | It isn't guaranteed. Group By with `Table.Max(_, "Last Updated")` says what you mean. |
| 1.3 | Unpivoting before removing **Total**, so `Total` turns up as a month | Step order matters. Remove the column, then unpivot. |
| 1.3 | **Unpivot Columns** (selected) instead of **Unpivot Other Columns** | Ask what happens when finance adds July. "Other columns" survives new months. |
| 1.4 | "View Native Query is greyed out, so it's broken" | Greyed out means *not folding* (or a source that can't fold). Files never fold. That's the point of Tracks A–C. |

**Catch-up into Day 2:** the `clean\` folder holds every table already shaped. Point `DataFolder` at `C:\BeanCounter\clean\` and load the CSVs. Lab 2.1 walks through it. Using it isn't failing. It's how teams pick up someone else's work.

### Day 2 · The Roast

**Goal:** a star schema learners can explain: what the grain of each table is, which way filters flow, and why.

**Talking points:** facts are verbs and dimensions are nouns. One flat table hurts. A Date table is non-negotiable, and auto date/time quietly adds hidden tables. Single-direction filters are the default for good reasons. VertiPaq stores *distinct values*, so cardinality is cost.

**Demo outline:** draw the star on a whiteboard *before* opening Model view. Then show one bad relationship, a bidirectional filter, producing a number that looks plausible but is wrong. Fix it and compare.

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

**Catch-up into Day 3:** a neighbour's saved Day 2 file, or rebuild from `clean\` by following Lab 2.1's steps (about 25 minutes for someone who has done it once).

### Day 3 · The Grind

**Goal:** measures that are correct at every level of every visual, and learners who can explain *why* using the words row context, filter context and context transition.

**Talking points:** measures, not calculated columns, for anything that aggregates. `SUM` vs `SUMX`. `CALCULATE` means "change the filters, then evaluate." Context transition is why a measure inside an iterator behaves differently from the same expression written inline. Time intelligence assumes a marked, contiguous Date table.

**Demo outline:** build `Net Sales` in **DAX query view** with `EVALUATE SUMMARIZECOLUMNS`, test it at year, store and product level, then use the CodeLens **Update model: Add new measure**. Showing the test before the commit is the habit you want them to keep.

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

**Catch-up into Day 4:** `downloads/day3-measures.dax` (also in `extras\` in the zip) defines every Day 3 measure. Paste it into **DAX query view** and click **Update model with changes** in the CodeLens, and a learner who lost Day 3 starts Day 4 with the same `_Measures` as everyone else.

### Day 4 · The Pour

**Goal:** a report that answers its audience's questions in seconds, built with a theme rather than by hand-formatting 40 visuals.

**Talking points:** start from the audience and their three questions, not from the visual gallery. Big numbers top-left, detail lower and right. Colour carries meaning, so stop decorating with it. Interactivity (drill-through, tooltips, field parameters) beats extra pages. Performance and accessibility are design requirements, not polish.

**Demo outline:** show a cluttered "everything" page (twelve visuals, five colours, three fonts), ask the room what the page says, then rebuild it in five minutes with the theme and four visuals.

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

### Day 5 · The Café

**Goal:** a model that can be trusted in production: the right people see the right rows, data refreshes without anyone babysitting it, and changes are reviewable.

**Talking points:** workspaces are for building and apps are for consuming. Licensing decides who can see what. Row-level security is model logic, enforced by the service. Gateways exist because the cloud can't see your file share. Incremental refresh is a partition policy. PBIP, TMDL and Git make a model reviewable like any other code.

| Lab | Watch for | What to say |
|---|---|---|
| 5.1 | "RLS isn't working for me in the service" | **RLS doesn't apply to workspace Admins, Members or Contributors.** Test with **View as** in Desktop, **Test as role** in the service, or a Viewer account. |
| 5.1 | Dynamic RLS matching no rows | Compare the email in `RegionManagers` to what `USERPRINCIPALNAME()` returns. **View as → Other user** shows exactly what the filter sees. |
| 5.1 | Expecting a role on `Stores` to secure every table | Filters flow along relationships. Ask what a filter on `Stores` does to `Members`, then check. |
| 5.2 | Scheduled refresh failing on a published file | Local files need an **on-premises data gateway**. Cloud sources don't. Draw the decision tree. |
| 5.2 | Sharing reports one by one | Publish an **app** with audiences. One front door, versioned, and you can update it without re-sharing. |
| 5.3 | `RangeStart`/`RangeEnd` "not found" | They're case-sensitive and must be **Date/Time** parameters. |
| 5.3 | Rows counted twice at partition edges | One boundary inclusive, one exclusive: `>= RangeStart` and `< RangeEnd`. |
| 5.3 | Expecting incremental refresh to speed up Desktop | Desktop loads only the parameter window. The policy creates partitions *after* publishing. |
| 5.3 | Fear of the PBIP folder | Open it in VS Code. It's text: show a one-measure change as a Git diff. |

**Capstone:** brief it before lunch on Day 5, give it the afternoon, and finish with five-minute presentations. The brief, requirements and rubric are on the [capstone page](capstone.html). Keep the hidden-question answers folded until presentations are over.

## Catch-up paths at a glance

| Starting… | If a learner is behind or their file is broken | Use |
|---|---|---|
| Day 2 | Day 1 queries incomplete or broken | Point `DataFolder` at `clean\` (Lab 2.1) |
| Day 3 | Model missing relationships or the Date table | A neighbour's Day 2 file, or rebuild from `clean\` with Lab 2.1 (≈25 min) |
| Day 4 | Measures missing or wrong | `downloads/day3-measures.dax` in DAX query view → **Update model with changes** |
| Day 5 | Report incomplete | That's fine. Day 5's labs need the model, not a finished report |
| Any time | "I want to know whether my model is right" | `inspect_pbix.py --rubric --day N` on a Mac or PC ([Mac guide](mac.html#self-check-a-pbix-on-your-mac)) |

## Assessment

- **Checkpoint tickets**, in every lab: immediate and self-marking. If a learner's numbers match, the work is right.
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

The generator is seeded (`SEED` near the top of `tools/generate_data.py`), so the same seed always produces the same files and the same numbers. To give a cohort fresh data, perhaps so last cohort's answers don't circulate, change the seed and rebuild:

```bash
.venv/bin/python tools/generate_data.py   # rewrites data/raw and data/clean
.venv/bin/python tools/build_site.py      # re-validates, recomputes every number, rebuilds docs/ and the zip
```

Every number on every checkpoint ticket updates on its own. If a data test fails afterwards, for example a new seed produces an edge case the generator didn't expect, the build stops and tells you which one.

### Add or change a checkpoint number

Never type a number into a page. Compute it.

1. In the right `tools/checks/dayN.py`, add a key to `answers()`. Use SQL against the twin's tables (`sales`, `products`, `stores`, `members`, `dates`, `budget`, `weather`, or the joined view `s`):

```python
a["d3_top_store"] = (one(con, """
    select StoreName from s where FY = 'FY26'
    group by StoreName order by sum(net) desc limit 1"""), "text")
```

2. In the Markdown, write <code>&#123;&#123;ans:d3_top_store&#125;&#125;</code> wherever the value should appear.
3. Run `.venv/bin/python tools/validate.py`. An unknown key, a failing test or a broken snippet means **RESULT: FAIL**, and `build_site.py` refuses to publish.

Formats include `money` ($1,234), `money2` ($12.34), `moneyk` ($1.23M), `int`, `dec1`, `pct1` (12.3%), `spct1` (+12.3%) and `text`.

### Add a DAX, M or SQL snippet

Fence it as `dax`, `m` or `sql`, and the validator checks it on the next run. If a DAX snippet uses a column the labs create (a calculated column or helper table), declare it in that day's check module as `EXTRA_COLUMNS` or `EXTRA_TABLES`, so the linter knows it exists. While editing one day, `tools/validate.py --only day3 -v` checks just that day's pages and shows warnings.

### Rebrand it

- **Name and links:** the `COURSE` dictionary at the top of `tools/build_site.py`
- **Colours and fonts:** the CSS variables at the top of `site/assets/css/site.css` (`--roast-1` … `--roast-5` are the day colours, and there's a dark-mode block below)
- **Power BI report theme:** `site/downloads/bean-counter-theme.json`
- **The story:** company, store and product names live in `tools/generate_data.py`. Change them there and rebuild, and the numbers follow.

### Publish

`build_site.py` writes a static site to `docs/`. Commit it, and in the repository's GitHub settings choose **Pages → Deploy from a branch → main → /docs**. There's no server and no build step on GitHub's side.

### Keep it current

Power BI Desktop ships monthly. Once a quarter, do one lab per day on the current release and fix any menu names that have moved. Those fixes are one-line edits in `content/`. The [Setup page](start.html) says which releases the labs were written against. Update that line when you re-verify. The [Mac guide](mac.html#what-we-did-not-test) lists what the automated checks can't see.

??? instructor "If you only have four days"
    Merge Day 4 into Days 3 and 5: teach Lab 4.1 on the afternoon of Day 3 using the Day 3 measures, and fold Lab 4.2 into the capstone. Keep Day 2 whole. A bad model makes every later day harder, and it's the day learners most often say changed how they work.
