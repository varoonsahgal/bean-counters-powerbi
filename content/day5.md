---
title: "Day 5 · The Café"
nav: Day 5 overview
tag: "D5"
kicker: "Day 5 · Publish, secure & scale · Espresso"
subtitle: "A great roast is wasted if it never leaves the roastery. Today you secure the model, share it, keep it fresh, put it in Git, and present FY26 to the board."
duration: 6.5 hours
---

## Today at a glance

<ul class="agenda">
<li><span class="t">09:00 – 09:40</span><span class="a"><a href="#workspaces-apps-and-sharing">Workspaces, apps &amp; sharing</a></span><span class="d">Workspace roles, apps and audiences, the ways to share (and the one never to use), licensing recap</span></li>
<li><span class="t">09:40 – 10:00</span><span class="a"><a href="#row-level-and-object-level-security">Row-level &amp; object-level security</a></span><span class="d">Roles, static vs dynamic filters, USERPRINCIPALNAME(), who RLS does and doesn't apply to</span></li>
<li><span class="t">10:00 – 10:55</span><span class="a"><a href="lab-5-1.html">Lab 5.1 · Staff only</a></span><span class="d">Static roles, a dynamic security table, testing with View as, and what RLS leaves exposed</span></li>
<li class="brk"><span class="t">10:55 – 11:10</span><span class="a">Break</span></li>
<li><span class="t">11:10 – 11:40</span><span class="a"><a href="#keeping-it-fresh">Keeping it fresh</a></span><span class="d">Scheduled refresh, gateways, credentials and privacy levels, incremental refresh</span></li>
<li><span class="t">11:40 – 12:25</span><span class="a"><a href="lab-5-2.html">Lab 5.2 · Opening the doors</a></span><span class="d">Publish, a workspace, an app with two audiences, refresh and endorsement (service or paper track)</span></li>
<li class="brk"><span class="t">12:25 – 13:10</span><span class="a">Lunch</span></li>
<li><span class="t">13:10 – 13:40</span><span class="a"><a href="#scaling-up">Scaling up</a></span><span class="d">Layered architecture, dataflows, deployment pipelines, PBIP, TMDL and Git</span></li>
<li><span class="t">13:40 – 14:30</span><span class="a"><a href="lab-5-3.html">Lab 5.3 · The night shift</a></span><span class="d">Incremental refresh on a folder of files, then the model as code in Git</span></li>
<li class="brk"><span class="t">14:30 – 14:40</span><span class="a">Break</span></li>
<li><span class="t">14:40 – 16:05</span><span class="a"><a href="capstone.html">Capstone · FY26 Year in Review</a></span><span class="d">Build the board pack from the model you've made all week</span></li>
<li><span class="t">16:05 – 16:35</span><span class="a"><a href="capstone.html#presentation-format">Capstone presentations</a></span><span class="d">Five minutes each: the story, the demo, the finding</span></li>
<li><span class="t">16:35 – 16:45</span><span class="a"><a href="#knowledge-check">Knowledge check &amp; farewell</a></span></li>
</ul>

By the end of today you can:

- build static and dynamic row-level security, test it as another user, and name what it does *not* protect ([Lab 5.1](lab-5-1.html))
- give each kind of user the right workspace role, app audience or sharing method, and explain why *Publish to web* is never the answer for internal data ([Lab 5.2](lab-5-2.html))
- decide whether a refresh needs a gateway, and plan a schedule that fits your licence ([Lab 5.2](lab-5-2.html))
- set up incremental refresh, even on a folder of files that can't fold ([Lab 5.3](lab-5-3.html))
- save a model as a Power BI Project (PBIP), read its TMDL, and track changes in Git ([Lab 5.3](lab-5-3.html))
- present an evidence-based story from a model you built yourself ([Capstone](capstone.html))

Today's work moves between four places. Each step in the labs says which one it's in.

