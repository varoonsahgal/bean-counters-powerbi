---
title: "Lab 5.1 · Staff only"
nav: Staff only
tag: "5.1"
kicker: "Day 5 · Lab 1 of 3"
subtitle: "Five regional managers get the report on Monday. Make sure each one sees only their own cafés, prove it as each of them, then plug the hole RLS leaves open."
duration: 55 min
level: Core
tools: Power BI Desktop · TMDL view
mac: Windows VM; the RLS logic can be checked on paper against the answer key
service: Optional (assigning people to roles is shown in Lab 5.2)
lab: true
---

!!! story "The ticket"
    *"Region managers get the store report from Monday. Avery runs the Northwest and doesn't need to see Denver's numbers, and none of them should be browsing the member list. Can you lock it down before the app goes out?"*
    — Head of Operations

!!! before "Before you start"
    - **Open** your Day 4 file. Part A saves it as `BeanCounter_Day5.pbix`.
    - **You need** the `Net Sales` and `Budget Amount` measures, the `Stores` → `Budget` relationship, and the `RegionManagers` table from Lab 1.3. No Day 4 visuals are needed.
    - **Behind?** Missing measures? Run [`day3-measures.dax`](downloads/day3-measures.dax) in DAX query view and click **Update model with changes**. No working model? Rebuild one from the clean files: the catch-up tab in [Lab 2.1](lab-2-1.html) Part A (it loads `RegionManagers` too), that lab's Date table and relationships, and the budget relationships in [Lab 2.2](lab-2-2.html) Part B. Then run the script.
    - **Service** Not needed. Everything here happens in Desktop. Lab 5.2 puts real people into the roles in the service.

## What you'll build

- two **static** roles (`Northwest`, `Mountain`) that filter `Stores` by region
- one **dynamic** role, `Region Manager`, driven by the `RegionManagers` security table and `USERPRINCIPALNAME()`
- a small **security test page** that shows what the current viewer can see
- an **object-level security** (OLS) rule that hides `Members[Email]`

**Skills:** Manage roles · DAX role filters · security tables · `USERPRINCIPALNAME()` · View as (role and other user) · filter flow and its limits · OLS in TMDL view

