---
title: "Lab 5.2 · Opening the doors"
nav: Opening the doors
tag: "5.2"
kicker: "Day 5 · Lab 2 of 3"
subtitle: "The café is ready; now open the doors. Publish the model, package an app with two audiences, plan the refresh and assign the roles, in the service or on paper."
duration: 45 min
level: Core
tools: Power BI service · Power BI Desktop
mac: The service runs in any browser, including on a Mac. Paper track for everyone else.
service: Service track needs a work or school account with Pro, PPU or a Fabric trial
lab: true
---

!!! story "The ticket"
    *"Execs want the whole picture on their phones by Monday. The five region managers want their own stores, refreshed before they open at six. And I'd like to stop emailing PBIX files around, please."*
    — Head of Operations

!!! before "Before you start"
    - **Open** `BeanCounter_Day5.pbix` from Lab 5.1, with the `Region Manager` role in it.
    - **You need** a work or school account for the service track (see *Which track?* below). The paper track needs only this page and a partner.
    - **Behind?** The paper track needs no file. For the service track, any model with the Lab 5.1 role will do. The report doesn't have to be finished.
    - **Service** Every service-track step happens in a browser, except **Publish** in Part A, which happens in Desktop.

## What you'll build

**Service track:** a `Bean Counter – Dev` workspace containing your published model and report, an app called **Bean Counter Insights** with two audiences, RLS role membership, a refresh plan, a subscription and an endorsed model.

**Paper track:** a one-page distribution design covering workspaces, roles, the app and its audiences, security, refresh and endorsement, checked against the model answer at the end.

Choose a track now. Each takes 40 minutes, and both finish at the same 5-minute debrief.

!!! service "Which track?"
    You need a **work or school account** that can sign in to the Power BI service with a Pro, PPU or trial licence. Personal Gmail or Outlook.com addresses can't sign up. If you don't have one, take the paper track and watch the instructor run the service track on screen. The decisions are the same, and the decisions are what this lab is about.

## Service track (40 min)

### Part A · Workspace and publish (10 min)

- [ ] In a browser, open the Power BI service and sign in with your work account.
- [ ] In the service, **Workspaces → New workspace**. Name it `Bean Counter – Dev – <your initials>` and add a description. If you see a licence mode option, leave the default your trial or organisation gives you.
- [ ] In Desktop, sign in with the same account (top-right corner).
- [ ] Still in Desktop, **Home → Publish** and choose the new workspace.
- [ ] When it finishes, click the link to open the report in the service. The workspace now holds **two** items with the same name: the report and the semantic model.

!!! why "Why two items?"
    The semantic model is the product and the report is one view of it. Later, other reports, Excel workbooks and new pages can connect *live* to this one model. That's "few models, many reports" from Day 1, made real.

### Part B · Refresh: does this need a gateway? (10 min)

- [ ] In the workspace, find the semantic model and open ⋯ → **Settings**. Expand **Data source credentials** and **Gateway and cloud connections**.
- [ ] Read what the service says about your source. Your queries read `C:\BeanCounter\…`, a folder on *your* machine. Work through the decision tree:

```text
Where do the files live?
│
├─ SharePoint / OneDrive for work ─────────▶ No gateway. Edit credentials (OAuth), schedule refresh. Done.
│
└─ A disk or file share inside the network (C:\BeanCounter, \\server\BeanCounter)
   │
   ├─ Is there an IT-managed gateway (standard mode) that can reach the path?
   │     └─ yes ──▶ Use a UNC path (\\server\share\…), add the data source to that gateway,
   │                map the model to it, schedule refresh.
   │
   └─ no ──▶ Is this a personal or learning model?
         ├─ yes ──▶ Personal-mode gateway on your PC (refresh only works while the PC is on).
         └─ no ───▶ Move the files to SharePoint, or ask IT for a standard gateway.
                    Don't put production on someone's laptop.
```

- [ ] Write down your decision. Most people on this course land on "no gateway, so no scheduled refresh". That's fine.
- [ ] If you *can* schedule refresh (cloud files, or a gateway your instructor provides): open **Refresh**, turn on **Configure a refresh schedule**, set **Daily at 05:30** in your local time zone (managers open at six), and tick **Send refresh failure notifications** to yourself.

!!! tip "Moving the files to SharePoint is a small M change"
    The `DataFolder` parameter made paths easy, but SharePoint uses a different connector. The Sales source step becomes something like this (your site URL goes in the string):
    ```m
    let
        Source = SharePoint.Files("https://your-tenant.sharepoint.com/sites/your-site", [ApiVersion = 15]),
        SalesFiles = Table.SelectRows(Source, each Text.Contains([Folder Path], "/BeanCounter/raw/sales/"))
    in
        SalesFiles
    ```
    Every step after the file list (filter, combine, type) stays the same. That's the payoff for keeping "where" separate from "how".

### Part C · Who can do what (5 min)

All of Part C happens in the service.

