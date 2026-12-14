"""
Builds the Bean Counters GitHub Pages site from content/*.md into docs/.

  .venv/bin/python tools/build_site.py          (runs validate.py first unless --no-validate)
  preview while authoring one day (doesn't touch docs/):
  .venv/bin/python tools/validate.py --only day3 &&
  .venv/bin/python tools/build_site.py --no-validate --lenient --answers build/only-day3 --out /tmp/preview

Markdown extras
  {{ans:key}}               a number computed by tools/validate.py (build fails if the key is unknown)
  !!! check "Checkpoint"     an order-ticket checkpoint     (also: note tip warning why mac service story danger)
  ??? solution "Show me"     a collapsible solution          (also: hint answer instructor)
  === "Tab"                 tabbed content
  - [ ] step                a lab step (persisted checkbox + progress bar)
  ```dax / ```m / ```tmdl / ```sql / ```json / ```powershell / ```bash   code with copy button
"""
from __future__ import annotations

import html
import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import markdown
from jinja2 import Environment, FileSystemLoader, select_autoescape
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name
from pygments.util import ClassNotFound

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"
OUT = ROOT / "docs"
SITE = ROOT / "site"
BUILD = ROOT / "build"
sys.path.insert(0, str(ROOT / "tools"))

COURSE = {
    "name": "Bean Counters",
    "tagline": "A five-day, hands-on Power BI bootcamp",
    "company": "Bean Counter Coffee Co.",
    "repo": "https://github.com/varoonsahgal/bean-counters-powerbi",
}

DAYS = [
    {"n": 1, "slug": "day1", "name": "Green Beans", "theme": "Connect & shape", "roast": "Unroasted · raw data",
     "color": "var(--roast-1)",
     "topics": ["Power BI landscape & licensing", "Get Data & storage modes", "Power Query cleaning", "Reshape: unpivot, append, merge", "Upstream thinking & query folding"],
     "labs": ["lab-1-1", "lab-1-2", "lab-1-3", "lab-1-4"]},
    {"n": 2, "slug": "day2", "name": "The Roast", "theme": "Model", "roast": "Light roast · structure",
     "color": "var(--roast-2)",
     "topics": ["Star schema & grain", "Relationships & filter flow", "Date tables", "Multiple facts", "VertiPaq & model hygiene"],
     "labs": ["lab-2-1", "lab-2-2", "lab-2-3", "lab-2-4"]},
    {"n": 3, "slug": "day3", "name": "The Grind", "theme": "DAX", "roast": "Medium roast · logic",
     "color": "var(--roast-3)",
     "topics": ["Measures vs columns", "Row context & iterators", "CALCULATE & filter context", "Time intelligence", "Ranking, UDFs & DAX query view"],
     "labs": ["lab-3-1", "lab-3-2", "lab-3-3", "lab-3-4"]},
    {"n": 4, "slug": "day4", "name": "The Pour", "theme": "Visualize", "roast": "Dark roast · story",
     "color": "var(--roast-4)",
     "topics": ["Dashboard design & themes", "Choosing visuals", "Drill-through & tooltips", "Bookmarks & field parameters", "Performance & accessibility"],
     "labs": ["lab-4-1", "lab-4-2", "lab-4-3", "lab-4-4"]},
    {"n": 5, "slug": "day5", "name": "The Café", "theme": "Publish, secure & scale", "roast": "Espresso · production",
     "color": "var(--roast-5)",
     "topics": ["Workspaces, apps & sharing", "Row-level security", "Refresh, gateways & incremental refresh", "Dataflows & layered architecture", "Capstone: FY26 review"],
     "labs": ["lab-5-1", "lab-5-2", "lab-5-3", "capstone"]},
]

