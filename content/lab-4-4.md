---
title: "Lab 4.4 · Quality control"
nav: Quality control
tag: "4.4"
kicker: "Day 4 · Lab 4 of 4"
subtitle: "Before a roast ships, someone cups it. Before a report ships, someone times it, tabs through it, opens it on a phone and checks every chart tells the truth. Today, that's you."
duration: 40 min
level: Core
tools: Power BI Desktop · Performance analyzer · Selection pane · Mobile layout
mac: Windows VM. Performance analyzer and mobile layout are Desktop features. Do Part D on paper.
lab: true
---

!!! story "The ticket"
    *"Two complaints this week. The finance team says the report 'spins' every time they touch a slicer. And one of our area managers uses a screen reader and says the exec page is just 'chart, chart, chart'. Also, someone sent me this page from another team and asked if we could 'do something like it'. Please don't."*
    — BI Lead, Bean Counter Coffee Co.

!!! before "Before you start"
    - **Open** `BeanCounter_Day4.pbix` from Lab 4.3.
    - **You need** the **Exec Overview** page from Lab 4.1. Parts A–C time it, audit it and lay it out for a phone. Part D needs only paper.
    - **Behind?** Build at least [Lab 4.1](lab-4-1.html), Parts A–E: with no exec page, there's nothing to time. Short on time? Do Part D first, since it needs no file.

## What you'll do

1. **Time** every visual on the exec page, find what's slow and why, and open the slow query in DAX query view
2. **Audit** the page for accessibility: alt text, tab order, contrast and colour
3. **Lay out** a phone version of the exec page
4. **Critique** a deliberately bad page and sketch a better one

**Skills:** Performance analyzer · DAX query view · alt text from a measure · tab order · contrast checks · mobile layout · visual critique

## Part A · Time it (12 min)

**Performance analyzer** is a Desktop pane that times every visual on a page and shows where the time went.