| Where | What you do there today | What you need |
|---|---|---|
| **Power BI Desktop** | Security roles and *View as* (Lab 5.1), publishing (Lab 5.2), the incremental refresh policy and the PBIP save (Lab 5.3), the capstone | Windows, or your Windows VM |
| **TMDL view** (inside Desktop) | Object-level security (Lab 5.1) | Desktop |
| **Power BI service** (a browser) | Role membership, the app, refresh settings, endorsement, subscriptions (Lab 5.2) | A work or school account with Pro, PPU or a trial. No account? Lab 5.2 has a paper track. |
| **VS Code and Git** | Reading and diffing the model as text (Lab 5.3) | Any computer, including a Mac |

## Workspaces, apps and sharing

Until now everything has lived in one `.pbix` file on your machine. Publishing copies the **semantic model** and the **report** into a **workspace**, a shared container in the Power BI service. There, other people can use them, and the model can refresh on a schedule.

### Workspaces and roles

*My workspace* is your private sandbox. Never share production content from it: it belongs to one person and leaves with them. Real work goes into a shared **workspace**, and everyone in it has one of four roles:

| Role | Can view & interact | Create, edit, delete content | Publish or update the app | Add people | Manage the workspace |
|---|---|---|---|---|---|
| **Viewer** | ✅ (with RLS applied) | ❌ | ❌ | ❌ | ❌ |
| **Contributor** | ✅ | ✅ | Only if an admin allows it | ❌ | ❌ |
| **Member** | ✅ | ✅ | ✅ | ✅ (Member and below) | ❌ |
| **Admin** | ✅ | ✅ | ✅ | ✅ | ✅ (settings, delete) |

!!! pitfall "Workspace roles are for builders, not readers"
    Giving fifty store managers the *Member* role so they can "see the report" also lets them edit and delete it. It also **switches off row-level security for them**: RLS only applies to people with read-only access. Readers belong in the **app**, or at most in the *Viewer* role.

### Apps and audiences

An **app** is the front door: a read-only package of chosen reports from one workspace, with its own navigation. Changes reach readers only when you republish it. One app can have several **audiences**, each seeing a different part of the content. For example, *Executives* see every page while *Store Managers* see only the store pages.

Audiences control **which content** someone sees. **RLS** controls **which rows**. You'll usually need both.

### Ways to share, ranked

| Method | Good for | Watch out for |
|---|---|---|
| **App** (with audiences) | Most consumers. It's versioned and curated. | One app per workspace; you republish to push changes |
| **Workspace access** | The people who build and maintain content | See the pitfall above |
| **Direct share / share link** | One report for a few colleagues, quickly | Easy to lose track of who has access; links can be set to *people in your organization* |
| **Embed** in Teams or SharePoint | Putting reports where people already work | Still needs licences; access is still checked |
| **Analyze in Excel / build from the model** | Analysts reusing the certified model | Needs *Build* permission on the semantic model |
| **Publish to web** | Genuinely public data only | ⚠️ **Anyone on the internet** can see it, with no sign-in. It doesn't support RLS. Most tenants disable it. |

!!! danger "Publish to web is not a sharing feature"
    It creates a public URL and embed code. Search engines can find it, and people forward it. If an executive asks for "a link I can send to the board", the answer is the app, or an export with a sensitivity label. Never use Publish to web.

### Licensing, one more time

Sharing is where licences bite:

- **Everyone needs a work or school account.** The service doesn't accept personal Gmail or Outlook.com addresses.
- **Pro** (list price $14 per user per month since April 2025): share and collaborate with other Pro users.
- **Premium Per User** ($24 per user per month): Premium features such as more refreshes, deployment pipelines and larger models, shared with other PPU users.
- **Fabric capacity (F SKUs)**: the organisation pays for compute. On **F64 and above**, people with a *free* licence can view content in workspaces on that capacity. Smaller F SKUs still need Pro for viewers.

### Trust signals: endorsement and labels

- **Endorsement** tells people which semantic model to build on. *Promoted* means the owner thinks it's ready. *Certified* means a person your admins have authorised has checked it.
- **Sensitivity labels** (from Microsoft Purview) classify content, for example *Confidential*. The label travels with exports to Excel, PowerPoint and PDF.

## Row-level and object-level security