# Sidebar: (group title, colour, [slugs])
NAV = [
    ("Start here", "var(--copper)", ["index", "start", "mac"]),
    ("Day 1 · Green Beans", "var(--roast-1)", ["day1", "lab-1-1", "lab-1-2", "lab-1-3", "lab-1-4"]),
    ("Day 2 · The Roast", "var(--roast-2)", ["day2", "lab-2-1", "lab-2-2", "lab-2-3", "lab-2-4"]),
    ("Day 3 · The Grind", "var(--roast-3)", ["day3", "lab-3-1", "lab-3-2", "lab-3-3", "lab-3-4"]),
    ("Day 4 · The Pour", "var(--roast-4)", ["day4", "lab-4-1", "lab-4-2", "lab-4-3", "lab-4-4"]),
    ("Day 5 · The Café", "var(--roast-5)", ["day5", "lab-5-1", "lab-5-2", "lab-5-3", "capstone"]),
    ("Reference", "var(--muted)", ["ref-dax", "ref-m", "data", "troubleshooting", "glossary", "instructor"]),
]

# ------------------------------------------------------------------ highlighting
DAX_KW = r"VAR|RETURN|DEFINE|MEASURE|EVALUATE|ORDER\s+BY|ASC|DESC|IN|NOT|AND|OR|TRUE|FALSE|FUNCTION|COLUMN|TABLE"
DAX_RE = re.compile(r"""
    (?P<c>//[^\n]*|--[^\n]*|/\*.*?\*/)
  | (?P<s>"(?:[^"]|"")*")
  | (?P<tq>'[^'\n]+')(?=\s*\[)
  | (?P<tb>\b[A-Za-z_][\w]*)(?=\[)
  | (?P<col>\[[^\]\n]+\])
  | (?P<n>\b\d+(?:\.\d+)?\b)
  | (?P<f>\b[A-Za-z_][\w\.]*)(?=\s*\()
  | (?P<k>\b(?:""" + DAX_KW + r""")\b)
  | (?P<op>&&|\|\||<>|>=|<=|[=+\-*/&<>])
""", re.X | re.S | re.I)

M_KW = r"let|in|each|if|then|else|true|false|null|and|or|not|type|meta|try|otherwise|error|as|is|section|shared"
M_RE = re.compile(r"""
    (?P<c>//[^\n]*|/\*.*?\*/)
  | (?P<id>\#"(?:[^"]|"")*")
  | (?P<s>"(?:[^"]|"")*")
  | (?P<col>\[[^\]\n]+\])
  | (?P<n>\b\d+(?:\.\d+)?\b)
  | (?P<k>\b(?:""" + M_KW + r""")\b)
  | (?P<f>\b[A-Z][A-Za-z0-9]*(?:\.[A-Z][A-Za-z0-9]*)+\b|\#(?:date|datetime|time|duration|table|shared)\b)
  | (?P<op>=>|<>|>=|<=|[=+\-*/&<>])
""", re.X | re.S)

TMDL_RE = re.compile(r"""
    (?P<c>///[^\n]*|//[^\n]*)
  | (?P<s>"(?:[^"]|"")*")
  | (?P<k>\b(?:createOrReplace|createOrAlter|ref|table|measure|column|function|role|tablePermission|partition|relationship|model|formatString|displayFolder|dataType|lineageTag|isHidden|summarizeBy|sortByColumn|fromColumn|toColumn|crossFilteringBehavior|isActive|modelPermission|expression)\b)
  | (?P<col>\[[^\]\n]+\])
  | (?P<n>\b\d+(?:\.\d+)?\b)
  | (?P<f>\b[A-Z][A-Z0-9\.]+(?=\s*\())
""", re.X | re.S)

CLASSMAP = {"c": "tok-c", "s": "tok-s", "tq": "tok-t", "tb": "tok-t", "col": "tok-col", "n": "tok-n", "f": "tok-f",
            "k": "tok-k", "op": "tok-op", "id": "tok-id"}


def tokenize(src: str, rx: re.Pattern) -> str:
    out, pos = [], 0
    for m in rx.finditer(src):
        out.append(html.escape(src[pos:m.start()]))
        kind = m.lastgroup
        cls = CLASSMAP[kind]
        if rx is DAX_RE and kind == "col":
            # [Measure] (no table before it) vs 'Table'[Column]
            prev = src[:m.start()].rstrip()
            cls = "tok-col" if prev.endswith("'") or re.search(r"\w$", src[:m.start()]) else "tok-m"
        out.append(f'<span class="{cls}">{html.escape(m.group(0))}</span>')
        pos = m.end()
    out.append(html.escape(src[pos:]))
    return "".join(out)