- [ ] **Security roles.** On the semantic model: ⋯ → **Security**. Select `Region Manager` and add your own account. (In real life you'd add a security group containing all five managers.) Click **Save**.
- [ ] Still on the Security page, use ⋯ next to the role → **Test as role**. You see nothing, because your email isn't in `RegionManagers`. That's correct: it's the safe failure from Lab 5.1.
- [ ] **Endorse the model.** Semantic model settings → **Endorsement** → **Promoted** → **Apply**. (*Certified* is greyed out unless your admins have made you a certifier.)
- [ ] **Workspace access.** Click **Manage access** on the workspace and look at the four roles. Don't add the managers here. Say out loud why not.

??? answer "Why not add managers to the workspace?"
    Workspace roles are for people who build content. Even as Viewers, managers would see the raw workspace with every item in it, not a curated app. As Contributors or above, they'd also be able to edit, and RLS wouldn't apply to them.

### Part D · The app and its audiences (10 min)

- [ ] In the service, open the workspace and click **Create app**.
- [ ] **Setup:** name `Bean Counter Insights`, a one-line description, and a theme colour. Use the espresso brown from the course theme if you like.
- [ ] **Content:** add the report. Hide the **Security test** page from Lab 5.1, because nobody outside the team should see it.
- [ ] **Audience:** rename the default audience to `Executives` and give it every page.
- [ ] Add a second audience, `Store Managers`. Hide the executive-only pages, such as the Day 4 overview, so managers see only the store detail and drill-through pages.
- [ ] Add yourself to both audiences, then **Publish app**. Open it from **Apps** and switch audiences to compare.

!!! check "Checkpoint D · what each person gets"
    | Person | Gets content through | Sees which pages | Sees which rows |
    |---|---|---|---|
    | CEO | App · Executives audience (+ an `All Regions` role, or no RLS role if your design gives execs the full model) | All report pages | All {{ans:d5_stores_all}} stores |
    | Avery (Northwest) | App · Store Managers audience + `Region Manager` role | Store pages only | {{ans:d5_stores_northwest}} Northwest stores, FY26 net {{ans:d5_net_northwest}} |
    | You (developer) | Workspace · Admin | Everything, including hidden pages | Everything. RLS doesn't apply to you. |

    Audiences decide **pages**. Roles decide **rows**. If you mixed those up, fix it before the debrief.

### Part E · Subscriptions and the last mile (5 min)

- [ ] In the service, open the report and click **Subscribe to report** → **Create a subscription**. Send the overview page to yourself every Monday at 07:00.
- [ ] Optional: from the semantic model, choose **Create a report** or **Analyze in Excel** to see that a second report can be built on the same published model without copying any data.

## Paper track (40 min)

Work in pairs. Fill in the worksheet for Bean Counter Coffee Co.: {{ans:d5_stores_all}} stores (the cafés plus the online shop) in five regions, {{ans:d5_managers}} regional managers, an executive team of six, and a four-person BI team. The source files currently sit in `C:\BeanCounter` on one analyst's laptop.

| # | Decision | Your answer |
|---|---|---|
| 1 | How many workspaces, named what, and why? | |
| 2 | Who gets which **workspace role**? | |
| 3 | What's in the **app**? Which **audiences**, and which pages does each see? | |
| 4 | How does RLS work, and who is assigned to which **role** (people or groups)? | |
| 5 | Where should the source files live, and is a **gateway** needed? | |
| 6 | **Refresh** schedule, failure alerts, and which licence limits apply? | |
| 7 | **Endorsement** and **sensitivity label** for the model | |
| 8 | What do you say when the CFO asks for a public link for the board? | |

??? solution "Model answer"
    1. **Three workspaces**, `Bean Counter – Dev`, `– Test` and `– Prod`, connected by a deployment pipeline if the licence allows (PPU or capacity). Otherwise, at minimum a Dev workspace and a Prod workspace, so nothing half-built reaches users.
    2. The **BI team** are Admins (two people) and Members in Dev and Test. Prod has two Admins only. Nobody outside BI has a workspace role.
    3. **One app** from Prod, `Bean Counter Insights`. The **Executives** audience sees all pages. The **Store Managers** audience sees the store detail, drill-through and tooltip pages. The **Security test** page is hidden from both.
    4. **One dynamic role**, `Region Manager` (the `RegionManagers` table plus `USERPRINCIPALNAME()`), with an Entra ID security group of the five managers as its member. An `All Regions` role with no filter, with an executives group as member. No individuals assigned directly, so joiners and leavers are handled by group membership.
    5. Move the files off the laptop. **SharePoint/OneDrive for work** means no gateway at all. If they must stay on-premises, put them on a file share reached by a **standard-mode gateway** on an always-on server, using a UNC path.
    6. **Daily at 05:30** local time, before the cafés open, with failure notifications to a BI team mailbox or group rather than one person. On Pro that's 1 of the 8 daily refreshes allowed. Add incremental refresh (Lab 5.3) so the refresh stays short as history grows.
    7. **Certified** once reviewed (Promoted until then), labelled **Confidential** or your organisation's equivalent, because it holds personal loyalty data.
    8. **No Publish to web.** Board members get the app (if they have accounts) or a labelled PDF or PowerPoint export of approved pages.

!!! mac "On a Mac"
    The service track works in any modern browser, so a Mac is fine. Only *publishing from Desktop* needs Windows. If your instructor shares a ready-made workspace with you, you can do Parts B to E entirely on a Mac.

??? instructor "Running both tracks in one room"
    Run the service track on the projector while paper-track pairs work, and pause at each Part heading so paper pairs can check their decision against what they see. The debrief question that matters most is **audiences vs roles**. Ask a paper-track pair to explain it back to the room.

## Debrief (everyone, 5 min)

1. What did you decide about the gateway, and what would make you change your mind?
2. Name one thing an **audience** can't protect that a **role** can, and one thing a role can't protect that an audience can.
3. Your app is live. The CFO asks for a new KPI on the exec page. Walk through how that change reaches users. (Desktop → Dev → … → *Update app*.)

## What just happened

- **A workspace is the team's workbench; an app is the shop window.** Readers belong in the app, where they can't edit anything and RLS applies to them.
- **Audiences curate pages, roles restrict rows.** You need both, and neither does the other's job.
- **Endorsement tells everyone which model to trust.** Without it, people build on whichever copy they find first.
- **Refresh is an architecture decision.** Where the data lives decides whether you need a gateway, and a gateway on a laptop isn't a production plan.

**Next:** [Lab 5.3 · The night shift](lab-5-3.html) makes the nightly refresh cheap and puts the model under version control.
