/* Bean Counters site behaviour: theme, copy buttons, lab progress, scroll-spy, search, mobile nav. */
(function () {
  const root = document.documentElement;
  const KEY = "bc:";
  const store = {
    get(k, d) { try { const v = localStorage.getItem(KEY + k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem(KEY + k, JSON.stringify(v)); } catch (e) { /* private mode */ } },
    del(k) { try { localStorage.removeItem(KEY + k); } catch (e) { } }
  };

  /* ---------- theme */
  const themeBtn = document.getElementById("theme-toggle");
  if (themeBtn) themeBtn.addEventListener("click", () => {
    const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
    root.setAttribute("data-theme", next);
    store.set("theme", next);
  });

  /* ---------- mobile nav */
  const menuBtn = document.getElementById("menu-toggle");
  if (menuBtn) menuBtn.addEventListener("click", () => document.body.classList.toggle("nav-open"));
  document.addEventListener("click", (e) => {
    if (document.body.classList.contains("nav-open") && !e.target.closest(".sidebar") && !e.target.closest("#menu-toggle"))
      document.body.classList.remove("nav-open");
  });

  /* ---------- copy buttons */
  document.querySelectorAll(".codeblock .copy").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const code = btn.closest(".codeblock").querySelector("code").innerText.replace(/\n$/, "");
      try { await navigator.clipboard.writeText(code); } catch (e) {
        const ta = document.createElement("textarea"); ta.value = code; document.body.appendChild(ta); ta.select();
        document.execCommand("copy"); ta.remove();
      }
      const old = btn.textContent; btn.textContent = "Copied ✓"; setTimeout(() => (btn.textContent = old), 1400);
    });
  });

  /* ---------- lab step checkboxes + progress */
  const slug = document.body.dataset.slug;
  const boxes = Array.from(document.querySelectorAll(".prose .task-list-item input[type=checkbox]"));
  const fill = document.querySelector(".lab-progress .fill");
  const label = document.querySelector(".lab-progress .count");
  function refresh() {
    const done = boxes.filter((b) => b.checked).length;
    if (fill) fill.style.width = boxes.length ? (100 * done / boxes.length) + "%" : "0%";
    if (label) label.textContent = done + " / " + boxes.length + " steps";
    if (slug && boxes.length) store.set("p:" + slug, { done, total: boxes.length });
  }
  if (slug && boxes.length) {
    const saved = store.get("s:" + slug, []);
    boxes.forEach((b, i) => {
      b.disabled = false;
      b.checked = !!saved[i];
      b.closest(".task-list-item").classList.toggle("checked", b.checked);
      b.addEventListener("change", () => {
        b.closest(".task-list-item").classList.toggle("checked", b.checked);
        store.set("s:" + slug, boxes.map((x) => x.checked));
        refresh();
      });
    });
    refresh();
    const reset = document.querySelector(".lab-progress .reset");
    if (reset) reset.addEventListener("click", () => {
      boxes.forEach((b) => { b.checked = false; b.closest(".task-list-item").classList.remove("checked"); });
      store.del("s:" + slug); refresh();
    });
  } else {
    const lp = document.querySelector(".lab-progress");
    if (lp) lp.remove();
  }

  /* ---------- nav "done" ticks + home progress */
  document.querySelectorAll("[data-progress-slug]").forEach((el) => {
    const p = store.get("p:" + el.dataset.progressSlug, null);
    if (p && p.total && p.done === p.total) el.classList.add("is-done");
  });
  document.querySelectorAll(".day-card[data-labs]").forEach((card) => {
    const labs = card.dataset.labs.split(",").filter(Boolean);
    let d = 0, t = 0;
    labs.forEach((s) => { const p = store.get("p:" + s, null); if (p) { d += p.done; t += p.total; } });
    const out = card.querySelector(".prog");
    if (out && t) out.textContent = Math.round(100 * d / t) + "% brewed";
  });

  /* ---------- scroll-spy for the right-hand TOC */
  const tocLinks = Array.from(document.querySelectorAll(".toc a"));
  if (tocLinks.length && "IntersectionObserver" in window) {
    const map = new Map(tocLinks.map((a) => [decodeURIComponent(a.hash.slice(1)), a]));
    const heads = Array.from(document.querySelectorAll(".prose h2[id], .prose h3[id]")).filter((h) => map.has(h.id));
    const obs = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (en.isIntersecting) {
          tocLinks.forEach((a) => a.classList.remove("active"));
          const a = map.get(en.target.id); if (a) a.classList.add("active");
        }
      });
    }, { rootMargin: "-80px 0px -70% 0px" });
    heads.forEach((h) => obs.observe(h));
  }

  /* ---------- search */
  const input = document.getElementById("search-input");
  const results = document.getElementById("search-results");
  let index = null, sel = -1;
  async function load() {
    if (index) return index;
    const base = document.body.dataset.base || "";
    const r = await fetch(base + "assets/search.json");
    index = await r.json();
    return index;
  }
  function esc(s) { return s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c])); }
  async function run(q) {
    q = q.trim().toLowerCase();
    if (!q) { results.classList.remove("open"); return; }
    const idx = await load();
    const terms = q.split(/\s+/);
    const scored = [];
    idx.forEach((d) => {
      const hay = (d.t + " " + d.h + " " + d.x).toLowerCase();
      if (!terms.every((t) => hay.includes(t))) return;
      let s = 0;
      terms.forEach((t) => { if (d.t.toLowerCase().includes(t)) s += 10; if (d.h.toLowerCase().includes(t)) s += 4; });
      let snip = "";
      const pos = d.x.toLowerCase().indexOf(terms[0]);
      if (pos >= 0) snip = (pos > 40 ? "…" : "") + d.x.slice(Math.max(0, pos - 40), pos + 90) + "…";
      scored.push({ d, s, snip });
    });
    scored.sort((a, b) => b.s - a.s);
    const base = document.body.dataset.base || "";
    results.innerHTML = scored.length ? scored.slice(0, 9).map((r, i) =>
      `<a href="${base}${r.d.u}" class="${i === 0 ? "sel" : ""}"><span class="sr-t">${esc(r.d.t)}</span> <span class="sr-s">· ${esc(r.d.s)}</span>${r.snip ? `<span class="sr-x">${esc(r.snip)}</span>` : ""}</a>`
    ).join("") : `<div class="empty">No matches for “${esc(q)}”.</div>`;
    sel = scored.length ? 0 : -1;
    results.classList.add("open");
  }
  if (input) {
    input.addEventListener("input", () => run(input.value));
    input.addEventListener("focus", () => { load(); if (input.value) run(input.value); });
    input.addEventListener("keydown", (e) => {
      const items = Array.from(results.querySelectorAll("a"));
      if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        e.preventDefault(); if (!items.length) return;
        sel = (sel + (e.key === "ArrowDown" ? 1 : -1) + items.length) % items.length;
        items.forEach((a, i) => a.classList.toggle("sel", i === sel));
      } else if (e.key === "Enter" && items[sel]) { window.location = items[sel].href; }
      else if (e.key === "Escape") { results.classList.remove("open"); input.blur(); }
    });
    document.addEventListener("click", (e) => { if (!e.target.closest(".search")) results.classList.remove("open"); });
    document.addEventListener("keydown", (e) => {
      if (e.key === "/" && document.activeElement.tagName !== "INPUT" && document.activeElement.tagName !== "TEXTAREA") {
        e.preventDefault(); input.focus();
      }
    });
  }
})();