LANG_LABEL = {"dax": "DAX", "m": "Power Query M", "tmdl": "TMDL", "sql": "T-SQL", "json": "JSON",
              "powershell": "PowerShell", "bash": "Terminal", "text": "Text", "csv": "CSV", "python": "Python"}


def code_wrap(inner: str, lang: str, hl_class="") -> str:
    label = LANG_LABEL.get(lang, lang.upper())
    return (f'<div class="codeblock lang-{lang}"><div class="code-head"><span class="lang">{label}</span>'
            f'<button class="copy" type="button">Copy</button></div>'
            f'<pre class="{hl_class}"><code>{inner}</code></pre></div>')


def fence_formatter(source, language, css_class, options, md, **kwargs):
    src = source.rstrip("\n")
    if language == "dax":
        return code_wrap(tokenize(src, DAX_RE), "dax")
    if language == "m":
        return code_wrap(tokenize(src, M_RE), "m")
    if language == "tmdl":
        return code_wrap(tokenize(src, TMDL_RE), "tmdl")
    try:
        lexer = get_lexer_by_name({"sql": "tsql"}.get(language, language))
        body = highlight(src, lexer, HtmlFormatter(nowrap=True))
        return code_wrap(body, language, "highlight")
    except ClassNotFound:
        return code_wrap(html.escape(src), language)


LANGS = ["dax", "m", "tmdl", "sql", "json", "powershell", "bash", "text", "csv", "python"]


def make_md():
    return markdown.Markdown(extensions=[
        "admonition", "attr_list", "def_list", "footnotes", "md_in_html", "tables", "sane_lists",
        "toc",
        "pymdownx.details", "pymdownx.superfences", "pymdownx.tabbed", "pymdownx.tasklist", "pymdownx.keys",
        "pymdownx.mark", "pymdownx.smartsymbols", "pymdownx.betterem",
    ], extension_configs={
        "toc": {"permalink": False, "toc_depth": "2-3"},
        "pymdownx.superfences": {"custom_fences": [
            {"name": l, "class": l, "format": fence_formatter} for l in LANGS]},
        "pymdownx.tabbed": {"alternate_style": True},
        "pymdownx.tasklist": {"custom_checkbox": False, "clickable_checkbox": True},
    })


# ------------------------------------------------------------------ pages
def parse_front_matter(text: str):
    meta = {}
    if text.startswith("---"):
        end = text.find("\n---", 3)
        for line in text[3:end].strip().splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip().strip('"')
        text = text[end + 4:]
    return meta, text


def substitute_answers(text: str, answers: dict, where: str) -> str:
    def rep(m):
        k = m.group(1)
        if k not in answers:
            if "--lenient" in sys.argv:   # preview builds while other days are still being written
                return f"⟨{k}?⟩"
            raise SystemExit(f"{where}: unknown answer key '{k}' (run tools/validate.py)")
        return answers[k]["text"]
    return re.sub(r"\{\{\s*ans:([\w\-]+)\s*\}\}", rep, text)


def substitute_report(text: str, report: dict) -> str:
    s = report.get("summary", {})

    def rep(m):
        key = m.group(1)
        if key.startswith("summary."):
            key = key[len("summary."):]
        v = s
        for part in key.split("."):
            v = v.get(part, "") if isinstance(v, dict) else ""
        return f"{v:,}" if isinstance(v, int) else str(v)
    return re.sub(r"\{\{\s*report:([\w\.]+)\s*\}\}", rep, text)


def strip_tags(h: str) -> str:
    h = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", h, flags=re.S)
    h = re.sub(r"<[^>]+>", " ", h)
    return re.sub(r"\s+", " ", html.unescape(h)).strip()


