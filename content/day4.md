---
title: "Day 4 · The Pour"
nav: Day 4 overview
tag: "D4"
kicker: "Day 4 · Visualize · Dark roast"
subtitle: "Great espresso in a paper cup still tastes like the cup. Today your model and measures become pages people read: designed for a reader, honest with the numbers, and usable by everyone."
duration: 6.5 hours
---

## Today at a glance

<ul class="agenda">
<li><span class="t">09:00 – 09:40</span><span class="a"><a href="#design-before-pixels">Design before pixels</a></span><span class="d">Audience and purpose, the 3-30-300 rule, Z-pattern layout, a wireframe for the exec page</span></li>
<li><span class="t">09:40 – 10:15</span><span class="a"><a href="#choosing-the-right-visual">Choosing the right visual · colour · themes</a></span><span class="d">Visuals by question, colour with a job, theme JSON, cards, style presets</span></li>
<li class="brk"><span class="t">10:15 – 10:30</span><span class="a">Break</span></li>
<li><span class="t">10:30 – 11:40</span><span class="a"><a href="lab-4-1.html">Lab 4.1 · The morning briefing</a></span><span class="d">Theme, KPI cards, actual vs prior year, a matrix with three kinds of conditional formatting</span></li>
<li><span class="t">11:40 – 12:15</span><span class="a"><a href="#interactivity">Interactivity</a></span><span class="d">Slicers vs the filter pane, edit interactions, drill-down vs drill-through, report-page tooltips</span></li>
<li class="brk"><span class="t">12:15 – 13:00</span><span class="a">Lunch</span></li>
<li><span class="t">13:00 – 13:55</span><span class="a"><a href="lab-4-2.html">Lab 4.2 · Behind the counter</a></span><span class="d">A drill-through store page, an hourly tooltip, drilling a fiscal hierarchy</span></li>
<li><span class="t">13:55 – 14:20</span><span class="a"><a href="#bookmarks-buttons-and-field-parameters">Bookmarks, buttons &amp; field parameters</a></span><span class="d">Letting the reader change the question without a new page for every variation</span></li>
<li class="brk"><span class="t">14:20 – 14:35</span><span class="a">Break</span></li>
<li><span class="t">14:35 – 15:35</span><span class="a"><a href="lab-4-3.html">Lab 4.3 · The heat check</a></span><span class="d">A bookmark toggle, a metric switcher, and a scatter that proves the weather sells iced drinks</span></li>
<li><span class="t">15:35 – 15:55</span><span class="a"><a href="#performance-and-accessibility">Performance &amp; accessibility</a></span><span class="d">Performance analyzer, alt text, tab order, contrast, never colour alone, mobile layout</span></li>
<li><span class="t">15:55 – 16:35</span><span class="a"><a href="lab-4-4.html">Lab 4.4 · Quality control</a></span><span class="d">Time your visuals, audit accessibility, critique and redesign a deliberately bad page</span></li>
<li><span class="t">16:35 – 16:45</span><span class="a"><a href="#knowledge-check">Knowledge check &amp; wrap</a></span></li>
</ul>

By the end of today you can:

- sketch a page from the reader's question, with the 3-second answer top left ([Lab 4.1](lab-4-1.html))
- apply a theme, and use conditional formatting so the exceptions find the reader ([Lab 4.1](lab-4-1.html))
- give readers the next click: drill-through, report-page tooltips, drill-down and edit interactions ([Lab 4.2](lab-4-2.html))
- let readers change the question themselves with bookmarks and field parameters ([Lab 4.3](lab-4-3.html))
- put a number on a pattern with a scatter chart and a DAX query ([Lab 4.3](lab-4-3.html))
- time a page with Performance analyzer, make it work by keyboard, screen reader and phone, and spot a chart that misleads ([Lab 4.4](lab-4-4.html))

## Design before pixels

Most bad reports aren't the tool's fault. Somebody opened a blank canvas and started dragging fields. Before you touch Desktop, answer three questions on paper:

1. **Who reads this?** The COO on a phone at 7:30am needs something different from a store manager planning next week's rota.
2. **What decision does it support?** "Which stores need a visit this week" is a decision. "Sales dashboard" is not.
3. **What do they do next?** If the answer is "ask a follow-up question", the report should answer it in one click.

