---
title: "The Mac test kitchen"
nav: Mac test kitchen
tag: "Mac"
kicker: "Start here · Taking or teaching this course on a Mac"
subtitle: "Power BI Desktop is Windows-only. Here's how to take this course on a Mac anyway, and how every number and snippet was checked on a Mac with free tools."
---

**Taking the course?** The first half of this page is yours. Pick a way to run Power BI, set it up before Day 1, and check your own model later. **Teaching or maintaining it?** Jump to [the test kitchen](#the-test-kitchen-how-this-course-was-checked-on-a-mac).

## The short answer

| Option | Cost | What you need | Covers | Watch out for |
|---|---|---|---|---|
| **Windows 11 VM in [UTM](#option-1-a-windows-11-vm-in-utm-free)** | Free app + a Windows licence | Apple silicon Mac, **~64 GB free disk** (80 GB is comfortable), **16 GB RAM** recommended | The whole course | About an hour to set up. Power BI runs under x64 emulation. |
| **[VMware Fusion Pro](#option-2-vmware-fusion-pro-or-parallels)** | Free download (Broadcom account) + a Windows licence | Same as UTM | The whole course | Read Broadcom's licence terms for your situation |
| **[Parallels Desktop](#option-2-vmware-fusion-pro-or-parallels)** | Paid subscription (trial available) | Same as UTM | The whole course | Smoothest setup, but it costs money |
| **[Windows in the cloud](#option-3-windows-in-the-cloud)** | Usually paid by your organisation | Microsoft's *Windows App* and decent internet | The whole course, on real x64 hardware | Someone has to provision it before Day 1 |
| **[Browser only](#option-4-browser-only)** | Your organisation's licence or a Fabric trial | A **work or school** account | Most of Days 3–5, parts of Days 1–2 | No Power BI Desktop, and the cloud can't reach your Mac's folders |
| **Borrow a Windows laptop** | — | A Windows 10/11 x64 PC | Everything, natively | Bring the charger |

!!! tip "Our recommendation"
    **16 GB of RAM and 80 GB of free disk?** Use a VM. Pick UTM if you want it free and don't mind a few setup steps, or Parallels if you want it to just work.

    **Less than that?** Ask your organisation for a cloud PC, or take the browser-only route and watch the instructor's screen for the Desktop-only steps. Don't spend Day 1 fighting a VM that's short of disk space.

Check your Mac before you choose. In Terminal:

```bash
sysctl -n machdep.cpu.brand_string                                # Apple M-series = Apple silicon
echo "$(( $(sysctl -n hw.memsize) / 1073741824 )) GB RAM"
df -h / | tail -1                                                 # 4th column = free disk
```

!!! note "Intel Macs"
    On an Intel Mac, the same VM apps run regular x64 Windows, so Power BI Desktop runs natively inside the VM with no emulation. The disk and RAM advice still applies.

## Option 1 · A Windows 11 VM in UTM (free)

[UTM](https://mac.getutm.app/) is a free, open-source virtual machine app for macOS. On Apple silicon it runs the **Arm** edition of Windows 11. Windows then runs Power BI Desktop, an x64 app, through its built-in x64 emulation. Microsoft doesn't ship a native Arm64 build of Power BI Desktop. Its October 2025 release notes say it's supported on Windows on Arm with the **2025-09 cumulative update (KB5065789)** or later.

### What you need

- An Apple silicon Mac (M1 or later) on a current macOS
- **64 GB of free disk** at the very least (Windows 11's minimum), plus room for Power BI and the {{ans:mac_data_mb}} MB of course data. Aim for 80 GB.
- **8 GB of RAM for the VM**, which in practice means a 16 GB Mac. An 8 GB Mac will run it, slowly.
- A **Windows 11 licence** to activate. Your organisation may have one for you.

### Set it up (about an hour, mostly waiting)

- [ ] Download UTM from [mac.getutm.app](https://mac.getutm.app/) (free) and drag it to Applications. *(The Mac App Store version is the same app, for a small fee that supports the developers.)*
- [ ] Download the **Windows 11 Arm64 ISO** from Microsoft's [Download Windows 11 for Arm-based PCs](https://www.microsoft.com/software-download/windows11arm64) page. Its download link expires after 24 hours.
- [ ] In UTM: **Create a New Virtual Machine → Virtualize → Windows**. Tick **Install Windows 10 or higher**. Leave **Install drivers and SPICE tools** ticked so UTM fetches its guest tools. Browse to the ISO as the boot image.
- [ ] Hardware: **8192 MB** memory and **4** CPU cores (or half of your Mac's cores). Storage: **80 GB**. The disk file only grows as Windows uses it.
- [ ] Skip the shared directory for now (see the tip below). Name the VM `Bean Counter` and save.
- [ ] Start the VM. When it says *Press any key to boot from CD or DVD*, press a key **quickly**. If you miss it, restart the VM.
- [ ] Install Windows as usual. If setup stops on a network screen with no network, the guest drivers are missing. Press ++shift+f10++ (++shift+fn+f10++ on most Mac keyboards) to open a command prompt, run the guest tools installer from the mounted drive, close the prompt and carry on.
- [ ] Once you reach the desktop, install the UTM guest tools if setup didn't. They provide display resizing, clipboard sharing and the network driver.
- [ ] Run **Windows Update** until it finds nothing more. That brings you past the cumulative update Power BI needs on Arm.
- [ ] Open the **Microsoft Store**, search for **Power BI Desktop** and install it. Launch it once: the first start under emulation is slow.
- [ ] In the VM's browser, open this site's [Setup page](start.html), download `BeanCounter.zip`, unzip it to `C:\BeanCounter\` and run the 2-minute smoke test.

!!! tip "Keep the course data inside the VM"
    Put `BeanCounter` on the VM's own `C:\` drive. A Mac folder shared into the VM shows up as a network location. Power Query can read it, but it's slower, and your `DataFolder` parameter ends up pointing at a network path that won't exist on anyone else's machine. Copying the zip in is simpler.

### Make it pleasant

- **Close the heavy Mac apps** (browsers with 40 tabs, video calls you're not in) while the VM runs.
- **Take a snapshot** once Windows and Power BI are installed. In UTM, shut the VM down and duplicate it. If Day 3 goes sideways, you can roll back in a minute.
- **Display:** use full screen. If text is tiny or huge, set Windows display scaling to 125–150%.
- **Keyboard:** inside Windows, shortcuts use ++ctrl++, not ++cmd++. The Mac ++cmd++ key acts as the Windows key.
- **Less background work:** under **File → Options and settings → Options → Current File → Data Load**, turn off *Allow data preview to download in the background*. Background work costs more under emulation.

### Known quirks under emulation

Community reports from Windows on Arm, on Mac VMs and Arm laptops alike, mention three things. First launches are slow, refreshes are slower than on a comparable x64 PC, and some visuals occasionally won't render ("Error fetching data for this visual"). The usual fix is the boring one: update Windows, then update Power BI Desktop. If a visual still misbehaves, save, close and reopen the file. If that doesn't help, tell the instructor and pair with a neighbour for that step. You can read every checkpoint number off a table visual, so a fussy chart never blocks you.

## Option 2 · VMware Fusion Pro or Parallels

The steps match UTM's: an Arm64 Windows 11 VM, Windows Update, then Power BI from the Store, with the same disk and RAM budget.

- **VMware Fusion Pro** is a free download from Broadcom (you need a free Broadcom account). Broadcom's knowledge base describes it as free for personal, educational and commercial use since November 2024, but earlier announcements said otherwise. If you're using it for work, read the current terms.
- **Parallels Desktop** is paid. Its setup assistant can download and install Windows 11 for you, and Parallels publishes a knowledge-base article about installing Power BI in Windows 11 on Apple silicon. It has the smoothest graphics and Mac integration of the three.

## Option 3 · Windows in the cloud

If your organisation already has **Windows 365** (Cloud PCs) or **Azure Virtual Desktop**, ask for a desktop with Power BI Desktop installed. Connect from your Mac with Microsoft's free **Windows App** from the Mac App Store. Power BI then runs on real x64 hardware, with nothing on your Mac's disk.

A plain **Azure virtual machine** works too: Windows 11 or Windows Server, with 4 vCPUs and 16 GB of RAM, reached through the same Windows App. It's billed by the hour, so **stop (deallocate) it** when class ends. Training providers often supply browser-based lab VMs. If you have one of those, use it and skip this page.

## Option 4 · Browser only

You need a **work or school** account and a Power BI Pro, Premium Per User or Fabric (trial) licence. With those, a surprising amount of this course runs in a browser on any Mac. Consumer accounts such as Gmail can't sign up for Power BI.

| Day | What works in the browser | Gaps and workarounds |
|---|---|---|
| **1 · Connect & shape** | **Power Query Online** in a Dataflow Gen2 (Fabric) has the transformations from Labs 1.1–1.3. **Step folding indicators** make Lab 1.4 Track C a browser lab. | The cloud can't see your Mac's folders. Upload the raw files to OneDrive/SharePoint or a Lakehouse, and connect to that instead of using the Folder connector. |
| **2 · Model** | **Editing semantic models in the browser**: relationships, properties, hiding fields, DAX calculated tables such as the Date table | No DAX Studio or VertiPaq Analyzer. If you can get a `.pbix`, the [inspector](#self-check-a-pbix-on-your-mac) shows sizes and cardinality. |
| **3 · DAX** | Measures in web modelling, and **DAX query view on the web** (**Write DAX queries** on the semantic model) | Needs write permission and the workspace setting that allows editing data models in the service. Web queries aren't saved when you close them. |
| **4 · Visualize** | Creating and editing reports: visuals, formatting, themes, drill-through, tooltips, bookmarks | Some Desktop panes look different or aren't there. If you can't find Performance Analyzer, follow along on the instructor's screen. |
| **5 · Publish** | Workspaces, apps, sharing, refresh settings, testing RLS roles: the service is Day 5's native home | An incremental refresh policy and PBIP/TMDL files are Desktop-first. TMDL view on the web is in preview. |

!!! service "Getting an account for the browser route"
    Ask your Power BI admin first. Many tenants let users start a **Fabric trial** from the account manager in the service, which gives you a trial capacity to work in. Some tenants switch that off. A Gmail or Outlook.com address won't work.

## SQL Server on a Mac (Lab 1.4, Track A)

Lab 1.4's Track A uses SQL Server to show query folding against a real database. On a Mac, that's the fragile part of the course:

- Microsoft's SQL Server container images are x64 only. On Apple silicon, Docker runs them through Rosetta (**Docker Desktop → Settings → General → Use Rosetta for x86_64/amd64 emulation on Apple Silicon**).
- In late 2025, community reports described **macOS 26 Tahoe breaking SQL Server 2025 containers** under Rosetta. Workarounds have been shared since, but it's not something to debug at 3:45 pm on Day 1.
- Even when the container runs, Power BI Desktop lives inside your VM, so it has to reach SQL Server across the VM's network. The load script's `C:\BeanCounter\…` paths also need changing for a Linux container.

**Take Track B or C instead.** Track B uses a public OData feed and works in Power BI Desktop in your VM. Track C uses the step folding indicators in Power Query Online, entirely in the browser. Both teach the same lesson. Instructors who want Track A for everyone can host one SQL Server for the class.

!!! note "What we checked here"
    For this course, the T-SQL load script was syntax-checked with sqlglot on a Mac. We didn't run SQL Server in Docker for it, so treat the bullets above as reported experience, not a tested recipe.

## Self-check a .pbix on your Mac

Built your model in a VM, a cloud PC or at work? Copy the `.pbix` to your Mac and let the inspector mark it against the course model. Instructors can use it the same way on a pile of submissions. `inspect_pbix.py` is in the zip's `extras\` folder and in the [course repository](https://github.com/varoonsahgal/bean-counters-powerbi). Then, in Terminal:

```bash
python3 -m venv ~/pbix-tools && ~/pbix-tools/bin/pip install pbixray
~/pbix-tools/bin/python inspect_pbix.py BeanCounter_Day2.pbix                   # what's inside
~/pbix-tools/bin/python inspect_pbix.py BeanCounter_Day2.pbix --rubric --day 2 --data ~/BeanCounter/clean
```

Without `--rubric` you get the model report:

- tables with row counts and sizes
- the **largest columns by VertiPaq storage** (Lab 2.3's diet, made visible)
- relationships, in the direction filters flow
- measures, calculated columns and user-defined functions
- the M behind each table

`--json` gives the same report as JSON, for scripts.

`--rubric` runs {{ans:mac_rubric_checks}} checks for a finished Day 5 model, and fewer for `--day 2` or `--day 3`. A Day 2 model with two classic mistakes looks like this (trimmed):

```text
RUBRIC · Bean Counter model, through Day 2
  tables
    ✔ PASS  Sales present, {{ans:d1_rows_clean}} rows (matches the clean files)
    ✔ PASS  Budget present, {{ans:d1_budget_rows_long}} rows (matches the clean files)
    …
  dates
    ▲ WARN  3 auto date/time tables found: turn off Auto date/time (File → Options → Current file → Data load)
    ✔ PASS  Date is marked as a date table
    ✔ PASS  Date[Date] runs 2024-01-01 → 2026-12-31, {{ans:mac_date_days}} days, contiguous, covers every order and ship date
  relationships
    ✔ PASS  Sales[OrderDate] ↔ Date[Date] (M:1, active)
    ✖ FAIL  Sales[ShipDate] ↔ Date[Date] should be inactive
    …
  score 19.5/21  (93%)  ·  1 fail · 1 warn
```

It also flags combined date-time columns in `Sales`, visible foreign keys, any bidirectional relationship, and, from Day 3 on, missing core measures. It can't see report pages, or a model saved without data.

## PBIP and TMDL are plain text

On Day 5 you save the model as a **Power BI Project** (`.pbip`). That's a folder, not a binary file. It holds the report in the PBIR format (the default since 2026) and the semantic model as **TMDL** (Tabular Model Definition Language) text files. Open the folder in **VS Code on your Mac** to read every measure, diff two versions, or review a teammate's change in Git:

```text
BeanCounter.pbip
BeanCounter.Report/
    definition/            pages and visuals as JSON (PBIR)
BeanCounter.SemanticModel/
    definition/
        model.tmdl
        relationships.tmdl
        tables/
            Sales.tmdl
            _Measures.tmdl
```

```tmdl
table _Measures

	measure 'Net Sales' = [Gross Sales] - [Discounts]
		displayFolder: Sales

	measure 'Avg Ticket' = DIVIDE ( [Net Sales], [Orders] )
		displayFolder: Sales
```

Microsoft's TMDL extension for VS Code adds syntax highlighting. You can edit TMDL on the Mac, too. Desktop picks up the change the next time it opens the project, so keep edits small and commit before you start.

## The test kitchen: how this course was checked on a Mac

The course was written on a Mac, and a course with hundreds of numbers drifts the moment anyone edits anything. So instead of trusting screenshots, every build runs a set of free, open-source checks that prove what a Mac *can* prove.

<div class="kpis">
<div class="kpi"><div class="v">{{report:answers_used}}</div><div class="l">checkpoint numbers recomputed by a DuckDB "DAX twin"</div></div>
<div class="kpi"><div class="v">{{report:tests_passed}}/{{report:tests}}</div><div class="l">data and Power Query replay tests passed</div></div>
<div class="kpi"><div class="v">{{report:dax_ok}}/{{report:dax}}</div><div class="l">DAX snippets linted against the model</div></div>
<div class="kpi"><div class="v">{{report:m_ok}}/{{report:m}}</div><div class="l">M snippets parsed by Microsoft's M parser</div></div>
<div class="kpi"><div class="v">{{report:sql_ok}}/{{report:sql}}</div><div class="l">T-SQL blocks and scripts parsed</div></div>
</div>

*Last run {{report:generated}}, in {{report:seconds}} seconds. The build refuses to publish the site unless every check is green.*

### The six tools

| Tool | What it does | What it catches | What it can't catch |
|---|---|---|---|
| **DuckDB "DAX twin"** (`tools/checks/`) | Loads the clean CSVs into [DuckDB](https://duckdb.org/) as the same star schema, then recomputes every checkpoint number in SQL, written independently of the DAX in the labs | A wrong number on a checkpoint ticket, or an answer key that disagrees with the data | Whether the lab's DAX is written well. It proves the *target*, and a learner whose DAX misses the target sees a different number. |
| **pandas Power Query replay** (`checks/day1.py`) | Re-implements the Lab 1.1–1.3 steps in pandas against the *raw* files and compares the result with the clean files, row for row | A lab step that wouldn't produce the clean data, such as a de-duplication that keeps the wrong row or a date parsed in the wrong locale | Power Query-specific behaviour, such as type inference or the UI's choice of M function |
| **Microsoft's M parser** (`tools/mlint`) | Runs Microsoft's open-source [`@microsoft/powerquery-parser`](https://github.com/microsoft/powerquery-parser) over every `m` block | Syntax errors: a missing comma, an unbalanced `let … in`, a stray bracket | Unknown functions, runtime errors, or a column renamed two steps earlier |
| **DAX linter** (`tools/validate.py`) | Checks every `dax` block for balanced brackets, known function names, and that every `'Table'[Column]` and `[Measure]` exists in the course model | Typos in names, references to columns the model doesn't have, functions that don't exist | Evaluation. It doesn't run DAX, so a subtle filter-context bug passes. |
| **[sqlglot](https://github.com/tobymao/sqlglot)** | Parses every `sql` block and `sql/load_beancounter.sql` as T-SQL | Syntax errors in the optional SQL Server track | Whether it runs on *your* SQL Server |
| **pbixray inspector** (`tools/inspect_pbix.py`) | Reads the data model inside a real `.pbix` with the open-source [pbixray](https://pypi.org/project/pbixray/) library: tables, row counts, VertiPaq column sizes, relationships, measures, M | Model-design problems in a file someone built in Desktop | The report pages and visuals |

Here's what a twin looks like. Each `tools/checks/dayN.py` returns named answers, and the pages quote them by name. For example, the FY26 Net Sales on a checkpoint ticket (**{{ans:core_net_fy26}}**) comes from this query, not from someone typing a number (simplified):

```python
def answers(con):
    net_fy26 = one(con, """
        select sum(Quantity * UnitPrice - DiscountAmount)   -- Net Sales, written in SQL
        from s                      -- sales joined to products, stores and the Date table
        where FY = 'FY2026'         -- fiscal year: July 2025 to June 2026
    """)
    return {"core_net_fy26": (net_fy26, "money")}
```

A page then says <code>&#123;&#123;ans:core_net_fy26&#125;&#125;</code>, and the build fills in the value. Change the data generator's seed and every number in the course updates on the next build. Mistype a key and the build stops.

### Run it yourself

All of this runs on macOS, Linux or Windows. You need Python 3.11+ and Node 18+.

```bash
git clone https://github.com/varoonsahgal/bean-counters-powerbi.git
cd bean-counters-powerbi
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt   # duckdb pandas markdown pymdown-extensions pygments jinja2 sqlglot pbixray
(cd tools/mlint && npm install)            # Microsoft's Power Query M parser
.venv/bin/python tools/generate_data.py    # writes data/raw and data/clean (seeded: same seed, same numbers)
.venv/bin/python tools/validate.py         # the test kitchen
.venv/bin/python tools/build_site.py       # validates, then builds this site into docs/
```

A green run looks like this, with the live numbers from the latest build:

```text
☕ Bean Counters test kitchen  ({{report:seconds}}s)
  answers computed : {{report:answers}} ({{report:answers_used}} used in content)
  data tests       : {{report:tests_passed}}/{{report:tests}} passed
  DAX blocks       : {{report:dax_ok}}/{{report:dax}} clean, {{report:dax_warnings}} warnings
  M blocks         : {{report:m_ok}}/{{report:m}} parse
  SQL blocks/files : {{report:sql_ok}}/{{report:sql}} parse
  RESULT: ALL GREEN
```

A red run tells you where to look (this one is an illustration, not a real run):

```text
  ✗ TEST  day1: members de-dupe matches the clean file   12 member ids differ
  ✗ LINT  lab-3-2.md:88: unknown column/measure 'Sales'[Qty]
  ✗ content uses unknown answer keys: d3_top_store
  RESULT: FAIL
```

Add `-v` to see DAX warnings, such as a `[Measure]` the linter can't resolve. Authors working on one day can run `tools/validate.py --only day3` to check just that day's pages.

## What we did NOT test

A test kitchen is only useful if it's honest about its limits:

- **Power BI Desktop itself.** We didn't open it to write this course. Menu paths, button names and CodeLens labels (such as *Update model: Add new measure*) come from Microsoft's documentation as of December 2026, not from clicking through. Desktop ships monthly and labels move. If your screen differs, look nearby.
- **Visuals.** Nothing was rendered: themes, formatting, bookmarks, field parameters, tooltips, mobile layout. The report theme was validated as JSON, not applied.
- **DAX evaluation.** The linter proves syntax and names, and the twin proves the numbers the labs aim for. The VertiPaq engine never ran our DAX. In class, the checkpoint number is what catches a context bug.
- **M evaluation.** Every snippet parses, and the Day 1 logic is replayed in pandas. Parsing can't catch errors that only happen when a query runs, such as a column renamed two steps earlier.
- **The service.** Publishing, apps, RLS in the service, gateways, scheduled and incremental refresh, deployment pipelines and Git integration come from Microsoft Learn. None of it was exercised end to end.
- **The inspector on a Bean Counter model.** `inspect_pbix.py` was tested on real `.pbix` files from another course and on a synthetic copy of the Bean Counter model. It wasn't tested on a Bean Counter model built in Desktop, because we had no Desktop to build one.

If something on screen disagrees with a page, the fix is usually one line in `content/`. Please open an issue on the [repository](https://github.com/varoonsahgal/bean-counters-powerbi).

## Sources

- Microsoft Learn: [Get Power BI Desktop](https://learn.microsoft.com/power-bi/fundamentals/desktop-get-the-desktop) (requirements, including Windows on Arm)
- Microsoft: [Download Windows 11 for Arm-based PCs](https://www.microsoft.com/software-download/windows11arm64)
- UTM: [mac.getutm.app](https://mac.getutm.app/) and its [Windows guide](https://docs.getutm.app/guides/windows/)
- Broadcom: [Download and license VMware Desktop Hypervisor (Fusion Pro and Workstation Pro)](https://knowledge.broadcom.com/external/article/368667)
- Parallels: [Install Power BI in Windows 11 on a Mac with Apple silicon](https://kb.parallels.com/129794/)
- Microsoft Learn: [DAX query view](https://learn.microsoft.com/power-bi/transform-model/dax-query-view) (including the web version)
- Microsoft Learn: [Step folding indicators in Power Query Online](https://learn.microsoft.com/power-query/step-folding-indicators)
- Microsoft Learn: [Sign up for Power BI as an individual](https://learn.microsoft.com/power-bi/fundamentals/service-self-service-signup-for-power-bi) and the [Fabric trial](https://learn.microsoft.com/fabric/fundamentals/fabric-trial)
- Community report: [macOS Tahoe breaks SQL Server on Docker containers on Apple silicon](https://bornsql.ca/blog/macos-tahoe-breaks-sql-server-on-docker-containers-on-apple-silicon/)
- Tools: [DuckDB](https://duckdb.org/) · [pbixray](https://pypi.org/project/pbixray/) · [sqlglot](https://github.com/tobymao/sqlglot) · [Power Query parser](https://github.com/microsoft/powerquery-parser)
