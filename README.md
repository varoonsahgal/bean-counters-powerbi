# ☕ Bean Counters: a five-day Power BI bootcamp

**Live site:** https://varoonsahgal.github.io/bean-counters-powerbi/

A hands-on Power BI course built around one fictional company, **Bean Counter Coffee Co.** It has 13 cafés and an online bean club, plus two and a half years of messy data. Over five days learners take that data from raw files to a secured, published report:

| Day | Theme | You'll build |
|---|---|---|
| 1 · Green Beans | Connect & shape | Power Query pipelines over a folder of CSVs, a messy CRM export and a sideways budget. Query folding. |
| 2 · The Roast | Model | A star schema with two fact tables, a date table, and a model that VertiPaq likes |
| 3 · The Grind | DAX | Core measures, CALCULATE, fiscal time intelligence, ranking, user-defined functions |
| 4 · The Pour | Visualize | An exec overview, drill-through, tooltips, field parameters, and a "heat check" of weather vs iced drinks |
| 5 · The Café | Publish, secure & scale | Row-level security, workspaces and apps, incremental refresh, PBIP/TMDL/Git, and a capstone |

Every number quoted in a lab ("you should see 383,088 rows") is **computed at build time**, so the material can't drift from the data.

## What's in the repo

```
content/            the course, one Markdown file per page
data/               generated CSVs (git-ignored; rebuild with generate_data.py)
docs/               the built GitHub Pages site (commit this)
site/assets/        CSS, JS, favicon
site/downloads/     report theme, Day 3 DAX catch-up script (also packed into BeanCounter.zip)
sql/                optional SQL Server load script (Lab 1.4 track A)
tools/
  generate_data.py  seeded synthetic data generator: raw (messy) and clean (star schema)
  validate.py       the "test kitchen": recomputes every answer, lints every code block
  checks/           one module per day: DuckDB "DAX twin" answers + data tests
  mlint/            Microsoft's Power Query M parser (Node) for syntax-checking M
  inspect_pbix.py   inspect / self-check a .pbix on any OS (pbixray)
  build_site.py     Markdown → themed static site in docs/
  templates/        Jinja2 page templates
```

## Build it yourself (macOS, Linux or Windows)

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
(cd tools/mlint && npm install)          # Node 18+

.venv/bin/python tools/generate_data.py  # writes data/raw and data/clean (seeded, repeatable)
.venv/bin/python tools/validate.py       # must say RESULT: ALL GREEN
.venv/bin/python tools/build_site.py     # validates, then writes docs/
python3 -m http.server -d docs 8000      # preview at http://localhost:8000
```

`validate.py` does four things:

- recomputes every `{{ans:key}}` in the content with DuckDB SQL, written independently of the DAX shown to learners
- replays the Day 1 Power Query logic in pandas and checks it against the clean files
- parses every `m` block with Microsoft's own M parser
- lints every `dax` block (balanced brackets, known functions, real tables and columns) and every `sql` block

If any of those fail, the build stops.

### Adding a checkpoint number

1. Add a key to the right `tools/checks/dayN.py` → `answers()`, e.g. `a["d3_top_store"] = (value, "text")`.
2. Write `{{ans:d3_top_store}}` in the Markdown.
3. Rebuild. An unknown key fails the build.

## Publishing

GitHub Pages serves `docs/` from the `main` branch (Settings → Pages → Deploy from a branch → `main` / `/docs`).

## Licence and data

All people, stores and transactions are synthetic. The course text and code are yours to adapt for your own teaching.