<figure class="diagram">
<svg viewBox="0 0 760 210" role="img" aria-label="The Region Manager role filters RegionManagers to the signed-in user's row. That filter flows to Stores, then to Sales and Budget. Members, Products and Weather are not downstream of Stores, so they are not filtered.">
<defs><marker id="ar51" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--muted)"/></marker></defs>
<rect x="10" y="70" width="150" height="70" rx="12" fill="var(--surface)" stroke="var(--copper)" stroke-width="2"/>
<text x="85" y="94" text-anchor="middle" font-weight="700" font-size="13" fill="var(--ink)">RegionManagers</text>
<text x="85" y="113" text-anchor="middle" font-family="var(--font-mono)" font-size="10" fill="var(--copper)">ManagerEmail =</text>
<text x="85" y="127" text-anchor="middle" font-family="var(--font-mono)" font-size="10" fill="var(--copper)">USERPRINCIPALNAME()</text>
<path d="M162 105H214" stroke="var(--copper)" stroke-width="2.5" marker-end="url(#ar51)"/>
<text x="188" y="96" text-anchor="middle" font-size="10" fill="var(--muted)">Region</text>
<rect x="218" y="70" width="120" height="70" rx="12" fill="var(--surface)" stroke="var(--copper)" stroke-width="2"/>
<text x="278" y="100" text-anchor="middle" font-weight="700" font-size="13" fill="var(--ink)">Stores</text>
<text x="278" y="120" text-anchor="middle" font-size="11" fill="var(--ink-2)">filtered</text>
<path d="M340 92C380 60 400 50 440 46" stroke="var(--copper)" stroke-width="2.5" fill="none" marker-end="url(#ar51)"/>
<path d="M340 118C380 150 400 160 440 164" stroke="var(--copper)" stroke-width="2.5" fill="none" marker-end="url(#ar51)"/>
<rect x="444" y="16" width="120" height="58" rx="12" fill="var(--surface)" stroke="var(--copper)" stroke-width="2"/>
<text x="504" y="42" text-anchor="middle" font-weight="700" font-size="13" fill="var(--ink)">Sales</text>
<text x="504" y="60" text-anchor="middle" font-size="11" fill="var(--ink-2)">filtered</text>
<rect x="444" y="136" width="120" height="58" rx="12" fill="var(--surface)" stroke="var(--copper)" stroke-width="2"/>
<text x="504" y="162" text-anchor="middle" font-weight="700" font-size="13" fill="var(--ink)">Budget</text>
<text x="504" y="180" text-anchor="middle" font-size="11" fill="var(--ink-2)">filtered</text>
<rect x="620" y="16" width="130" height="178" rx="12" fill="var(--surface-2)" stroke="var(--line-2)" stroke-dasharray="5 4"/>
<text x="685" y="40" text-anchor="middle" font-weight="700" font-size="12" fill="var(--berry)">NOT filtered</text>
<text x="685" y="70" text-anchor="middle" font-size="12" fill="var(--ink)">Members</text>
<text x="685" y="92" text-anchor="middle" font-size="12" fill="var(--ink)">Products</text>
<text x="685" y="114" text-anchor="middle" font-size="12" fill="var(--ink)">Weather</text>
<text x="685" y="136" text-anchor="middle" font-size="12" fill="var(--ink)">Date</text>
<text x="685" y="166" text-anchor="middle" font-size="10" fill="var(--muted)">filters don't flow</text>
<text x="685" y="180" text-anchor="middle" font-size="10" fill="var(--muted)">from Sales to them</text>
<path d="M566 45H612" stroke="var(--line-2)" stroke-width="2" stroke-dasharray="4 4"/>
<text x="589" y="38" text-anchor="middle" font-size="14" fill="var(--berry)">✕</text>
</svg>
<figcaption>Security filters travel the same one-way relationships as every other filter. Anything not downstream of the filtered table is visible in full.</figcaption>
</figure>

## Part A · A test page first (10 min)

Before you secure anything, build a page that will tell you what a viewer can see. You'll use it after every change.

- [ ] In Desktop, open your Day 4 file and save a copy as `BeanCounter_Day5.pbix`.
- [ ] Add four helper measures to `_Measures`. In **DAX query view**, run this and click **Update model: Add new measure** on each one (or create them with **New measure**):

```dax
DEFINE
    MEASURE '_Measures'[Visible Stores] = COUNTROWS ( Stores )
    MEASURE '_Measures'[Visible Members] = COUNTROWS ( Members )
    MEASURE '_Measures'[Visible Products] = COUNTROWS ( Products )
    MEASURE '_Measures'[Signed In As] = USERPRINCIPALNAME ()
EVALUATE
{ ( [Visible Stores], [Visible Members], [Visible Products], [Signed In As] ) }
```

- [ ] In Report view, add a new page called **Security test**. On it, add:
    1. A **slicer** on `Date[Fiscal Year]`, set to `FY2026`.
    2. A **table** with `Stores[Region]`, `Net Sales`, `Budget Amount` and `Visible Stores`.
    3. A **card** (or multi-row card) with `Signed In As`, `Visible Members` and `Visible Products`.
- [ ] Hide the page (right-click the tab → **Hide page**). It's for you, not for managers.