For Bean Counter's exec page, the answers are: the leadership team; "are we on track for the year, and where aren't we?"; and "open the store that's off track".

### The 3-30-300 rule

A useful rule of thumb says a report should work at three speeds:

| Time | The reader wants… | So the page has… |
|---|---|---|
| **3 seconds** | "Are we OK?" | A row of KPI cards, top left, with comparison to target or last year |
| **30 seconds** | "Where is it good or bad?" | A trend and a breakdown, with colour pointing at the exceptions |
| **300 seconds** | "Why?" | Drill-through pages, tooltips and detail tables, one click away and not on the front page |

The most common failure is putting the 300-second detail on the 3-second page. A 40-row table on the landing page means nobody gets past second three.

### Layout follows the eye

Readers of left-to-right languages scan a page roughly in a **Z**: top left, across, down to the left, across again. Put the most important thing where the eye lands first. Group related visuals, align them to a grid, and leave white space. Space is free, and it makes a page look calm rather than crowded.

<figure class="diagram">
<svg viewBox="0 0 760 330" role="img" aria-label="Wireframe of the executive page: a title bar with Fiscal Year and Channel slicers; a row of five KPI cards; below, a wide line chart of Net Sales against prior year on the left and a Region and Store matrix on the right. Numbered badges show the Z-shaped reading order: title, slicers, KPI cards, trend, matrix.">
<rect x="10" y="10" width="740" height="310" rx="14" fill="var(--surface-2)" stroke="var(--line-2)"/>
<rect x="26" y="24" width="420" height="34" rx="8" fill="var(--surface)" stroke="var(--line-2)"/>
<text x="40" y="46" font-family="var(--font-display)" font-weight="700" font-size="15" fill="var(--ink)">FY2026 · Morning briefing</text>
<rect x="472" y="24" width="124" height="34" rx="8" fill="var(--surface)" stroke="var(--line-2)"/>
<text x="534" y="46" text-anchor="middle" font-size="11" fill="var(--ink-2)">Fiscal Year ▾</text>
<rect x="606" y="24" width="128" height="34" rx="8" fill="var(--surface)" stroke="var(--line-2)"/>
<text x="670" y="46" text-anchor="middle" font-size="11" fill="var(--ink-2)">Channel ▾</text>
<g font-size="10" fill="var(--muted)" text-anchor="middle">
<rect x="26" y="70" width="134" height="62" rx="8" fill="var(--surface)" stroke="var(--line-2)"/><text x="93" y="92">Net Sales</text><rect x="52" y="102" width="82" height="14" rx="3" fill="var(--copper)" opacity=".75"/>
<rect x="172" y="70" width="134" height="62" rx="8" fill="var(--surface)" stroke="var(--line-2)"/><text x="239" y="92">YoY %</text><rect x="198" y="102" width="82" height="14" rx="3" fill="var(--copper)" opacity=".75"/>
<rect x="318" y="70" width="134" height="62" rx="8" fill="var(--surface)" stroke="var(--line-2)"/><text x="385" y="92">Gross Margin %</text><rect x="344" y="102" width="82" height="14" rx="3" fill="var(--copper)" opacity=".75"/>
<rect x="464" y="70" width="134" height="62" rx="8" fill="var(--surface)" stroke="var(--line-2)"/><text x="531" y="92">Orders</text><rect x="490" y="102" width="82" height="14" rx="3" fill="var(--copper)" opacity=".75"/>
<rect x="610" y="70" width="124" height="62" rx="8" fill="var(--surface)" stroke="var(--line-2)"/><text x="672" y="92">Avg Ticket</text><rect x="632" y="102" width="82" height="14" rx="3" fill="var(--copper)" opacity=".75"/>
</g>
<rect x="26" y="146" width="404" height="160" rx="8" fill="var(--surface)" stroke="var(--line-2)"/>
<text x="40" y="166" font-size="11" font-weight="700" fill="var(--ink-2)">Net Sales vs prior year, by month</text>
<path d="M46 270 L96 262 L146 258 L196 246 L246 228 L296 214 L346 236 L396 222" fill="none" stroke="var(--copper)" stroke-width="3"/>
<path d="M46 286 L96 284 L146 280 L196 272 L246 256 L296 244 L346 260 L396 238" fill="none" stroke="var(--muted)" stroke-width="2" stroke-dasharray="5 4"/>
<rect x="444" y="146" width="290" height="160" rx="8" fill="var(--surface)" stroke="var(--line-2)"/>
<text x="458" y="166" font-size="11" font-weight="700" fill="var(--ink-2)">Region › Store</text>
<g font-size="10" fill="var(--ink-2)">
<text x="458" y="190">Northwest</text><text x="610" y="190">▲</text><circle cx="700" cy="186" r="5" fill="var(--sage)"/>
<text x="470" y="210">Capitol Hill</text><text x="610" y="210">▲</text><circle cx="700" cy="206" r="5" fill="var(--berry)"/>
<text x="470" y="230">Ballard</text><text x="610" y="230">▲</text><circle cx="700" cy="226" r="5" fill="var(--berry)"/>
<text x="458" y="250">Mountain</text><text x="610" y="250">▲</text><circle cx="700" cy="246" r="5" fill="var(--caramel)"/>
<text x="458" y="270">South</text><text x="610" y="270">▲</text><circle cx="700" cy="266" r="5" fill="var(--caramel)"/>
<text x="458" y="290">Midwest</text><text x="610" y="290">▲</text><circle cx="700" cy="286" r="5" fill="var(--berry)"/>
</g>
<g><circle cx="26" cy="24" r="9" fill="var(--copper)"/><text x="26" y="27.5" text-anchor="middle" font-size="10" font-weight="700" fill="#fff">1</text><circle cx="472" cy="24" r="9" fill="var(--copper)"/><text x="472" y="27.5" text-anchor="middle" font-size="10" font-weight="700" fill="#fff">2</text><circle cx="26" cy="70" r="9" fill="var(--copper)"/><text x="26" y="73.5" text-anchor="middle" font-size="10" font-weight="700" fill="#fff">3</text><circle cx="26" cy="146" r="9" fill="var(--copper)"/><text x="26" y="149.5" text-anchor="middle" font-size="10" font-weight="700" fill="#fff">4</text><circle cx="444" cy="146" r="9" fill="var(--copper)"/><text x="444" y="149.5" text-anchor="middle" font-size="10" font-weight="700" fill="#fff">5</text></g>
<text x="740" y="316" text-anchor="end" font-size="10" fill="var(--copper)">① → ⑤ reading order (a Z across the page)</text>
</svg>
<figcaption>The exec page you'll build in Lab 4.1. Three seconds: the cards. Thirty seconds: the trend and the matrix. Three hundred seconds: one right-click away, on the drill-through page.</figcaption>
</figure>