**Row-level security (RLS)** is a filter the engine applies *before* any measure runs, for everyone in a **role**. It isn't a visual-level filter that someone could clear. It's part of the model.

- A **role** has one DAX filter per table, an expression that returns TRUE for the rows a member may see. For example, on `Stores`: `[Region] = "Northwest"`.
- The filter then **flows along relationships** like any other filter. Filter `Stores`, and `Sales` and `Budget` follow, because `Stores` filters both. Tables "upstream" of the filter, such as `Members` or `Products`, are **not** filtered unless a relationship carries the filter to them.
- **Static RLS** hard-codes values, which means one role per region. **Dynamic RLS** uses one role whose filter compares a column with `USERPRINCIPALNAME()`, the signed-in user's email-style sign-in name. A small **security table** (`RegionManagers`) maps people to regions.
- You **test** in Desktop with **Modeling → View as**, either as a role or as another user. In the service you add people or security groups to roles on the semantic model's **Security** page.

RLS applies to **Viewers and app users**. Workspace Admins, Members and Contributors can edit the model, so they always see everything. Check your security as a test Viewer, not as yourself.

**Object-level security (OLS)** hides whole tables or columns from a role. For that role the object behaves as if it doesn't exist, and any visual that uses it shows an error. Desktop has no OLS dialog. You define it in **TMDL view** or with an external tool such as Tabular Editor. Lab 5.1 hides `Members[Email]` this way.

## Keeping it fresh

An imported model is a snapshot, so it needs a **refresh** to see new data.

| Refresh option | How often | Notes |
|---|---|---|
| **Scheduled** | Up to **8 a day** on Pro; up to **48 a day** on PPU, Premium or Fabric capacity | Set on the semantic model's settings page, along with failure notifications |
| **On demand** | When you click *Refresh now* | Same daily limits as scheduled refresh |
| **Automated** | Triggered by a pipeline, Power Automate or the REST API | Good for "refresh after the warehouse load finishes" |

A refresh that runs too long is cancelled: after **2 hours** on shared (Pro) capacity, or 5 hours on Premium. That's one more reason to make refreshes small.

### Gateways

The service runs in Microsoft's cloud. It can't see `C:\BeanCounter` on your laptop or a SQL Server in your office. An **on-premises data gateway** is a small Windows service that sits inside your network and carries refresh queries across.

| Source | Gateway needed? |
|---|---|
| Files in SharePoint or OneDrive for work | No, because they're cloud sources |
| Azure SQL, Snowflake, Databricks and other cloud databases | Usually no (unless private networking blocks the service) |
| SQL Server in your own data centre | **Yes** |
| Files on a local disk or file share (`C:\BeanCounter`, `\\server\share`) | **Yes**, and the gateway machine must be switched on and able to reach the path |

**Standard mode** is the shared gateway that IT runs. It serves many users and data sources, and supports DirectQuery. **Personal mode** runs as one person on their own PC, for import refresh only. It's fine for learning but fragile in production: the refresh fails whenever the laptop is closed.

Each connection also needs **credentials**, stored in the service, and a **privacy level** (*Private*, *Organizational* or *Public*). Privacy levels stop Power Query from sending data from a private source into a query against another source. A `Formula.Firewall` error means one query combines two sources whose privacy levels don't allow it.

### Incremental refresh

On a big table, reloading every row every night is wasteful, because last year's sales don't change. **Incremental refresh** splits a table into **partitions** by date. Old partitions are kept as they are, and only the recent ones are reloaded.

The recipe is always the same:

1. Two parameters named exactly **`RangeStart`** and **`RangeEnd`** (case-sensitive), both of type **Date/Time**.
2. A filter step that keeps rows where the date is `>= RangeStart` and `< RangeEnd`. It must be a `Table.SelectRows` filter, which is what *Filter rows* writes. Use `>=` on one end and `<` on the other, or rows on the boundary land in two partitions.
3. A **policy** on the table, for example *keep 3 years, refresh the last 1 month*.
4. **Publish.** The first refresh in the service builds the partitions and loads the history. Later refreshes reload only the recent window.

