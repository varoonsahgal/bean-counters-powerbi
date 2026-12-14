---
title: Setup & downloads
nav: Setup & downloads
kicker: Before Day 1 · 20 minutes
subtitle: Install Power BI Desktop, unzip the course data to one folder and run a two-minute check. Do it before class, so Day 1 starts with data, not installers.
duration: 20 min
---

## Checklist

Tick these off before Day 1. Each one links to its step below.

- [ ] A **Windows 10 or 11** PC. On a Mac, set up one of the [Mac options](mac.html) first, and allow an hour for it.
- [ ] **Power BI Desktop** installed and opened once ([step 1](#1-install-power-bi-desktop), 10 min)
- [ ] **BeanCounter.zip** unzipped, so that `C:\BeanCounter\raw\` exists ([step 2](#2-get-the-course-data), 5 min)
- [ ] The **smoke test** passes: Desktop previews `stores.csv` ([step 3](#3-smoke-test-2-minutes), 2 min)
- [ ] *(Day 5 only)* A **work or school** account with Power BI Pro, Premium Per User or a Fabric trial ([step 4](#4-accounts-day-5))

## 1. Install Power BI Desktop

Power BI Desktop is free. Use **one** of these installers:

| Option | Why choose it |
|---|---|
| **Microsoft Store** (search "Power BI Desktop") | Recommended. It updates itself every month and installs without admin rights on most machines. |
| **Download Center** `.exe` (x64) | Use this when IT blocks the Store. You update it yourself, so check the version before class. |

!!! warning "Not the Report Server edition"
    "Power BI Desktop optimized for Power BI Report Server" is a separate product that runs a few releases behind. Several labs (DAX query view, TMDL view, user-defined functions, field parameters) need the regular monthly Desktop.

!!! mac "On a Mac, or a Windows on Arm laptop"
    Power BI Desktop is Windows-only. On a Mac, set up a Windows VM, a cloud PC or the browser-only route **before** Day 1. The [Mac guide](mac.html) compares them. On Windows on Arm (which includes Windows VMs on Apple silicon Macs), run Windows Update until it finds nothing more, then install Power BI Desktop. Microsoft requires at least the 2025-09 cumulative update (KB5065789).

Open Power BI Desktop once, then open **File → About** and note the version. Everyone in a class should be on the same monthly release, because menu names occasionally move between versions. The labs follow Microsoft's documentation for the late-2026 releases.

??? tip "Recommended options (File → Options and settings → Options)"
    - **Global → Power Query editor:** tick *Display the Query Settings pane* and *Display the formula bar*. Every Day 1 lab reads the formula bar.
    - **Auto date/time:** leave it alone for now. Lab 2.1 shows the hidden tables it creates, then turns it off.
    - **Global → Preview features:** leave the defaults. If your version needs a preview switch for saving projects, Lab 5.3 tells you.

## 2. Get the course data

<div class="cards">
<a class="card" href="downloads/BeanCounter.zip"><div class="card-k">Download · {{zip_mb}} MB</div><h4>BeanCounter.zip</h4><p>Raw files for Day 1, clean files for catch-up, the report theme, the Day 3 catch-up script and a SQL Server script.</p></a>
<a class="card" href="data.html"><div class="card-k">Reference</div><h4>Data dictionary</h4><p>Every table and column, plus a spoiler-free list of the data-quality traps.</p></a>
</div>

In File Explorer, right-click the zip → **Extract All…**, type `C:\` as the destination and click **Extract**. The zip already contains a `BeanCounter` folder, so you get this:

```text
C:\BeanCounter\
├── raw\                  ← Day 1 starts here (messy, as delivered)
│   ├── sales\            30 monthly POS exports … plus a surprise or two
│   ├── products.csv
│   ├── loyalty_members.csv
│   ├── budget_wide.csv
│   ├── stores.csv
│   ├── region_managers.csv
│   └── weather.csv
├── clean\                ← catch-up: the same data, already shaped
└── extras\               ← theme JSON, Day 3 catch-up script, SQL Server script, model inspector
```

!!! tip "A different folder is fine"
    Every lab connects through one Power Query **parameter** (a named setting that queries share) called `DataFolder`. If your data lives in `D:\Training\BeanCounter\` or `\\fileserver\share\BeanCounter\`, you change the path once and every query follows. The same habit prevents the classic "it worked on my machine" error when someone opens your `.pbix` on another PC.

## 3. Smoke test (2 minutes)

- [ ] Open Power BI Desktop → **Home → Get data → Text/CSV** → pick `C:\BeanCounter\raw\stores.csv`.
- [ ] The preview shows {{ans:ref_rows_stores}} rows: 13 cafés plus *Bean Club Online*. Click **Cancel**. Day 1 loads it properly.

If it doesn't work:

- **No `C:\BeanCounter\raw\` folder?** Look for a doubled folder (`C:\BeanCounter\BeanCounter\`) and move its contents up one level.
- **Garbled characters or one giant column?** You probably picked the zip, not the `.csv` inside the `raw` folder.

## 4. Accounts (Day 5)

Days 1 to 4 need only Power BI Desktop. Day 5 publishes to the Power BI service, which needs:

- a **work or school** Microsoft Entra ID account (consumer addresses like Gmail or Outlook.com can't sign up), and
- a **Pro** or **Premium Per User** licence, or a workspace on **Fabric capacity** (a Fabric trial works).

!!! service "No service access? You can still do Day 5"
    Labs 5.1 (row-level security) and 5.3 (incremental refresh and PBIP/Git) run in Desktop. Lab 5.2 has a paper track: you make the same decisions while the instructor runs the service steps on screen.

## The rules of the café

1. **Every number is checkable.** Checkpoint tickets list the values you should see. They were computed independently from the data, so if yours differ, investigate before you move on.
2. **Catch up, don't fall behind.** Each day page ends with a catch-up path. Using it isn't cheating: it's how real teams pick up someone else's model.
3. **Solutions are folded.** Try first. Hints come before full solutions.
4. **Save often, and save copies.** `BeanCounter_Day1.pbix`, `BeanCounter_Day2.pbix`… Disk is cheap. Rebuilding a model from memory isn't.