!!! tip "Sketch first, honestly"
    Five minutes with a pen, or boxes on a slide, saves an hour of nudging visuals around. Show the sketch to a reader *before* you build. "Where would you look first?" is the cheapest usability test there is.

## Choosing the right visual

Pick the visual from the **question**, not from the gallery. Almost every business question is one of six kinds:

| The question is about… | Example at Bean Counter | Reach for | Avoid |
|---|---|---|---|
| **Comparison** | Which stores sold most this year? | Bar chart, sorted (horizontal when labels are long) | Pie with more than a few slices; 3D anything |
| **Trend** | Are sales growing, and is growth slowing? | Line chart (with a prior-year line for context) | Columns for 30+ periods; stacked areas for many series |
| **Part-to-whole** | What share of sales is mobile ordering? | 100% stacked bar, or a donut with 2–4 parts | Pie with 14 slices |
| **Distribution** | When in the day do people buy? | Column chart by hour, histogram | Averages alone (they hide the shape) |
| **Relationship** | Does hot weather sell iced drinks? | Scatter, with a trend line | Two lines on two axes that "look related" |
| **Detail / lookup** | What did Capitol Hill sell last month by category? | Matrix or table, with conditional formatting | A table as the landing page |

For the single most important number, use a **card**. The current card visual has been generally available since November 2025, and the original is now called the *legacy* card. It holds several values in one container, each with **reference labels**: smaller secondary values such as "vs PY". Recent releases also let a card carry a small trend chart under the value. If your version can't, a slim line chart directly beneath the card does the same job.

!!! warning "Truncated axes lie"
    The eye reads a bar's value from its length. Start a bar chart's axis at 65% and an 84% bar looks *nine times* the size of a 67% bar. Bars and columns start at zero, always. Lines and scatter plots may zoom in, because there you read position, not length. You'll catch this one red-handed in Lab 4.4.