!!! check "Checkpoint A · unsecured baseline (FY2026)"
    | Region | Net Sales | Budget Amount | Visible Stores |
    |---|---|---|---|
    | Northwest | {{ans:d5_net_northwest}} | {{ans:d5_bud_northwest}} | {{ans:d5_stores_northwest}} |
    | Mountain | {{ans:d5_net_mountain}} | {{ans:d5_bud_mountain}} | {{ans:d5_stores_mountain}} |
    | South | {{ans:d5_net_south}} | {{ans:d5_bud_south}} | {{ans:d5_stores_south}} |
    | Midwest | {{ans:d5_net_midwest}} | {{ans:d5_bud_midwest}} | {{ans:d5_stores_midwest}} |
    | Online | {{ans:d5_net_online}} | {{ans:d5_bud_online}} | {{ans:d5_stores_online}} |
    | **Total** | **{{ans:core_net_fy26}}** | **{{ans:d5_bud_fy26}}** | **{{ans:d5_stores_all}}** |

    Visible Members = {{ans:d5_members_all}} (the members plus the `GUEST` row). Visible Products = {{ans:d5_products_all}}.

??? hint "Budget Amount is blank, or the same on every row"
    Check the Day 2 relationship **Stores → Budget** on `StoreID`. Without it, nothing filters `Budget` by store or region, so every row shows the grand total. If the measure is missing, run the catch-up script from *Before you start*. It adds the full Day 3 version of `Budget Amount`.

## Part B · Static roles (10 min)

- [ ] **Modeling → Manage roles → New**. Name the role `Northwest`.
- [ ] Under **Select tables**, pick **Stores**. In the filter builder, choose **Region** *equals* `Northwest`.
- [ ] Click **Switch to DAX editor** to see what the builder wrote:

```dax
// Role: Northwest · table: Stores
[Region] = "Northwest"
```

- [ ] Create a second role, `Mountain`, the same way. **Save** and close.
- [ ] **Modeling → View as** → tick **Northwest** → **OK**. A yellow bar across the top shows you're viewing as a role.
- [ ] Look at the Security test page, then click **Stop viewing**.

!!! check "Checkpoint B · viewing as Northwest"
    | What | You should see |
    |---|---|
    | Regions in the table | Northwest only |
    | Net Sales (FY2026) | {{ans:d5_net_northwest}} |
    | Budget Amount (FY2026) | {{ans:d5_bud_northwest}} |
    | Visible Stores | {{ans:d5_stores_northwest}} |
    | Visible Members | **{{ans:d5_members_all}}** ← still everyone |
    | Visible Products | {{ans:d5_products_all}} |

    `Budget` is filtered because `Stores` filters it. `Members` isn't, which you'll fix in Part E.

!!! why "Why not stop here?"
    Static roles work, but they scale badly. Five regions means five roles. A sixth region means editing the model, republishing, and remembering to add people to a new role in the service. A reorganisation means doing it all again. Dynamic security moves *who sees what* out of the model and into data.

## Part C · Dynamic security (15 min)

`RegionManagers` has been in your model since Lab 1.3: one row per region, with the manager's name and sign-in email.

- [ ] In **Model view**, drag `RegionManagers[Region]` onto `Stores[Region]`. Check the relationship: **One to many** (RegionManagers is the *one* side), **cross-filter direction Single**, active.
- [ ] **Modeling → Manage roles → New**. Name it `Region Manager`. Select the **RegionManagers** table, switch to the DAX editor and enter:

```dax
// Role: Region Manager · table: RegionManagers
[ManagerEmail] = USERPRINCIPALNAME ()
```

- [ ] **Save.**

For a signed-in user, the filter keeps the one `RegionManagers` row whose email matches. That row's region filters `Stores`, and `Stores` filters `Sales` and `Budget`.

!!! tip "USERPRINCIPALNAME, not USERNAME"
    In the service both return the sign-in name (`avery.lindqvist@beancounter.example`). In Desktop, `USERNAME()` returns `DOMAIN\user` and `USERPRINCIPALNAME()` returns the email-style name, so only `USERPRINCIPALNAME()` behaves the same in both places. Sign-in names compare case-insensitively in DAX, but keep the security table lower-case anyway. It's tidier, and other tools may be stricter.

## Part D · Test as each manager (10 min)