On a database the filter **folds**: Power Query turns it into a `WHERE` clause, so each partition asks only for its own rows. A query that doesn't fold still works, but each partition then reads *everything* and throws most of it away. Files never fold, so in [Lab 5.3](lab-5-3.html) you'll filter the **file list** by the month in each file name *before* combining. A nightly refresh then opens one file instead of thirty, about {{ans:d5_ir_refresh_pct}} of the rows.

Incremental refresh works on Pro. The optional *real-time DirectQuery partition* needs Premium, PPU or Fabric capacity.

## Scaling up

### Layers, not one giant file

As a BI estate grows, the healthiest shape is **layered**:

- **Bronze**: raw data, landed as delivered (your `raw\` folder).
- **Silver**: cleaned and conformed tables (your `clean\` folder, or a warehouse or lakehouse). In Fabric, **Dataflows Gen2** run Power Query in the cloud and write the results to a lakehouse or warehouse, so the Day 1 cleaning is done *once* and reused by many models.
- **Gold**: a few **shared, endorsed semantic models**. Report authors connect *live* to them and add pages, not new copies of the data.

This is Roche's Maxim from Day 1 at organisation scale: clean upstream, model once, report many times.

### Dev, test, prod

<figure class="diagram">
<svg viewBox="0 0 760 270" role="img" aria-label="Power BI Desktop saves a PBIP project to a Git repository. The Dev workspace syncs with Git. A deployment pipeline promotes content from Dev to Test to Prod, where an app serves two audiences. Below, an on-premises data gateway carries refresh queries from the service to local files and SQL Server.">
<defs><marker id="ar5" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--muted)"/></marker></defs>
<rect x="8" y="22" width="122" height="96" rx="12" fill="var(--surface)" stroke="var(--line-2)"/>
<text x="69" y="48" text-anchor="middle" font-weight="700" font-size="13" fill="var(--ink)">Desktop</text>
<text x="69" y="70" text-anchor="middle" font-size="11" fill="var(--ink-2)">BeanCounter.pbip</text>
<text x="69" y="88" text-anchor="middle" font-size="11" fill="var(--ink-2)">TMDL + PBIR</text>
<text x="69" y="106" text-anchor="middle" font-size="11" fill="var(--ink-2)">files you can diff</text>
<rect x="8" y="150" width="122" height="62" rx="12" fill="var(--surface-2)" stroke="var(--line-2)"/>
<text x="69" y="176" text-anchor="middle" font-weight="700" font-size="13" fill="var(--ink)">Git repo</text>
<text x="69" y="196" text-anchor="middle" font-size="10" fill="var(--ink-2)">GitHub / Azure DevOps</text>
<path d="M69 120V146" stroke="var(--muted)" stroke-width="2" marker-end="url(#ar5)"/>
<text x="76" y="138" font-size="10" fill="var(--muted)">commit</text>
<rect x="160" y="10" width="440" height="140" rx="16" fill="none" stroke="var(--copper)" stroke-dasharray="6 5"/>
<text x="176" y="32" font-size="11" font-weight="700" letter-spacing="1.5" fill="var(--copper)">POWER BI SERVICE · DEPLOYMENT PIPELINE</text>
<rect x="178" y="50" width="118" height="80" rx="12" fill="var(--surface)" stroke="var(--line-2)"/>
<text x="237" y="78" text-anchor="middle" font-weight="700" font-size="13" fill="var(--ink)">Dev</text>
<text x="237" y="98" text-anchor="middle" font-size="11" fill="var(--ink-2)">workspace</text>
<text x="237" y="116" text-anchor="middle" font-size="11" fill="var(--ink-2)">synced to Git</text>
<rect x="320" y="50" width="118" height="80" rx="12" fill="var(--surface)" stroke="var(--line-2)"/>
<text x="379" y="78" text-anchor="middle" font-weight="700" font-size="13" fill="var(--ink)">Test</text>
<text x="379" y="98" text-anchor="middle" font-size="11" fill="var(--ink-2)">real data,</text>
<text x="379" y="116" text-anchor="middle" font-size="11" fill="var(--ink-2)">real users try it</text>
<rect x="462" y="50" width="118" height="80" rx="12" fill="var(--surface)" stroke="var(--sage)" stroke-width="2"/>
<text x="521" y="78" text-anchor="middle" font-weight="700" font-size="13" fill="var(--ink)">Prod</text>
<text x="521" y="98" text-anchor="middle" font-size="11" fill="var(--ink-2)">certified model</text>
<text x="521" y="116" text-anchor="middle" font-size="11" fill="var(--ink-2)">scheduled refresh</text>
<path d="M298 90H316M440 90H458" stroke="var(--muted)" stroke-width="2" marker-end="url(#ar5)"/>
<text x="307" y="146" text-anchor="middle" font-size="10" fill="var(--muted)">deploy</text>
<text x="449" y="146" text-anchor="middle" font-size="10" fill="var(--muted)">deploy</text>
<path d="M132 181C150 181 160 160 200 134" stroke="var(--muted)" stroke-width="2" fill="none" marker-end="url(#ar5)"/>
<text x="150" y="168" font-size="10" fill="var(--muted)">sync</text>
<rect x="628" y="30" width="124" height="120" rx="12" fill="var(--surface-2)" stroke="var(--line-2)"/>
<text x="690" y="56" text-anchor="middle" font-weight="700" font-size="13" fill="var(--ink)">App</text>
<text x="690" y="82" text-anchor="middle" font-size="11" fill="var(--ink-2)">Audience: Execs</text>
<text x="690" y="102" text-anchor="middle" font-size="11" fill="var(--ink-2)">Audience: Store</text>
<text x="690" y="118" text-anchor="middle" font-size="11" fill="var(--ink-2)">Managers</text>
<text x="690" y="138" text-anchor="middle" font-size="10" fill="var(--muted)">+ RLS on the model</text>
<path d="M582 90H624" stroke="var(--muted)" stroke-width="2" marker-end="url(#ar5)"/>
<line x1="160" y1="176" x2="752" y2="176" stroke="var(--line-2)" stroke-dasharray="3 4"/>
<text x="230" y="170" font-size="10" fill="var(--muted)">cloud ▲</text>
<text x="230" y="190" font-size="10" fill="var(--muted)">your network ▼</text>
<rect x="420" y="190" width="160" height="72" rx="12" fill="var(--surface)" stroke="var(--plum)" stroke-width="2"/>
<text x="500" y="216" text-anchor="middle" font-weight="700" font-size="13" fill="var(--ink)">Data gateway</text>
<text x="500" y="236" text-anchor="middle" font-size="11" fill="var(--ink-2)">standard mode,</text>
<text x="500" y="252" text-anchor="middle" font-size="11" fill="var(--ink-2)">on an always-on server</text>
<path d="M521 132V186" stroke="var(--plum)" stroke-width="2" stroke-dasharray="5 4" fill="none"/>
<text x="528" y="162" font-size="10" fill="var(--plum)">refresh</text>
<rect x="612" y="196" width="140" height="60" rx="10" fill="var(--surface-2)" stroke="var(--line-2)"/>
<text x="682" y="220" text-anchor="middle" font-size="11" fill="var(--ink)">\\server\BeanCounter</text>
<text x="682" y="240" text-anchor="middle" font-size="11" fill="var(--ink)">SQL Server</text>
<path d="M582 226H608" stroke="var(--plum)" stroke-width="2" marker-end="url(#ar5)"/>
</svg>
<figcaption>Changes flow left to right: code in Git, promoted through Dev, Test and Prod, delivered through an app. Refresh queries go down through the gateway to sources the cloud can't see.</figcaption>
</figure>

- A **deployment pipeline** (needs Premium, PPU or Fabric capacity) links Dev, Test and Prod workspaces and copies content forward on a click. **Deployment rules** swap values per stage, for example a different `DataFolder` parameter or server name in Prod. This is the payoff for parameterising everything on Day 1.
- **Power BI Projects (PBIP)** save a model as a folder of text files instead of one binary `.pbix`. The semantic model is in **TMDL**, a readable, indented format, one file per table. The report is in **PBIR** (JSON per page and visual), the default report format in 2026. Text means `git diff`, code review and merges.
- **Git integration** connects a workspace on capacity to a branch in GitHub or Azure DevOps, so the service and the repo stay in sync. Lab 5.3 does the local half: PBIP plus Git on your own machine.

### Subscriptions and alerts

- A **subscription** emails a snapshot of a report page on a schedule, or after each refresh. It's good for the Monday-morning numbers. If the model has RLS, test what each recipient will see before you subscribe other people.
- **Data alerts** watch a single number, such as a card, KPI or gauge tile on a dashboard, and notify you when it crosses a threshold. In Fabric-enabled tenants, report visuals can also raise alerts through *Activator*.

!!! note "A word on Copilot"
    In the November 2026 update, Microsoft announced that the standalone Copilot experience in Power BI is retiring by the end of January 2027. Check the current documentation before you build training or processes around any particular Copilot entry point. One thing doesn't change: AI features answer from your **semantic model**. Clear table and measure names, descriptions, hidden keys and a marked date table (all Day 2 habits) are what make those answers right.

## Knowledge check

??? question "1. A store manager has the Member role in the workspace and complains they can see every region, even though RLS is set up. What's wrong?"
    RLS only applies to people with **read-only** access to the semantic model, meaning Viewers and app users. Admins, Members and Contributors can edit the model, so security doesn't filter them. Take the manager out of the workspace and give them the **app** (or the Viewer role), then check that they're in the right RLS role, or in the security table for dynamic RLS.

??? question "2. The scheduled refresh fails with a message that the data source needs a gateway. The queries read C:\BeanCounter. What are your two options?"
    Either **install and configure an on-premises data gateway** (standard mode, on a machine that's always on and can reach the folder, ideally through a UNC path such as `\\server\BeanCounter`), or **move the files to a cloud location** such as SharePoint or OneDrive for work and change the source to the SharePoint folder connector, which doesn't need a gateway. The second option is usually simpler for files.

??? question "3. When you set up incremental refresh on the sales folder, Desktop warns that it can't confirm the query will fold. Is the setup broken?"
    No. Incremental refresh works on queries that don't fold. The warning means the engine can't push the date filter to the source, so each partition might read all of the source. With files there's nothing to fold to, which is why Lab 5.3 filters the **file list** by the month in the name *before* combining. Each partition then opens only its own files.

??? question "4. The CEO wants the FY26 dashboard on the investor-relations website by Friday, using Publish to web. What do you say?"
    Publish to web makes the report **public to anyone on the internet**, with no sign-in. It can't use RLS, and admins usually disable it. Use it only for data that's already public, and even then build a separate report on a model with nothing confidential in it. For investors, prepare a static, approved export, or release the figures through the company's normal disclosure process.

??? question "5. Why save as PBIP rather than PBIX before you put a model in Git?"
    A `.pbix` is a single binary file. Git can store it but can't show what changed or merge two people's edits. A PBIP project is a folder of **text** files (TMDL for the model, PBIR for the report), so changing a measure's format string shows up as a one-line diff you can review, comment on and roll back.

??? question "6. Executive-only pages must be hidden from store managers, and each manager must see only their own region's numbers. Which feature does which?"
    The app **audience** hides the pages: it decides *which content* someone sees. The **RLS role** limits the rows: it decides *which data* reaches the pages they can open. Neither does the other's job. An audience doesn't filter the numbers on a page a manager can see, and a role doesn't hide a page.

## Wrap: what to take home

You started the week with dusty sacks of raw files. You end it with a parameterised, documented, secured and versioned model, and a report that answers real questions. That's the whole job.

**Keep going:**

- Rebuild this week's model from the raw files without the lab pages. It's the fastest way to find what you haven't yet made your own.
- Take one report from work and run the Day 4 critique on it, then the Day 2 model checks.
- Put your next real model in PBIP and Git from day one.
- Pick one Day 3 pattern a week (ranking, time intelligence, the budget guard) and use it on your own data.

The [reference pages](ref-dax.html) and the [troubleshooting guide](troubleshooting.html) stay online after the course. Thanks for spending the week in the café.