### Colour with a job

Colour is the strongest signal on the page, so use it sparingly and on purpose:

- **One highlight colour** for "look here", and **greys** for context. If everything is bright, nothing is.
- **Sentiment colours** (good / neutral / bad) mean only that, everywhere in the report. If green means "above budget" on page one, it can't mean "Mountain region" on page two.
- **Never colour alone.** About one in twelve men has some form of colour vision deficiency, and red/green is the most common confusion. Pair colour with an icon, a label or position.
- **Consistent category colours.** If Espresso Bar is copper on one page, it's copper on every page.

### Themes: style once, apply everywhere

A **theme** is a JSON file that sets the palette, sentiment colours, fonts and default formatting for every visual. Import it once (**View → Themes → Browse for themes**) and every new visual starts on-brand. The course theme, `bean-counter-theme.json`, is in the course zip and at [downloads/bean-counter-theme.json](downloads/bean-counter-theme.json).

```json
{
  "name": "Bean Counter Crema",
  "dataColors": ["#B0602A", "#3B6A8A", "#E8B468", "#47704F", "#6D4A7E"],
  "good": "#47704F",
  "neutral": "#A87318",
  "bad": "#A3393D",
  "textClasses": {
    "callout": { "fontFace": "Segoe UI Semibold", "fontSize": 28, "color": "#2A1A12" }
  }
}
```

Three layers decide how a visual looks, and the most specific one wins:

1. the **theme**, for the whole report
2. any **style preset** you pick for that visual: a named bundle of formatting, such as a "minimal" layout for buttons, slicers and charts, which arrived with the modern visual defaults
3. whatever you change by hand in the **Format** pane

!!! note "2026 defaults"
    New reports now start on a more modern base theme with refreshed visual defaults, and the theme formatting panes moved out of preview in 2026. Reports created earlier keep their old look until you change the theme. If a screenshot in a blog post looks different from your screen, that's usually why.

## Interactivity

### Slicers or the filter pane?

| | Slicer (on the canvas) | Filter pane |
|---|---|---|
| Visible | Always, and it takes space | Collapsible, out of the way |
| Best for | The two or three filters everyone uses (Fiscal Year, Channel) | Everything else, and filters you want to lock or hide |
| Scope | One page, or several with **Sync slicers** | Visual, page or all pages |

Power BI has several slicer types: the classic slicer (list, dropdown, between), the **button slicer**, the **list slicer**, and the **text slicer** for search-style filtering. They all do the same job: put a filter in the reader's hands.

### Every visual talks to every other visual

Click a bar and the rest of the page responds. Columns and bars **highlight** (the selected part darkens and the rest fades), and most other visuals **filter**. You control this for each pair of visuals with **Format → Edit interactions**: select the source visual, then pick *Filter*, *Highlight* or *None* on each target. Use *None* when a visual is context that shouldn't move, such as a company-wide total next to a store breakdown.

### Drill-down vs drill-through