- [ ] **Modeling → View as**. Tick **Other user** and type `avery.lindqvist@beancounter.example`.
- [ ] Also tick the **Region Manager** role, then click **OK**. Both ticks matter: *Other user* sets what `USERPRINCIPALNAME()` returns, and the role applies the filter.
- [ ] Check that `Signed In As` shows Avery's email and the table shows only the Northwest.
- [ ] Repeat for each manager in `RegionManagers`, then once with **your own** email.

!!! check "Checkpoint D · one model, five views (FY2026)"
    | Other user | Region | Net Sales | Visible Stores |
    |---|---|---|---|
    | `avery.lindqvist@beancounter.example` | Northwest | {{ans:d5_net_northwest}} | {{ans:d5_stores_northwest}} |
    | `mateo.reyes@beancounter.example` | Mountain | {{ans:d5_net_mountain}} | {{ans:d5_stores_mountain}} |
    | `priya.raman@beancounter.example` | South | {{ans:d5_net_south}} | {{ans:d5_stores_south}} |
    | `jordan.okafor@beancounter.example` | Midwest | {{ans:d5_net_midwest}} | {{ans:d5_stores_midwest}} |
    | `sam.whitfield@beancounter.example` | Online | {{ans:d5_net_online}} | {{ans:d5_stores_online}} |
    | *your own email* | (none) | *(blank)* | *(blank)* |

    The five rows add up to {{ans:core_net_fy26}}, so no store is in two regions and none is missing. Jordan sees **{{ans:d5_stores_midwest}}** stores, because the closed Loop Kiosk is still a row in `Stores`.

??? question "Why does your own email see nothing at all? Isn't that a bug?"
    It's the most important property of RLS: **once someone is in a role, they see only the rows the role allows**. Your email matches no row in `RegionManagers`, so no region passes the filter, and every visual is empty. That's the safe failure. The unsafe version is a role filter that returns TRUE when it can't find the user, for example one that handles a blank with `OR`. Never write a "default to everything" branch into a role.