def build_zip():
    dl = OUT / "downloads"
    dl.mkdir(parents=True, exist_ok=True)
    target = dl / "BeanCounter.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for folder in ("raw", "clean"):
            for f in sorted((ROOT / "data" / folder).rglob("*")):
                if f.is_file():
                    z.write(f, f"BeanCounter/{folder}/{f.relative_to(ROOT / 'data' / folder).as_posix()}")
        for f in sorted((SITE / "downloads").glob("*")):
            if f.is_file() and f.suffix != ".zip":
                z.write(f, f"BeanCounter/extras/{f.name}")
        for f in sorted((ROOT / "sql").glob("*.sql")):
            z.write(f, f"BeanCounter/extras/{f.name}")
        # self-check tool for any OS (pip install pbixray); see the "Mac test kitchen" page
        z.write(ROOT / "tools" / "inspect_pbix.py", "BeanCounter/extras/inspect_pbix.py")
        z.writestr("BeanCounter/README.txt", (
            "Bean Counter Coffee Co. - course data (fictional)\n"
            "=================================================\n\n"
            "Unzip so that this folder is C:\\BeanCounter\\ on Windows (or any folder you like - every lab\n"
            "uses a DataFolder parameter, so the path is set in exactly one place).\n\n"
            "raw\\     files exactly as 'delivered' - you clean these in Day 1\n"
            "clean\\   the same data already cleaned - use these to catch up at the start of Day 2\n"
            "extras\\  report theme, DAX catch-up scripts, SQL Server load script, inspect_pbix.py\n\n"
            "All people, stores and transactions are synthetic. Generated by tools/generate_data.py.\n"))
    return target


def check_links(out: Path):
    """Every internal href must point at a built file, and every #anchor at a real id on that page."""
    ids, broken = {}, []
    htmls = sorted(out.glob("*.html"))
    for f in htmls:
        ids[f.name] = set(re.findall(r'\bid="([^"]+)"', f.read_text(encoding="utf-8")))
    for f in htmls:
        text = f.read_text(encoding="utf-8")
        for href in re.findall(r'\bhref="([^"]+)"', text):
            if re.match(r"^(https?:|mailto:|data:|javascript:)", href) or href.startswith("//"):
                continue
            path, _, anchor = href.partition("#")
            path = path.split("?")[0]
            target = path or f.name
            if target.endswith(".html"):
                if target not in ids:
                    broken.append(f"{f.name}: {href} (no such page)")
                elif anchor and anchor not in ids[target]:
                    broken.append(f"{f.name}: {href} (no such anchor)")
            elif path and not (out / path).exists():
                broken.append(f"{f.name}: {href} (no such file)")
    return broken