<figure class="diagram">
<svg viewBox="0 0 760 190" role="img" aria-label="Drill-down moves down a hierarchy inside the same visual, from fiscal year to quarter to month. Drill-through jumps from a store row on one page to a separate Store Detail page filtered to that store.">
<defs><marker id="dd4" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="var(--muted)"/></marker></defs>
<text x="20" y="26" font-weight="700" font-size="14" fill="var(--ink)">Drill-down: same visual, next level</text>
<rect x="20" y="40" width="100" height="40" rx="8" fill="var(--surface-2)" stroke="var(--line-2)"/><text x="70" y="65" text-anchor="middle" font-size="12" fill="var(--ink)">FY2026</text>
<rect x="150" y="40" width="100" height="40" rx="8" fill="var(--surface-2)" stroke="var(--line-2)"/><text x="200" y="65" text-anchor="middle" font-size="12" fill="var(--ink)">FQ1 … FQ4</text>
<rect x="280" y="40" width="100" height="40" rx="8" fill="var(--surface-2)" stroke="var(--line-2)"/><text x="330" y="65" text-anchor="middle" font-size="12" fill="var(--ink)">Months</text>
<path d="M122 60H146M252 60H276" stroke="var(--muted)" stroke-width="2" marker-end="url(#dd4)"/>
<text x="20" y="112" font-size="11" fill="var(--ink-2)">A hierarchy on one axis. The arrows in the</text><text x="20" y="128" font-size="11" fill="var(--ink-2)">visual header move between levels.</text>
<text x="420" y="26" font-weight="700" font-size="14" fill="var(--ink)">Drill-through: a new page, pre-filtered</text>
<rect x="420" y="40" width="130" height="110" rx="8" fill="var(--surface-2)" stroke="var(--line-2)"/>
<text x="434" y="60" font-size="11" font-weight="700" fill="var(--ink-2)">Exec matrix</text>
<rect x="430" y="70" width="110" height="16" rx="3" fill="var(--surface)"/><rect x="430" y="90" width="110" height="16" rx="3" fill="var(--caramel)" opacity=".5"/><text x="436" y="102" font-size="10" fill="var(--ink)">Capitol Hill</text><rect x="430" y="110" width="110" height="16" rx="3" fill="var(--surface)"/>
<path d="M552 98H606" stroke="var(--copper)" stroke-width="2.5" marker-end="url(#dd4)"/>
<text x="579" y="90" text-anchor="middle" font-size="10" fill="var(--copper)">right-click</text>
<rect x="610" y="40" width="130" height="110" rx="8" fill="var(--surface)" stroke="var(--copper)"/>
<text x="624" y="60" font-size="11" font-weight="700" fill="var(--ink)">Store Detail</text>
<text x="624" y="78" font-size="10" fill="var(--ink-2)">Capitol Hill only</text>
<rect x="624" y="88" width="46" height="24" rx="4" fill="var(--surface-2)"/><rect x="678" y="88" width="46" height="24" rx="4" fill="var(--surface-2)"/>
<rect x="624" y="118" width="100" height="22" rx="4" fill="var(--surface-2)"/>
<text x="420" y="168" font-size="11" fill="var(--ink-2)">The target page declares a drill-through field</text><text x="420" y="184" font-size="11" fill="var(--ink-2)">(Stores[StoreName]) and gets a back button.</text>
</svg>
<figcaption>Drill-down answers "break this number down". Drill-through answers "tell me everything about this one thing".</figcaption>
</figure>

### Report-page tooltips

Hovering shows a tooltip, which by default lists the values under the mouse. A **report-page tooltip** replaces that list with a small page of visuals, filtered to whatever you're hovering over. Hover over Capitol Hill and see its hourly sales pattern without leaving the page. It's the cheapest 300-second detail there is: no click, no new page, gone when the mouse moves.

## Bookmarks, buttons and field parameters

Sooner or later someone asks for "the same chart, but by orders instead of sales", then "by channel instead of region". Don't build twelve pages. Use these three tools:

| Tool | What it does | Use it for |
|---|---|---|
| **Bookmark** | Saves a page's state: filters, slicers, visibility, sort and drill level | Pre-set views ("Iced drinks only"), show/hide panels, guided stories |
| **Button** | Triggers an action: bookmark, page navigation, drill-through, back, Q&A, web URL | Navigation and toggles readers can find |
| **Field parameter** | A small table of fields or measures that a slicer can swap into a visual | Metric switchers and dimension switchers in *one* visual |

The **page navigator** and **bookmark navigator** (**Insert → Buttons → Navigator**) build a row of buttons automatically and keep it up to date when you add pages or bookmarks.

You create field parameters with **Modeling → New parameter → Fields**. They've been generally available since July 2025. Behind the dialog is a DAX table you can read and edit:

```dax
Metric = {
    ( "Net Sales", NAMEOF ( '_Measures'[Net Sales] ), 0 ),
    ( "Orders", NAMEOF ( '_Measures'[Orders] ), 1 ),
    ( "Avg Ticket", NAMEOF ( '_Measures'[Avg Ticket] ), 2 ),
    ( "Gross Margin %", NAMEOF ( '_Measures'[Gross Margin %] ), 3 )
}
```

!!! why "Why not just put four measures on the chart?"
    Four measures with different units (dollars, counts, percentages) on one axis make an unreadable chart. A field parameter shows one at a time, and the reader chooses which. The axis, title and formatting follow the chosen measure.

## Performance and accessibility

### Find the slow visual, don't guess