??? hint "View as still shows every region"
    The usual causes, in order: (1) you ticked *Other user* but not the role; (2) the relationship is missing or points the wrong way (Stores → RegionManagers), so the filter doesn't reach `Stores`; (3) the role filter sits on `Stores` and uses a column that doesn't exist there. The Security test page shows all three within seconds, which is why you built it first. More causes: [Troubleshooting · RLS doesn't hide anything](troubleshooting.html#rls).

## Part E · What RLS doesn't protect (10 min)

View as Avery again and look at **Visible Members**: {{ans:d5_members_all}}. Avery can't see Denver's sales, but a table visual on `Members` would list every loyalty member in the company, **with email addresses**. Filters travel one way, from `Members` to `Sales`, never back.

You have three options. Think about each before you read the verdict.

| Option | Effect for Avery | Verdict |
|---|---|---|
| Tick **Apply security filter in both directions** on the Sales–Members relationship | Members shrink to those who have *ever bought* at a Northwest café: {{ans:d5_nw_members_bought}} people | ❌ Still most of the list, because people buy coffee all over town. It also adds ambiguity and slows the model. |
| Filter Members by home store (a second relationship or a role filter on `Members[HomeStoreID]`) | {{ans:d5_nw_members_home}} members with a Northwest home store | ⚠️ Defensible if managers really need their local members. Otherwise they still see personal data they don't need. |
| **Don't expose the column**: remove `Email` in Power Query if no report needs it, or hide it with object-level security | No emails, for anyone in the role | ✅ The least-privilege answer. Data nobody can see can't leak. |

Object-level security hides whole tables or columns from a role. Desktop has no dialog for it, so you'll write it in TMDL, the model's text format.

- [ ] Open **TMDL view** (the icon in Desktop's left rail) and start a new tab.
- [ ] Paste the script below and click **Apply**:

```tmdl
createOrReplace

	role 'Region Manager'
		modelPermission: read

		tablePermission RegionManagers = [ManagerEmail] = USERPRINCIPALNAME()

		tablePermission Members

			columnPermission Email
				metadataPermission: none
```

- [ ] View as Avery with the Region Manager role. Any visual that uses `Members[Email]` now shows an error instead of data, and the column disappears from the Data pane. Everything else still works.

!!! warning "OLS breaks visuals on purpose"
    For a secured role, a hidden column doesn't exist. Any visual or measure that uses it fails for that role. Keep personal data out of shared pages entirely, and use OLS as the safety net, not the design.

??? solution "The finished roles, as TMDL"
    After Parts B–E, TMDL view (drag the **Roles** folder from the Data pane into the editor) shows something like:
    ```tmdl
    role Northwest
    	modelPermission: read

    	tablePermission Stores = [Region] = "Northwest"

    role Mountain
    	modelPermission: read

    	tablePermission Stores = [Region] = "Mountain"

    role 'Region Manager'
    	modelPermission: read

    	tablePermission RegionManagers = [ManagerEmail] = USERPRINCIPALNAME()

    	tablePermission Members

    		columnPermission Email
    			metadataPermission: none
    ```
    Once you've confirmed the dynamic role works, delete the two static roles. A model with one dynamic role is easier to audit than one with a role per region.

!!! service "In the service"
    Roles are defined in Desktop, but **membership** lives in the service: semantic model → **Security** → choose the role → add people or, better, **security groups**. For dynamic RLS, add one group containing all managers to `Region Manager`. The `RegionManagers` table decides who sees what. You'll do this in [Lab 5.2](lab-5-2.html). You can also test there with **Test as role**.

!!! mac "On a Mac"
    RLS needs Desktop, or web modelling with a work account. Without either, work through the checkpoints as a reasoning exercise. For each manager, trace the filter from `RegionManagers` to `Stores` to `Sales`, and explain each number in Checkpoint D. The course's test kitchen computed the answer key from the same data, on a Mac.

## Stretch goals

1. **One manager, two regions.** Sam Whitfield is asked to cover the South as well as Online. In Power Query, append a row `South · Sam Whitfield · sam.whitfield@beancounter.example` to `RegionManagers` (**Enter data** plus **Append**), and close and apply. What happens?

    ??? answer "What happens, and the fix"
        The refresh fails. `Region` now contains `South` twice, and the *one* side of a one-to-many relationship must be unique. You have two ways out:

        - Change the relationship to **many-to-many**, still single direction with RegionManagers filtering Stores. It works, but many-to-many relationships are easy to misread later.
        - Better: **delete the relationship** and filter `Stores` directly with a lookup, so the security table can hold any number of person-region pairs:

        ```dax
        // Role: Region Manager · table: Stores (no RegionManagers relationship needed)
        [Region]
            IN CALCULATETABLE (
                VALUES ( RegionManagers[Region] ),
                RegionManagers[ManagerEmail] = USERPRINCIPALNAME ()
            )
        ```

        Viewed as Sam, the Security test page now shows Online and South: **{{ans:d5_two_regions_net}}** of FY2026 Net Sales across **{{ans:d5_two_regions_stores}}** stores. Priya still sees only the South.

2. **Execs see everything.** Add a role `All Regions` with no table filters, for executives who use the app. Why is a role with no filter better than leaving executives out of all roles? *(Hint: what does someone in **no** role see in an app built on a model with RLS?)*
3. **Who is the manager?** Use `LOOKUPVALUE ( RegionManagers[ManagerName], RegionManagers[ManagerEmail], USERPRINCIPALNAME () )` in a measure to greet the viewer by name in the report title.

## What just happened

- **RLS is a filter in the model.** It runs before any measure, and no viewer can clear it. It follows the same one-way relationship rules you learned on Day 2.
- **A security table turns access into data.** A reorganisation becomes an edit to a CSV, not a change to the model.
- **Test as someone else, every time.** You, the developer, always see everything, so your own view proves nothing.
- **RLS protects rows, not columns.** It doesn't hide upstream tables or sensitive columns. Least privilege means not exposing those at all, with OLS as the safety net.

**Next:** [Lab 5.2 · Opening the doors](lab-5-2.html) publishes this secured model and puts real people into the `Region Manager` role.