def main():
    global OUT
    if "--out" in sys.argv:
        OUT = Path(sys.argv[sys.argv.index("--out") + 1]).resolve()
    if "--no-validate" not in sys.argv:
        r = subprocess.run([sys.executable, str(ROOT / "tools" / "validate.py")], cwd=ROOT)
        if r.returncode != 0 and "--force" not in sys.argv:
            raise SystemExit("validation failed - fix it or pass --force")
    src = Path(sys.argv[sys.argv.index("--answers") + 1]) if "--answers" in sys.argv else BUILD
    answers = json.loads((src / "answers.json").read_text())
    report = json.loads((src / "report.json").read_text())

    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SITE / "assets", OUT / "assets")
    (OUT / ".nojekyll").write_text("")
    for f in (SITE / "downloads").glob("*"):
        (OUT / "downloads").mkdir(parents=True, exist_ok=True)
        shutil.copy(f, OUT / "downloads" / f.name)
    zpath = build_zip()
    zip_mb = zpath.stat().st_size / 1e6

    env = Environment(loader=FileSystemLoader(ROOT / "tools" / "templates"), autoescape=select_autoescape(["html"]))
    import hashlib
    env.globals["asset_v"] = hashlib.sha1(b"".join((SITE / "assets" / f).read_bytes()
                                                   for f in ("css/site.css", "js/site.js"))).hexdigest()[:8]
    pages = {}
    for md_file in sorted(CONTENT.glob("*.md")):
        meta, body = parse_front_matter(md_file.read_text(encoding="utf-8"))
        slug = meta.get("slug", md_file.stem)
        body = substitute_answers(body, answers, md_file.name)
        body = substitute_report(body, report)
        body = body.replace("{{zip_mb}}", f"{zip_mb:.1f}")
        md = make_md()
        html_body = md.convert(body)
        # summary / admonition titles are flex rows (icon · text · chevron): keep mixed inline markup in ONE flex item
        html_body = re.sub(r"<summary>(.*?)</summary>", r'<summary><span class="ttl">\1</span></summary>', html_body, flags=re.S)
        html_body = re.sub(r'<p class="admonition-title">(.*?)</p>', r'<p class="admonition-title"><span class="ttl">\1</span></p>', html_body, flags=re.S)
        # wide tables (checkpoint tickets especially) scroll inside their own box instead of widening the page
        html_body = re.sub(r"<table>(.*?)</table>", r'<div class="tscroll"><table>\1</table></div>', html_body, flags=re.S)
        toc = [(t["id"], t["name"], t["level"]) for t in md.toc_tokens for t in [t] + t.get("children", [])
               if t["level"] in (2, 3)]
        toc = []
        for t in md.toc_tokens:
            toc.append((t["id"], strip_tags(t["name"]), 2))
            for c in t.get("children", []):
                toc.append((c["id"], strip_tags(c["name"]), 3))
        pages[slug] = {"slug": slug, "meta": meta, "html": html_body, "toc": toc,
                       "title": meta.get("title", slug), "nav": meta.get("nav", meta.get("title", slug)),
                       "tag": meta.get("tag", "")}

    pages.setdefault("index", {"slug": "index", "meta": {}, "html": "", "toc": [], "title": "Home", "nav": "Course home", "tag": ""})
    order = [s for _, _, slugs in NAV for s in slugs]
    missing = [s for s in order if s not in pages]
    nav = []
    for title, color, slugs in NAV:
        nav.append({"title": title, "color": color,
                    "items": [{"slug": s, "nav": pages[s]["nav"] if s in pages else s, "tag": pages[s]["tag"] if s in pages else "",
                               "missing": s not in pages} for s in slugs]})
    group_of = {s: g for g, _, slugs in NAV for s in slugs}

    search = []
    tpl = env.get_template("page.html")
    for slug, p in pages.items():
        if slug == "index":
            continue
        i = order.index(slug) if slug in order else -1
        prev_p = next((pages[order[j]] for j in range(i - 1, -1, -1) if order[j] in pages and order[j] != "index"), None) if i > 0 else None
        next_p = next((pages[order[j]] for j in range(i + 1, len(order)) if order[j] in pages), None) if i >= 0 else None
        out = tpl.render(course=COURSE, page=p, meta=p["meta"], nav=nav, group=group_of.get(slug, ""),
                         prev=prev_p, next=next_p, days=DAYS, is_lab=p["meta"].get("lab") == "true")
        (OUT / f"{slug}.html").write_text(out, encoding="utf-8")
        text = strip_tags(p["html"])
        search.append({"u": f"{slug}.html", "t": p["title"], "s": group_of.get(slug, "Course"),
                       "h": " · ".join(t[1] for t in p["toc"]), "x": text[:6000]})

    home = env.get_template("home.html").render(course=COURSE, nav=nav, days=DAYS, answers=answers,
                                                report=report["summary"], zip_mb=f"{zip_mb:.1f}", pages=pages,
                                                lab_count=sum(1 for d in DAYS for l in d["labs"] if l != "capstone"))
    (OUT / "index.html").write_text(home, encoding="utf-8")
    search.insert(0, {"u": "index.html", "t": "Course home", "s": "Start here",
                      "h": "Five days · the dataset · how it works", "x": "Bean Counters five-day Power BI bootcamp"})
    (OUT / "404.html").write_text(env.get_template("404.html").render(course=COURSE), encoding="utf-8")
    (OUT / "assets" / "search.json").write_text(json.dumps(search, separators=(",", ":")))

    broken = check_links(OUT)
    print(f"built {len(pages)} pages -> {OUT}/  (zip {zip_mb:.1f} MB)")
    if broken:
        print(f"  ✗ {len(broken)} broken internal link(s):")
        for b in broken[:40]:
            print("    ", b)
        if "--lenient" not in sys.argv:
            raise SystemExit("broken internal links - fix them (or --lenient while drafting)")
    if missing:
        print("  pages not written yet:", ", ".join(missing))


if __name__ == "__main__":
    main()