- [ ] Open **Exec Overview**, then **Optimize → Performance analyzer** (in older builds it's under **View**). The pane opens beside the canvas.
- [ ] Click **Start recording**, then **Refresh visuals**. Every visual on the page re-runs and gets a line with its time in milliseconds.
- [ ] Expand the slowest entry. Note its three numbers: **DAX query**, **Visual display** and **Other**.
- [ ] Now add a page-killer on purpose. Insert a **Table** with `Sales[OrderID]`, `Sales[OrderLine]`, `Products[ProductName]`, `Net Sales` and `Net Sales YoY %`: one row per order line, with a time-intelligence measure in every row.
- [ ] Click **Refresh visuals** again and compare the times.
- [ ] Expand the table's entry and click **Run in DAX query view**. Desktop opens the exact query the visual sent. Run it there. You'll usually find a `TOPN` that limits it to the first few hundred rows, because a table visual fetches one page of rows and asks for more as you scroll.
- [ ] Delete the table.

!!! check "Checkpoint A · what you should notice"
    - The order-line table is the slowest visual on the page by a wide margin, and most of its time is **DAX query**
    - The card holding five KPIs typically shows as one entry with one query. Five separate cards would each send their own
    - Visuals further down the list show more **Other** time: they were waiting their turn
    - The query in DAX query view starts with `DEFINE` and `EVALUATE`, the same shape as the queries you wrote on Day 3

??? why "Why do the numbers differ between runs?"
    The first run after opening the file is *cold*: the engine may need to load data into memory. Later runs can be served from cache. To compare two versions of a measure, refresh several times and compare the steady-state numbers, not the first. For a truly cold test, close and reopen the file, or use a free external tool such as DAX Studio, which can clear the cache between runs.

!!! tip "The fix is usually design, not DAX"
    Most slow pages are slow because there's too much on them. Move order-level detail to a drill-through page, where it's filtered to one store before it runs. Combine KPI cards into one card visual. Turn off *Show items with no data* unless you need it. Only then start tuning measures.

## Part B · Can everyone use it? (12 min)

**1. Alt text that says something**

**Alt text** is the description a screen reader reads aloud for a visual. "Card" tells the listener nothing. "Net Sales $1.2M, up 18% on last year" tells them everything.

- [ ] Create a measure:

```dax
Exec Alt Text =
"Net Sales " & FORMAT ( [Net Sales], "$#,0" )
    & ", " & FORMAT ( [Net Sales YoY %], "+0.0%;-0.0%" ) & " on last year"
    & "; gross margin " & FORMAT ( [Gross Margin %], "0.0%" ) & "."
```

- [ ] Select the KPI card → **Format → General → Alt text** → click **fx** → **Format style: Field value** → `Exec Alt Text`.
- [ ] Write plain alt text for the line chart and the matrix too. Say the takeaway, not the field list: *"Monthly net sales vs last year. Every month is up, but the gap narrows from July to June."*

!!! check "Checkpoint B1 · alt text (Fiscal Year = FY2026)"
    The card's alt text should read: *Net Sales {{ans:core_net_fy26}}, {{ans:core_yoy_fy26}} on last year; gross margin {{ans:core_gm_fy26}}.* Change the slicer and it updates, because it's a measure.

**2. Tab order follows reading order**

**Tab order** is the order in which keyboard focus moves through the visuals when a reader presses Tab.

- [ ] **View → Selection**, then switch the pane to **Tab order**.
- [ ] Drag the items into reading order: title, Fiscal Year slicer, Channel slicer, card, line chart, matrix.
- [ ] Hide decorative items (background shapes, images used as decoration) from the tab order with the toggle beside each one.
- [ ] Test it: click a blank spot on the canvas and press **Tab** repeatedly. Focus should move the way your eye does.
- [ ] On a focused visual, press **Alt+Shift+F11**. It opens as a data table, which is how many keyboard and screen-reader users read charts.

**3. Contrast and colour**

The course theme was checked against the WCAG 2 contrast guidelines, the web's accessibility standard: at least 4.5:1 for normal text, and 3:1 for icons and chart elements.

| Colour pair | Contrast | Verdict |
|---|---|---|
| Body text (ink) on the visual background | {{ans:d4_contrast_ink}} : 1 | Passes easily |
| Label text on the visual background | {{ans:d4_contrast_label}} : 1 | Passes |
| Copper (first data colour) on the visual background | {{ans:d4_contrast_copper_visual}} : 1 | Just passes for text |
| Copper on the page background | {{ans:d4_contrast_copper_page}} : 1 | **Fails for text**: fine for bars, not for words |
| Amber "neutral" sentiment colour on the visual background | {{ans:d4_contrast_neutral}} : 1 | Fine for icons; don't use for text |

- [ ] Find any copper or amber text sitting directly on the page background, such as a text box with no background. Change it to the ink colour.
- [ ] Check that nothing relies on colour alone. The Budget Var % icons have different **shapes** (tick, exclamation, cross) as well as colours. The line chart's actual series has **markers**, and the PY series is **dashed**.

??? hint "How do I check a colour pair myself?"
    Any WCAG contrast checker works: paste the two hex codes. The theme file holds the codes: `foreground` and `textClasses` for text, `background` for visuals, `backgroundLight` for the page.

## Part C · The phone version (6 min)

- [ ] On **Exec Overview**: **View → Mobile layout**. A phone-shaped canvas appears, with your visuals listed in the **Page visuals** pane.
- [ ] Drag the title, the card and the line chart onto the phone canvas. Leave the matrix off: it's 300-second material, and nobody reads a 14-row matrix on a phone.
- [ ] Make the card one column of five values. Formatting you change in mobile layout applies only to the phone version.
- [ ] Switch back with **View → Mobile layout** again.

!!! note "Same report, different arrangement"
    Mobile layout doesn't create a new report. It's a second arrangement of the same visuals, used by the Power BI mobile apps in portrait mode. Pages without a mobile layout still open on phones, as a small version of the desktop page.

## Part D · Critique and redesign (10 min)

Another team built this page from the same FY26 data as yours. Spend **four minutes** listing everything wrong with it, then **four minutes** sketching a better version on paper. Then open the solutions.

<figure class="diagram">
<svg viewBox="0 0 760 330" role="img" aria-label="A deliberately bad report page. Title: SALES DASHBOARD!!! A pie chart with fourteen rainbow-coloured slices, one per store, with a legend. A column chart of gross margin by category with a vertical axis that starts at 65 percent, drawn with fake 3D depth. A gauge. A small table of regions with numbers in red and green text.">
<rect x="6" y="6" width="748" height="318" rx="10" fill="#ffffff" stroke="var(--line-2)"/>
<text x="380" y="36" text-anchor="middle" font-family="Comic Sans MS, cursive" font-size="22" font-weight="700" fill="#ff0000">SALES DASHBOARD!!!</text>
<g transform="translate(0,20)">
<path d="M120 130L120.0 38.0A92 92 0 0 1 151.0 43.4z" fill="#ff0000"/>
<path d="M120 130L151.0 43.4A92 92 0 0 1 187.5 67.5z" fill="#ff7f00"/>
<path d="M120 130L187.5 67.5A92 92 0 0 1 212.0 131.2z" fill="#ffd400"/>
<path d="M120 130L212.0 131.2A92 92 0 0 1 190.9 188.6z" fill="#7fff00"/>
<path d="M120 130L190.9 188.6A92 92 0 0 1 158.8 213.4z" fill="#00c800"/>
<path d="M120 130L158.8 213.4A92 92 0 0 1 128.4 221.6z" fill="#00e5c8"/>
<path d="M120 130L128.4 221.6A92 92 0 0 1 96.5 219.0z" fill="#00bfff"/>
<path d="M120 130L96.5 219.0A92 92 0 0 1 51.8 191.8z" fill="#0050ff"/>
<path d="M120 130L51.8 191.8A92 92 0 0 1 33.4 160.9z" fill="#7f00ff"/>
<path d="M120 130L33.4 160.9A92 92 0 0 1 28.5 120.4z" fill="#d000ff"/>
<path d="M120 130L28.5 120.4A92 92 0 0 1 38.6 87.1z" fill="#ff00b4"/>
<path d="M120 130L38.6 87.1A92 92 0 0 1 75.1 49.7z" fill="#ff5e7e"/>
<path d="M120 130L75.1 49.7A92 92 0 0 1 81.9 46.3z" fill="#a0522d"/>
<path d="M120 130L81.9 46.3A92 92 0 0 1 120.0 38.0z" fill="#808000"/>
<g font-size="7.5" fill="#333">
<rect x="226" y="46" width="7" height="7" fill="#ff0000"/><text x="236" y="53">Alberta Arts</text>
<rect x="226" y="58" width="7" height="7" fill="#ff7f00"/><text x="236" y="65">Ballard</text>
<rect x="226" y="70" width="7" height="7" fill="#ffd400"/><text x="236" y="77">Bean Club Online</text>
<rect x="226" y="82" width="7" height="7" fill="#7fff00"/><text x="236" y="89">Capitol Hill</text>
<rect x="226" y="94" width="7" height="7" fill="#00c800"/><text x="236" y="101">Deep Ellum</text>
<rect x="226" y="106" width="7" height="7" fill="#00e5c8"/><text x="236" y="113">East Sixth</text>
<rect x="226" y="118" width="7" height="7" fill="#00bfff"/><text x="236" y="125">Highlands</text>
<rect x="226" y="130" width="7" height="7" fill="#0050ff"/><text x="236" y="137">LoDo</text>
<rect x="226" y="142" width="7" height="7" fill="#7f00ff"/><text x="236" y="149">North Loop</text>
<rect x="226" y="154" width="7" height="7" fill="#d000ff"/><text x="236" y="161">Pearl District</text>
<rect x="226" y="166" width="7" height="7" fill="#ff00b4"/><text x="236" y="173">Pearl Street</text>
<rect x="226" y="178" width="7" height="7" fill="#ff5e7e"/><text x="236" y="185">South Congress</text>
<rect x="226" y="190" width="7" height="7" fill="#a0522d"/><text x="236" y="197">The Loop Kiosk</text>
<rect x="226" y="202" width="7" height="7" fill="#808000"/><text x="236" y="209">Wicker Park</text>
</g>
<text x="120" y="250" text-anchor="middle" font-size="10" fill="#333">Sales by Store</text>
</g>
<g transform="translate(330,60)">
<text x="110" y="0" text-anchor="middle" font-size="10" fill="#333">GM% by Category</text>
<line x1="20" y1="200" x2="220" y2="200" stroke="#999"/>
<line x1="20" y1="30" x2="20" y2="200" stroke="#999"/>
<g font-size="8" fill="#666" text-anchor="end"><text x="16" y="203">65%</text><text x="16" y="123">75%</text><text x="16" y="43">85%</text></g>
<g>
<path d="M30 200V46h28v154z" fill="#00c800"/><path d="M58 46l8-7v154l-8 7z" fill="#008800"/><path d="M30 46l8-7h28l-8 7z" fill="#66ff66"/>
<path d="M70 200V82h28v118z" fill="#ff7f00"/><path d="M98 82l8-7v118l-8 7z" fill="#b35900"/><path d="M70 82l8-7h28l-8 7z" fill="#ffb366"/>
<path d="M110 200V115h28v85z" fill="#0050ff"/><path d="M138 115l8-7v85l-8 7z" fill="#0033a0"/><path d="M110 115l8-7h28l-8 7z" fill="#6699ff"/>
<path d="M150 200V154h28v46z" fill="#d000ff"/><path d="M178 154l8-7v46l-8 7z" fill="#8a00a8"/><path d="M150 154l8-7h28l-8 7z" fill="#e680ff"/>
<path d="M190 200V182h28v18z" fill="#ff0000"/><path d="M218 182l8-7v18l-8 7z" fill="#a00000"/><path d="M190 182l8-7h28l-8 7z" fill="#ff8080"/>
</g>
<g font-size="7" fill="#333" text-anchor="middle"><text x="44" y="212">Brewed</text><text x="84" y="212">Espresso</text><text x="124" y="212">Bakery</text><text x="164" y="212">Merch</text><text x="204" y="212">Beans</text></g>
</g>
<g transform="translate(590,70)">
<path d="M10 80A60 60 0 0 1 130 80" fill="none" stroke="#ff0000" stroke-width="14"/>
<path d="M70 80L40 40" stroke="#333" stroke-width="3"/>
<text x="70" y="104" text-anchor="middle" font-size="10" fill="#333">Margin</text>
<rect x="0" y="130" width="140" height="96" fill="#f6f6f6" stroke="#ccc"/>
<g font-size="9"><text x="8" y="148" fill="#333">Region</text><text x="96" y="148" fill="#333">vs Bud</text>
<text x="8" y="166" fill="#333">Northwest</text><text x="96" y="166" fill="#e00000">▬▬</text>
<text x="8" y="182" fill="#333">Mountain</text><text x="96" y="182" fill="#e00000">▬▬</text>
<text x="8" y="198" fill="#333">South</text><text x="96" y="198" fill="#00b000">▬▬</text>
<text x="8" y="214" fill="#333">Midwest</text><text x="96" y="214" fill="#e00000">▬▬</text></g>
</g>
</svg>
<figcaption>Don't build this. The region table really does show only coloured bars: that's how the original author left it.</figcaption>
</figure>

??? solution "What's wrong with it"
    | Problem | Why it hurts | Numbers that prove it |
    |---|---|---|
    | **Pie with {{ans:d4_pie_slices}} slices** | Nobody can compare angles that close | {{ans:d4_pie_mid_count}} slices fall between {{ans:d4_pie_mid_lo}} and {{ans:d4_pie_mid_hi}}. They look identical |
    | **Rainbow colours** | Colour means nothing, and the legend forces the eye back and forth 14 times | Red is the legend's first store, not a problem store |
    | **Online mixed in with cafés** | Compares a web shop with coffee shops | {{ans:d4_pie_largest}} is the biggest slice ({{ans:d4_pie_largest_share}}), and it sells no drinks at all |
    | **Closed store shown as if current** | {{ans:d4_pie_smallest}} is a sliver ({{ans:d4_pie_smallest_share}}) because it closed in October, not because it failed slowly | Context is missing |
    | **Truncated axis on bars** | Bar length is read as value | With the axis at 65%, {{ans:d4_gm_top_cat}} ({{ans:d4_gm_top}}) looks **{{ans:d4_trunc_ratio_visual}}×** the size of {{ans:d4_gm_low_cat}} ({{ans:d4_gm_low}}). The real ratio is {{ans:d4_trunc_ratio_true}}× |
    | **Fake 3D** | The side and top faces add ink and make bar tops ambiguous | |
    | **Gauge with no target or scale** | Takes a lot of space to show one number with no context | |
    | **Red/green only, no numbers** | Unreadable for many colour-blind readers, and meaningless without the values | |
    | **Title that says nothing (in red, in a novelty font)** | The most valuable words on the page are wasted | |
    | **No time context** | Which year? Compared with what? | |

??? solution "One good redesign"
    - Title that states the finding: *FY2026: sales up {{ans:core_yoy_fy26}}, but {{ans:d4_fy26_budget_short}} short of budget*.
    - KPI card row with prior-year reference labels (you built this in Lab 4.1).
    - **Sorted horizontal bar chart** of Net Sales by store, cafés only, in one colour, with the closed kiosk greyed out and labelled *closed Oct 2025*. Bean Club Online gets its own card, because it's a different business.
    - **Gross Margin % by category** as bars starting at zero with data labels, or as a dot plot if the differences are what matter. Either way, label the values.
    - Region vs budget as your Lab 4.1 matrix: numbers, plus icons with distinct shapes.
    - No gauge. If a target matters, show it as a reference line or as a card's reference label.

??? instructor "Running the critique"
    Give pairs four minutes, then go round the room collecting one problem per pair until the list is exhausted. Most groups find the pie, the 3D and the rainbow. Few spot the truncated axis until someone reads the axis labels aloud. Fewer still notice that the online store is in the pie. That's the best discussion: a chart can be well drawn and still answer the wrong question.

## Stretch goals

1. **Measure the measure.** In DAX query view, write two versions of `Net Sales PY` (one with `SAMEPERIODLASTYEAR`, one with `DATEADD ( 'Date'[Date], -1, YEAR )`). Run each inside a query grouped by store and month, several times. Is there a difference you can actually measure?
2. **Accessibility in the service.** Read about how report readers can turn on high-contrast mode, and check how your theme looks with Windows high-contrast turned on.
3. **Redesign it for real.** Build your paper redesign as a fifth page and put it next to your Lab 4.1 page. Which one would you hand the COO?

## What just happened

- **Performance analyzer turned "the report spins" into evidence**: a time per visual, and the exact query behind it in DAX query view. The usual fix was design: fewer visuals, with detail moved behind a drill-through.
- **Accessibility came down to habits**: alt text from a measure, tab order that matches reading order, contrast you've checked rather than guessed, and shapes and labels so colour is never the only signal.
- **Mobile layout gave phone users the 3-second view**, and nothing more.
- **The critique showed that bad charts mislead, not just look bad.** Every problem hid or distorted a number you know to be true.

**Next:** [Day 5 · The Café](day5.html) publishes this report, secures it and hands it over to the people who'll use it.
