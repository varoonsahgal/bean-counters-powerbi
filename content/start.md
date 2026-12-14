---
title: Setup & downloads
nav: Setup & downloads
kicker: Before Day 1 · 20 minutes
subtitle: Install Power BI Desktop, unzip the course data to one folder, and check that everything opens. Do this before class so Day 1 starts with data, not installers.
duration: 20 min
---

## Checklist

- [ ] Windows 10/11 machine (or a Mac with one of the [test-kitchen options](mac.html))
- [ ] Power BI Desktop installed and updated to the current monthly release
- [ ] `BeanCounter.zip` downloaded and unzipped to `C:\BeanCounter\`
- [ ] Power BI Desktop opens `C:\BeanCounter\raw\stores.csv` without errors
- [ ] *(Day 5 only)* a Power BI Pro, Premium Per User or Fabric trial sign-in from your organisation

## 1. Install Power BI Desktop

Power BI Desktop is free. Use **one** of these installers:

| Option | Why choose it |
|---|---|
| **Microsoft Store** (search "Power BI Desktop") | Recommended. Updates itself every month and installs without admin rights on most machines. |
| **Download Center** `.exe` (x64) | Use this when the Store is blocked by IT. You update it yourself, so check the version before class. |

!!! warning "Not the Report Server edition"
    "Power BI Desktop optimized for Power BI Report Server" is a separate product that's a few releases behind. Several labs (DAX query view, TMDL view, user-defined functions, field parameters) assume the regular monthly Desktop.

!!! mac "On a Mac, or a Windows on Arm laptop"
    Power BI Desktop is Windows-only. On a Mac, set up a Windows VM, a cloud PC or the browser-only route **before** Day 1: the [Mac guide](mac.html) compares them. On Windows on Arm (which includes Windows VMs on Apple silicon Macs), run Windows Update until it's current before installing Power BI Desktop. Microsoft requires at least the 2025-09 cumulative update.

After installing, open **File → About** and note the version. Everyone in a class should be on the same monthly release. The labs were written against the late-2026 releases, and menu names occasionally move between versions.

??? tip "Recommended options (File → Options and settings → Options)"
    - **Global → Data Load:** turn off *Auto date/time for new files*. You'll build a proper Date table on Day 2, and auto date/time quietly adds a hidden table for every date column.
    - **Current File → Data Load:** turn off *Auto date/time* here too, because this setting is per file.
    - **Global → Preview features:** leave the defaults. The labs never need a preview feature.
    - **Global → Power Query editor:** tick *Display the Query Settings pane* and *Display the formula bar*.

## 2. Get the course data

<div class="cards">
<a class="card" href="downloads/BeanCounter.zip"><div class="card-k">Download · {{zip_mb}} MB</div><h4>BeanCounter.zip</h4><p>Raw files for Day 1, clean files for catch-up, report theme, SQL Server script.</p></a>
<a class="card" href="data.html"><div class="card-k">Reference</div><h4>Data dictionary</h4><p>Every table and column, plus a spoiler-free list of the data-quality traps.</p></a>
</div>

Unzip it so the folders look like this:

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
└── extras\               ← theme JSON, SQL Server load script
```

!!! tip "A different folder is fine"
    Every lab connects through one Power Query **parameter** called `DataFolder`. If your data lives in `D:\Training\BeanCounter\` or `\\fileserver\share\BeanCounter\`, you change the path once and every query follows. This habit also prevents the classic "it worked on my machine" error when a `.pbix` is opened on another PC.

## 3. Smoke test (2 minutes)

- [ ] Open Power BI Desktop → **Home → Get data → Text/CSV** → pick `C:\BeanCounter\raw\stores.csv`.
- [ ] The preview shows 14 rows (13 cafés plus *Bean Club Online*). Click **Cancel**. Day 1 loads it properly.

If the dialog shows garbled characters or one giant column, check that you picked the `.csv` from the `raw` folder and not the zip itself.

## 4. Accounts (Day 5)

Most of the course runs entirely in Power BI Desktop. Day 5 publishes to the Power BI service, which needs:

- a **work or school** Microsoft Entra ID account (consumer addresses like Gmail or Outlook.com can't sign up), and
- a **Pro** or **Premium Per User** license, or a workspace on **Fabric capacity** (a Fabric trial works).

!!! service "No service access? You can still do Day 5"
    Labs 5.1 (row-level security) and 5.3 (incremental refresh setup and PBIP/Git) run in Desktop. In Lab 5.2 the service steps are marked, and each one has a "watch the instructor" fallback.

## The rules of the café

1. **Every number is checkable.** Checkpoint tickets list the values you should see. They were computed independently from the data, so if yours differ, investigate before moving on.
2. **Catch up, don't fall behind.** Each day lists its catch-up files. Using them isn't cheating; it's how real teams pick up someone else's model.
3. **Solutions are folded.** Try first. Hints come before full solutions.
4. **Save often, and save copies.** `BeanCounter_Day1.pbix`, `BeanCounter_Day2.pbix`… Disk is cheap. Rebuilding a model from memory isn't.