**Optimize → Performance analyzer → Start recording → Refresh visuals** times every visual on the page and splits each visual's time into three parts:

- **DAX query**: the time the engine took. Large here means a heavy measure or a big model scan.
- **Visual display**: the time drawing took. Large here means too many points or a complex custom visual.
- **Other**: waiting for other visuals in the queue. The more visuals on a page, the more they wait for each other.

Expand any visual and choose **Run in DAX query view** (or **Copy query**) to get the exact query it sent. You can then test and tune it in DAX query view, the same place you tested measures on Day 3.

The usual culprits are predictable:

- too many visuals on one page (each one sends at least one query)
- a table of every sales line
- measures that iterate over big tables in every cell of a large matrix
- *Show items with no data* turned on for a field with many distinct values

### Everyone can read it

Accessibility isn't a separate project. It's a handful of habits:

| Habit | Where |
|---|---|
| **Alt text** on every visual, saying what it shows and the takeaway (it can be a measure, so it updates) | Format → General → Alt text |
| **Tab order** that follows the reading order, with decorative shapes hidden from it | View → Selection → Tab order |
| **Contrast** of at least 4.5:1 for text; no light grey on cream | Theme and Format pane |
| **Never colour alone**: icons, labels or markers carry the same meaning | Conditional formatting icons, data labels, line markers |
| **Titles that say the point** ("Iced drinks rise with temperature"), not the field list ("Iced Share by Avg High Temp") | Format → General → Title |
| **Keyboard and screen-reader users** can reach a visual's data as a table (**Alt+Shift+F11**, *Show as a table*) | Built in, so keep visuals simple enough for it to make sense |

### Phones

**View → Mobile layout** gives each page a phone-shaped canvas. Drag the visuals you want onto it, in the order you want, and format them differently there if you like. It's the same visuals and the same model in a different arrangement. Plan it for the 3-second layer only: cards and one trend.

## Knowledge check

??? question "1. A store manager asks for 'a dashboard with everything on it'. What three questions do you ask before you open Desktop?"
    Who will read it (and on what device)? What decision does it support? What will they do next once they've seen it? The answers decide what goes on the landing page (the 3-second layer), what's one click away (30 seconds) and what lives on drill-through or tooltip pages (300 seconds).

??? question "2. Why does a bar chart's axis have to start at zero when a line chart's doesn't?"
    We read bars by **length**. Cut the axis and the length ratios lie: in Lab 4.4 an {{ans:d4_gm_top}} bar looks {{ans:d4_trunc_ratio_visual}}× the size of a {{ans:d4_gm_low}} bar, when the real ratio is {{ans:d4_trunc_ratio_true}}×. We read lines and scatter points by **position**, so zooming in to show variation is fair, as long as the axis is labelled.

??? question "3. Drill-down or drill-through: 'show me this year's sales by quarter, then by month'?"
    **Drill-down.** It's one measure moving down a hierarchy inside the same visual. Drill-through is for jumping to a separate page about one thing (a store, a product) with that thing pre-filtered.

??? question "4. Your conditional formatting rule says *green if value ≥ 0 Percent*, and stores that are 2% under budget turn green. Why?"
    In the rules dialog, **Percent** means *percent of the range* between the lowest and highest values in the column, not the value itself. "0 Percent" is the column's minimum, so every store above the worst one passes, including one at −2%. Choose **Number** and type the decimal thresholds instead (0, −0.05).

??? question "5. Performance analyzer shows a visual with a tiny *DAX query* time but a huge *Other* time. What's going on, and what do you do?"
    *Other* is mostly waiting for other visuals to finish. The visual isn't slow; the page is busy. Reduce the number of visuals (combine cards into one card visual, move detail to drill-through or tooltip pages), then measure again.

## Wrap and catch-up

**Done today:** a themed, interactive report with an exec page, a drill-through store page, an hourly tooltip, a metric switcher and a heat-check page, timed and audited. Save it as `BeanCounter_Day4.pbix`.

**Behind?** Day 5 publishes and secures this report. Missing Day 3 measures: open your Day 2 model, paste [`day3-measures.dax`](downloads/day3-measures.dax) into **DAX query view**, run it and click **Update model with changes**. Then build at least the [Lab 4.1](lab-4-1.html) exec page. Day 5's security and publishing labs need a report to protect, not a perfect one.
