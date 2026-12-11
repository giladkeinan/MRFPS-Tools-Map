/* MRFPS tool map — static, no build step. Data: data.js (MRFPS_DATA), index: embeddings.js (MRFPS_INDEX). */
(() => {
  "use strict";
  const D = window.MRFPS_DATA;
  const IDX = window.MRFPS_INDEX || null;
  const TRANSFORMERS_URL = "https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.8.1";

  // ---------- lookups ----------
  const byId = (arr) => Object.fromEntries(arr.map((x) => [x.id, x]));
  const TOOLS = byId(D.tools), COMPS = byId(D.components), ENG = byId(D.engines), LAYERS = byId(D.layers);
  const CATS = byId(D.categories);
  const SRC = byId(D.meta.sources);
  const techLayers = D.layers.filter((l) => l.group === "tech");
  const funcLayers = D.layers.filter((l) => l.group === "func");
  const engines = D.engines.filter((e) => e.kind === "engine");
  const agents = D.engines.filter((e) => e.kind === "agent");
  const coreComps = D.components.filter((c) => c.group === "core");
  const infraComps = D.components.filter((c) => c.group === "infra");
  const toolSort = (a, b) => TOOLS[a].name.localeCompare(TOOLS[b].name, "en");

  // reverse mapping: tool -> everything that uses it
  const REF = {};
  for (const t of D.tools) REF[t.id] = { components: [], engines: [], agents: [], func: new Set() };
  for (const c of D.components) for (const t of c.tools) REF[t].components.push(c.id);
  for (const e of D.engines) for (const t of e.tools) REF[t][e.kind === "agent" ? "agents" : "engines"].push(e.id);
  const compFunc = {}; // component -> functional layers
  for (const l of funcLayers) for (const c of l.components) (compFunc[c] = compFunc[c] || []).push(l.id);
  for (const t of D.tools) {
    const comps = new Set(REF[t.id].components);
    for (const e of [...REF[t.id].engines, ...REF[t.id].agents]) ENG[e].components.forEach((c) => comps.add(c));
    for (const c of comps) (compFunc[c] || []).forEach((l) => REF[t.id].func.add(l));
  }

  function toolsOf(kind, id) {
    if (kind === "component") return COMPS[id].tools;
    if (kind === "engine") return ENG[id].tools;
    const l = LAYERS[id];
    if (l.group === "tech") return D.tools.filter((t) => t.layers.includes(id)).map((t) => t.id);
    const s = new Set();
    for (const c of l.components) {
      COMPS[c].tools.forEach((t) => s.add(t));
      D.engines.filter((e) => e.components.includes(c)).forEach((e) => e.tools.forEach((t) => s.add(t)));
    }
    return [...s];
  }

  // ---------- helpers ----------
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const $main = document.getElementById("main");
  const kindLabel = { tool: "כלי", component: "רכיב", engine: "מנוע", agent: "סוכן AI", layer: "שכבה" };
  const kindOf = (id) => (TOOLS[id] ? "tool" : COMPS[id] ? "component" : ENG[id] ? ENG[id].kind : "layer");
  const hrefOf = (id) => {
    const k = kindOf(id);
    return "#/" + (k === "agent" ? "engine" : k) + "/" + encodeURIComponent(id);
  };
  const titleOf = (id) => {
    const k = kindOf(id);
    if (k === "tool") return TOOLS[id].name;
    if (k === "component") return (COMPS[id].group === "core" ? `רכיב ${COMPS[id].num}: ` : "") + COMPS[id].name;
    if (k === "layer") { const l = LAYERS[id]; return l.group === "func" && l.num <= 9 ? `שכבה ${l.num}: ${l.name}` : l.name; }
    return ENG[id].name;
  };
  const descOf = (id) => {
    const k = kindOf(id);
    const x = TOOLS[id] || COMPS[id] || ENG[id] || LAYERS[id];
    return x.desc || x.q || "";
  };
  const badge = (k) => `<span class="kind k-${k}">${kindLabel[k]}</span>`;
  const link = (id) => `<a href="${hrefOf(id)}">${esc(titleOf(id))}</a>`;
  const chipLink = (id, extra = "") => `<a class="chip" href="${hrefOf(id)}">${esc(titleOf(id))}${extra}</a>`;

  function toolCards(ids, opts = {}) {
    const groups = {};
    for (const id of ids) (groups[TOOLS[id].cat] = groups[TOOLS[id].cat] || []).push(id);
    return D.categories.filter((c) => groups[c.id]).map((c) => `
      ${opts.flat ? "" : `<h3>${esc(c.name)} <span class="muted">(${groups[c.id].length})</span></h3>`}
      <div class="cards">${groups[c.id].sort(toolSort).map((id) => toolCard(id)).join("")}</div>`).join("");
  }
  function toolCard(id) {
    const t = TOOLS[id], r = REF[id];
    const n = r.components.length + r.engines.length + r.agents.length;
    return `<div class="card link" data-href="${hrefOf(id)}">
      <h4><a href="${hrefOf(id)}">${esc(t.name)}</a></h4>
      <p>${esc(t.desc)}</p>
      <div class="meta">${esc(CATS[t.cat].name)} · משמש ב-${n} רכיבים, מנועים וסוכנים</div></div>`;
  }
  function itemCard(id) {
    return `<div class="card link" data-href="${hrefOf(id)}"><h4>${badge(kindOf(id))}<a href="${hrefOf(id)}">${esc(titleOf(id))}</a></h4>
      <p>${esc(descOf(id))}</p><div class="meta">${toolsOf(kindOf(id) === "agent" ? "engine" : kindOf(id), id).length} כלים</div></div>`;
  }
  const srcLinks = (ids) => (ids || []).map((s) => `<a class="chip" href="${esc(SRC[s].url)}" target="_blank" rel="noopener" title="${esc(SRC[s].title)}">${s}: ${esc(SRC[s].title)}</a>`).join("");

  // ---------- sidebar ----------
  function buildSidebar() {
    const li = (id, label, num, count) => `<li><a href="${hrefOf(id)}" data-id="${esc(id)}">${num != null ? `<span class="num">${esc(num)}</span>` : ""}${esc(label)}${count != null ? `<span class="count">(${count})</span>` : ""}</a></li>`;
    const sec = (title, items, open) => `<details${open ? " open" : ""}><summary>${esc(title)}</summary><ul>${items.join("")}</ul></details>`;
    const catCount = (c) => D.tools.filter((t) => t.cat === c).length;
    document.getElementById("sidebar").innerHTML = `
      <div class="top-links"><a href="#/">דף הבית</a><a href="#/tools">כל הכלים (${D.tools.length})</a><a href="#/matrix">מטריצת רכיבים × כלים</a><a href="#/about">אודות, מקורות ושיטה</a></div>
      ${sec("רכיבים", coreComps.map((c) => li(c.id, c.name, c.num, c.tools.length)), true)}
      ${sec("תשתית והיבטי רוחב", infraComps.map((c) => li(c.id, c.name, null, c.tools.length)), false)}
      ${sec("שכבות טכנולוגיות", techLayers.map((l) => li(l.id, l.name, l.num, toolsOf("layer", l.id).length)), false)}
      ${sec("שכבות תפקודיות", funcLayers.map((l) => li(l.id, l.name, l.num <= 9 ? l.num : "◦", null)), false)}
      ${sec(`מנועים ומנגנונים (${engines.length})`, engines.map((e) => li(e.id, e.he, null, null)), false)}
      ${sec(`סוכני AI (${agents.length})`, agents.map((e) => li(e.id, e.name, null, null)), false)}
      <details open><summary>כלים לפי קטגוריה</summary><ul>
        ${D.categories.map((c) => `<li><a href="#/tools/${c.id}" data-id="cat-${c.id}">${esc(c.name)}<span class="count">(${catCount(c.id)})</span></a></li>`).join("")}
      </ul></details>`;
  }
  function markActive(key) {
    document.querySelectorAll(".sidebar a[data-id]").forEach((a) => a.classList.toggle("active", a.dataset.id === key));
  }

  // ---------- views ----------
  function viewHome() {
    const n = (x) => `<b>${x}</b>`;
    $main.innerHTML = `
      <h1>מפת כלי המדף וכלי צד שלישי של MRFPS</h1>
      <p class="lead">האתר ממפה בשני הכיוונים: מכל שכבה, רכיב, מנוע או סוכן אל הכלים שמממשים אותו, ומכל כלי אל המקומות שבהם הוא משמש.
      הלוגיקה הייחודית של MRFPS מפותחת במיוחד, והכלים כאן הם אבני הבניין שהיא רצה עליהן.</p>
      <div class="cards">
        <div class="card"><h4>${n(D.tools.length)} כלים</h4><p>ב-${D.categories.length} קטגוריות, ולכל אחד תיאור וקישור לאתר הרשמי.</p></div>
        <div class="card"><h4>${n(coreComps.length)} רכיבים</h4><p>עשרת הרכיבים, ורכיב 11 (השאלות שלא נשאלות), ועוד ${infraComps.length} תחומי תשתית ורוחב.</p></div>
        <div class="card"><h4>${n(engines.length)} מנועים · ${n(agents.length)} סוכנים</h4><p>המנגנונים שבתוך הרכיבים, וסוכני ה-AI לפי מפת הסוכנים.</p></div>
        <div class="card"><h4>${n(techLayers.length)} + ${n(funcLayers.length)} שכבות</h4><p>שכבות טכנולוגיות (ארכיטקטורת המימוש) ושכבות תפקודיות (תשע השכבות ושכבת הרוחב).</p></div>
      </div>
      <h2>חיפוש לדוגמה</h2>
      <p class="examples">${["נקודת כשל יחידה", "התממת מידע אישי", "מניעת כפילויות באירועים", "מי מוודא שהתיקון עבד", "גרף ידע", "Kafka"].map((q) =>
        `<a class="chip" href="#/search/${/^[\x00-\x7F]+$/.test(q) ? "text" : "sem"}/${encodeURIComponent(q)}">${esc(q)}</a>`).join("")}</p>
      <h2>הרכיבים</h2>
      <div class="cards">${coreComps.map((c) => itemCard(c.id)).join("")}</div>
      <h2>כלים לפי קטגוריה</h2>
      <div class="chips">${D.categories.map((c) => `<a class="chip" href="#/tools/${c.id}">${esc(c.name)} <small>(${D.tools.filter((t) => t.cat === c.id).length})</small></a>`).join("")}</div>
      ${footer()}`;
  }

  function viewTools(cat) {
    const list = D.tools.filter((t) => !cat || t.cat === cat).map((t) => t.id);
    $main.innerHTML = `
      <h1>${cat ? esc(CATS[cat].name) : "כל הכלים"}</h1>
      <p class="lead">${list.length} כלים. לחיצה על כלי מציגה את השכבות, הרכיבים, המנועים והסוכנים שבהם הוא משמש.</p>
      <div class="chips"><a class="chip${cat ? "" : " on"}" href="#/tools">הכול</a>${D.categories.map((c) =>
        `<a class="chip${c.id === cat ? " on" : ""}" href="#/tools/${c.id}">${esc(c.name)}</a>`).join("")}</div>
      ${toolCards(list, { flat: !!cat })}${footer()}`;
    markActive(cat ? "cat-" + cat : null);
  }

  function viewTool(id) {
    const t = TOOLS[id], r = REF[id];
    const sec = (title, ids) => ids.length ? `<h3>${title} (${ids.length})</h3><div class="chips">${ids.map((x) => chipLink(x)).join("")}</div>` : "";
    $main.innerHTML = `
      <p>${badge("tool")}<a class="chip" href="#/tools/${t.cat}">${esc(CATS[t.cat].name)}</a></p>
      <h1>${esc(t.name)}</h1>
      <p class="lead">${esc(t.desc)}</p>
      <div class="panel"><dl class="facts">
        <dt>אתר רשמי</dt><dd>${t.url ? `<a class="ltr" href="${esc(t.url)}" target="_blank" rel="noopener">${esc(t.url)}</a>` : `<span class="muted">לא נוסף: לא נמצאה כתובת מאומתת</span>`}</dd>
        <dt>מקורות</dt><dd><div class="chips">${srcLinks(t.src)}</div></dd>
      </dl></div>
      <h2>איפה הכלי משמש</h2>
      ${sec("שכבות טכנולוגיות", t.layers)}
      ${sec("שכבות תפקודיות", [...r.func].sort((a, b) => LAYERS[a].num - LAYERS[b].num))}
      ${sec("רכיבים", r.components)}
      ${sec("מנועים ומנגנונים", r.engines)}
      ${sec("סוכני AI", r.agents)}
      ${footer()}`;
  }

  function viewComponent(id) {
    const c = COMPS[id];
    const inside = D.engines.filter((e) => e.components.includes(id));
    $main.innerHTML = `
      <p>${badge("component")}${(compFunc[id] || []).map((l) => chipLink(l)).join(" ")}</p>
      <h1>${esc(titleOf(id))} <span class="en">${esc(c.en)}</span></h1>
      <p class="lead">${esc(c.desc)}</p>
      <h2>כלים שמממשים את הרכיב (${c.tools.length})</h2>
      ${toolCards(c.tools)}
      ${inside.length ? `<h2>מנועים וסוכנים ברכיב (${inside.length})</h2>
        <div class="cards">${inside.map((e) => itemCard(e.id)).join("")}</div>` : ""}
      ${footer()}`;
    markActive(id);
  }

  function viewEngine(id) {
    const e = ENG[id];
    $main.innerHTML = `
      <p>${badge(e.kind)}${e.components.map((c) => chipLink(c)).join(" ")}</p>
      <h1>${esc(e.name)}</h1>
      <p class="lead"><b>${esc(e.he)}.</b> ${esc(e.desc)}</p>
      <div class="panel"><dl class="facts"><dt>מקורות</dt><dd><div class="chips">${srcLinks(e.src)}</div></dd></dl></div>
      <h2>כלים (${e.tools.length})</h2>
      ${toolCards(e.tools)}${footer()}`;
    markActive(id);
  }

  function viewLayer(id) {
    const l = LAYERS[id];
    const tools = toolsOf("layer", id);
    const comps = l.group === "func" ? l.components : id === "tl-intel" ? coreComps.map((c) => c.id) : [];
    $main.innerHTML = `
      <p>${badge("layer")}<span class="chip">${l.group === "tech" ? "שכבה טכנולוגית" : "שכבה תפקודית"}</span></p>
      <h1>${esc(titleOf(id))}</h1>
      <p class="lead">${esc(l.desc || l.q)}</p>
      ${l.group === "func" ? `<p class="muted">הכלים של שכבה תפקודית נגזרים מהרכיבים שמממשים אותה, ומהמנועים והסוכנים שבתוכם.</p>` : ""}
      ${comps.length ? `<h2>רכיבים</h2><div class="cards">${comps.map((c) => itemCard(c)).join("")}</div>` : ""}
      <h2>כלים (${tools.length})</h2>
      ${toolCards(tools)}${footer()}`;
    markActive(id);
  }

  function viewMatrix() {
    const cols = D.components;
    const rows = D.tools.map((t) => t.id).sort(toolSort);
    $main.innerHTML = `
      <h1>מטריצת רכיבים × כלים</h1>
      <p class="lead">● הכלי מופיע ברשימת הכלים של הרכיב. ○ הכלי משמש רק במנוע או בסוכן שבתוך הרכיב.</p>
      <div class="scroll-x"><table class="matrix"><thead><tr><th>כלי</th>${cols.map((c) => `<th title="${esc(c.name)}"><a href="${hrefOf(c.id)}">${esc(c.num)}</a></th>`).join("")}</tr></thead>
      <tbody>${rows.map((t) => `<tr><td class="name"><a href="${hrefOf(t)}">${esc(TOOLS[t].name)}</a></td>${cols.map((c) => {
        const direct = c.tools.includes(t);
        const via = !direct && [...REF[t].engines, ...REF[t].agents].some((e) => ENG[e].components.includes(c.id));
        return `<td class="${direct ? "on" : ""}">${direct ? "●" : via ? "○" : ""}</td>`;
      }).join("")}</tr>`).join("")}</tbody></table></div>
      <p class="muted">מקרא העמודות: ${cols.map((c) => `${esc(c.num)} = ${esc(c.name)}`).join(" · ")}</p>${footer()}`;
  }

  function viewAbout() {
    const withUrl = D.tools.filter((t) => t.url).length;
    $main.innerHTML = `
      <h1>אודות, מקורות ושיטה</h1>
      <h2>מקורות</h2>
      <ul>${D.meta.sources.map((s) => `<li><b>${s.id}</b>: <a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.title)}</a></li>`).join("")}</ul>
      <p>כל כלי וכל מנוע מציין מאילו מקורות הוא לקוח. כלים שמקור D4 מסמן "לבדיקה" מסומנים כך גם כאן. Azure AI Anomaly Detector לא נכלל, כי Microsoft הודיעה על הפסקת השירות (D1).</p>
      <h2>קישורים לאתרים רשמיים</h2>
      <p>${withUrl} מתוך ${D.tools.length} הכלים כוללים קישור. כל קישור נבדק בסקריפט (scripts/verify_urls.py): הדף נטען, ושם הכלי מופיע בו. כתובת שלא אומתה לא נוספה.</p>
      <h2>שני סוגי שכבות</h2>
      <p>ב-D1 וב-D5 יש ארכיטקטורה טכנולוגית של שש שכבות, וב-D2 יש תשע שכבות תפקודיות ושכבת רוחב. אלה שני מבטים שונים ולא סתירה, ולכן האתר מציג את שניהם.
      כלי משויך לשכבה טכנולוגית ישירות. לשכבה תפקודית הוא משויך דרך הרכיבים שמממשים אותה.</p>
      <h2>חיפוש</h2>
      <p><b>טקסט:</b> התאמת מילים בשם, בתיאור ובשמות הקשורים, עם נרמול עברית: אותיות סופיות, ניקוד ותחיליות כמו ה-, ו-, ב-, ל-.</p>
      <p><b>סמנטי:</b> אינדקס embeddings מחושב מראש (embeddings.js) עם המודל multilingual-e5-small. בחיפוש הראשון הדפדפן מוריד גרסה מכווצת של אותו מודל (כ-118MB, נשמרת במטמון הדפדפן) דרך transformers.js, ומקודד את השאילתה. אין שרת ואין מפתח API.
      אם המודל לא נטען, למשל בלי חיבור לאינטרנט, החיפוש עובר לחלופה: הוא מוצא התאמות טקסט ומדרג את שאר הפריטים לפי דמיון וקטורי אליהן.</p>
      ${footer()}`;
  }

  const footer = () => `<footer class="page">מבוסס על ${D.meta.sources.length} מסמכי MRFPS · עודכן ${esc(D.meta.updated)} · <a href="#/about">מקורות ושיטה</a></footer>`;

  // ---------- text search ----------
  const FINAL = { "ך": "כ", "ם": "מ", "ן": "נ", "ף": "פ", "ץ": "צ" };
  const norm = (s) => String(s).toLowerCase().replace(/[֑-ׇ]/g, "").replace(/[ךםןףץ]/g, (c) => FINAL[c])
    .replace(/[״׳"'`]/g, "").replace(/[^\p{L}\p{N}.+#-]+/gu, " ").trim();
  const PREFIX = /^[והבכלמש]/;
  function variants(tok) {
    const v = [tok];
    if (!/^[א-ת]/.test(tok)) return v;
    if (tok.length >= 4 && PREFIX.test(tok)) {          // ה-, ו-, ב-, ל-, מ-, ש-, כ-
      v.push(tok.slice(1));
      if (tok.length >= 5 && PREFIX.test(tok.slice(1))) v.push(tok.slice(2));
    }
    for (const base of [...v]) {                          // light suffix stemming
      if (base.length >= 5 && /(ים|ות)$/.test(base)) v.push(base.slice(0, -2));
      if (base.length >= 4 && /ת$/.test(base)) v.push(base.slice(0, -1) + "ה"); // construct state: התממת → התממה
    }
    return [...new Set(v)];
  }
  const ALL_IDS = [...D.tools, ...D.components, ...D.engines, ...D.layers].map((x) => x.id);
  const FIELDS = {};
  for (const id of ALL_IDS) {
    const x = TOOLS[id] || COMPS[id] || ENG[id] || LAYERS[id];
    const k = kindOf(id);
    const rel = k === "tool" ? [...REF[id].components, ...REF[id].engines, ...REF[id].agents].map(titleOf).join(" ")
      : toolsOf(k === "agent" ? "engine" : k, id).map((t) => TOOLS[t].name).join(" ");
    FIELDS[id] = [[norm(titleOf(id) + " " + (x.he || "") + " " + (x.en || "")), 5], [norm(x.desc || x.q || ""), 2],
      [norm((x.cat ? CATS[x.cat].name : "") + " " + rel), 1]];
  }
  function textSearch(q) {
    const toks = norm(q).split(" ").filter((t) => t.length > 1);
    if (!toks.length) return { hits: [], all: true };
    const run = (needAll) => {
      const out = [];
      for (const id of ALL_IDS) {
        let score = 0, matched = 0;
        for (const tok of toks) {
          let best = 0;
          for (const [text, w] of FIELDS[id]) for (const v of variants(tok)) if (text.includes(v)) best = Math.max(best, w * (v === tok ? 1 : 0.8));
          if (best) { matched++; score += best; }
        }
        if (needAll ? matched === toks.length : matched > 0) out.push({ id, score: score + matched });
      }
      return out.sort((a, b) => b.score - a.score);
    };
    const all = run(true);
    return all.length ? { hits: all, all: true } : { hits: run(false), all: false };
  }
  function highlight(text, q) {
    let html = esc(text);
    const toks = q.split(/\s+/).filter((t) => t.length > 1).flatMap(variants).sort((a, b) => b.length - a.length);
    for (const t of toks) {
      const re = new RegExp("(" + t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + ")", "gi");
      html = html.replace(re, "<mark>$1</mark>");
    }
    return html.replace(/<mark>([^<]*)<mark>/g, "<mark>$1").replace(/<\/mark>([^<]*)<\/mark>/g, "$1</mark>");
  }

  // ---------- semantic search ----------
  let VEC = null, FIRST = null; // Int8Array of all vectors; first vector index per item
  function decodeIndex() {
    if (VEC || !IDX) return;
    const bin = atob(IDX.vectors);
    VEC = new Int8Array(bin.length);
    for (let i = 0; i < bin.length; i++) VEC[i] = (bin.charCodeAt(i) << 24) >> 24;
    FIRST = [];
    IDX.owner.forEach((o, i) => { if (FIRST[o] === undefined) FIRST[o] = i; });
  }
  function rankByVector(q) { // q: Float32Array, normalized
    const dims = IDX.dims, best = new Float32Array(IDX.items.length).fill(-1);
    for (let i = 0; i < IDX.owner.length; i++) {
      let s = 0;
      const off = i * dims;
      for (let j = 0; j < dims; j++) s += VEC[off + j] * q[j];
      s /= 127;
      const o = IDX.owner[i];
      if (s > best[o]) best[o] = s;
    }
    return IDX.items.map((it, i) => ({ id: it[1], score: best[i] })).filter((r) => r.id in FIELDS).sort((a, b) => b.score - a.score);
  }
  let extractorPromise = null;
  function loadModel(onProgress) {
    if (!extractorPromise) {
      extractorPromise = import(TRANSFORMERS_URL).then(async (tf) => {
        tf.env.allowLocalModels = false;
        const files = {};
        return tf.pipeline("feature-extraction", IDX.model, {
          dtype: "q8",
          progress_callback: (p) => {
            if (p.status === "progress" && p.total) {
              files[p.file] = [p.loaded, p.total];
              const [l, t] = Object.values(files).reduce((a, [x, y]) => [a[0] + x, a[1] + y], [0, 0]);
              onProgress(l / t);
            }
          },
        });
      });
      extractorPromise.catch(() => { extractorPromise = null; });
    }
    return extractorPromise;
  }
  async function embedQuery(q, onProgress) {
    const ex = await loadModel(onProgress);
    const out = await ex(IDX.prefix + q, { pooling: "mean", normalize: true });
    return out.data;
  }
  function fallbackSemantic(q) { // lexical seeds -> centroid of their vectors -> rank everything
    const seeds = textSearch(q).hits.slice(0, 3).map((h) => IDX.items.findIndex((it) => it[1] === h.id)).filter((i) => i >= 0);
    if (!seeds.length) return [];
    const c = new Float32Array(IDX.dims);
    for (const s of seeds) for (let j = 0; j < IDX.dims; j++) c[j] += VEC[FIRST[s] * IDX.dims + j] / 127;
    const n = Math.hypot(...c);
    for (let j = 0; j < IDX.dims; j++) c[j] /= n;
    return rankByVector(c);
  }

  // ---------- search view ----------
  let searchSeq = 0;
  function resultRow(r, q, showScore) {
    const k = kindOf(r.id);
    return `<a class="result" href="${hrefOf(r.id)}">${showScore ? `<span class="score" title="דמיון קוסינוס">${r.score.toFixed(3)}</span>` : ""}
      <span class="t">${badge(k)}${highlight(titleOf(r.id), q)}</span><div class="d">${highlight(descOf(r.id), q)}</div></a>`;
  }
  function kindFilter(results) {
    const counts = {};
    results.forEach((r) => { const k = kindOf(r.id); counts[k] = (counts[k] || 0) + 1; });
    return `<div class="chips">${Object.entries(counts).map(([k, n]) => `<span class="chip">${kindLabel[k]}: ${n}</span>`).join("")}</div>`;
  }
  async function viewSearch(mode, q) {
    document.getElementById("q").value = q;
    document.querySelector(`input[name=mode][value=${mode}]`).checked = true;
    const seq = ++searchSeq;
    const head = `<h1>תוצאות עבור "${esc(q)}"</h1>`;
    if (mode === "text" || !IDX) {
      const { hits, all } = textSearch(q);
      $main.innerHTML = `${head}<p class="lead">חיפוש טקסט · ${hits.length} תוצאות.
        <a href="#/search/sem/${encodeURIComponent(q)}">לנסות חיפוש סמנטי</a></p>
        ${!IDX && mode === "sem" ? `<div class="notice warn">קובץ האינדקס הסמנטי לא נטען, ולכן מוצג חיפוש טקסט.</div>` : ""}
        ${!all && hits.length ? `<div class="notice">אין פריט שמכיל את כל המילים. מוצגים פריטים שמכילים חלק מהן.</div>` : ""}
        ${hits.length ? kindFilter(hits) + hits.slice(0, 60).map((r) => resultRow(r, q, false)).join("") : `<p>לא נמצאו תוצאות. כדאי לנסות חיפוש סמנטי.</p>`}${footer()}`;
      return;
    }
    decodeIndex();
    $main.innerHTML = `${head}<div class="notice" id="semStatus">טוען את מודל החיפוש הסמנטי (בפעם הראשונה בלבד, כ-118MB)…
      <div class="progress"><div id="semBar"></div></div></div><div id="semResults"></div>`;
    const bar = () => document.getElementById("semBar");
    let results, note;
    try {
      const qv = await embedQuery(q, (f) => { if (bar()) bar().style.width = Math.round(f * 100) + "%"; });
      results = rankByVector(qv);
      const lexical = new Set(textSearch(q).hits.slice(0, 20).map((h) => h.id));
      results.forEach((r) => { if (lexical.has(r.id)) r.score += 0.01; }); // small tie-breaker toward exact words
      results.sort((a, b) => b.score - a.score);
      note = `חיפוש סמנטי · מודל ${esc(IDX.model)} רץ בדפדפן. התוצאות מדורגות לפי דמיון משמעות, גם בלי מילים משותפות. <a href="#/search/text/${encodeURIComponent(q)}">חיפוש טקסט</a>`;
    } catch (err) {
      console.warn("semantic model unavailable, using fallback:", err);
      results = fallbackSemantic(q);
      note = `המודל לא נטען (${esc(err && err.message ? err.message.slice(0, 120) : "שגיאה")}). מוצג חיפוש סמנטי מקורב: התאמות הטקסט הטובות ביותר, ופריטים שדומים להן במשמעות לפי האינדקס.`;
    }
    if (seq !== searchSeq) return;
    const status = document.getElementById("semStatus");
    status.innerHTML = note;
    status.className = note.startsWith("המודל") ? "notice warn" : "notice";
    const top = results.slice(0, 20);
    document.getElementById("semResults").innerHTML = top.length
      ? kindFilter(top) + top.map((r) => resultRow(r, q, true)).join("") + footer()
      : `<p>לא נמצאו תוצאות.</p>${footer()}`;
  }

  // ---------- router ----------
  function route() {
    const parts = location.hash.replace(/^#\/?/, "").split("/").map(decodeURIComponent);
    const [view, a, ...rest] = parts;
    markActive(null);
    document.getElementById("sidebar").classList.remove("open");
    document.getElementById("menuBtn").setAttribute("aria-expanded", "false");
    try {
      if (!view) viewHome();
      else if (view === "tools") viewTools(CATS[a] ? a : null);
      else if (view === "tool" && TOOLS[a]) viewTool(a);
      else if (view === "component" && COMPS[a]) viewComponent(a);
      else if (view === "engine" && ENG[a]) viewEngine(a);
      else if (view === "layer" && LAYERS[a]) viewLayer(a);
      else if (view === "matrix") viewMatrix();
      else if (view === "about") viewAbout();
      else if (view === "search" && rest.length) viewSearch(a === "sem" ? "sem" : "text", rest.join("/"));
      else $main.innerHTML = `<h1>הדף לא נמצא</h1><p><a href="#/">חזרה לדף הבית</a></p>`;
    } catch (e) {
      console.error(e);
      $main.innerHTML = `<h1>שגיאה בהצגת הדף</h1><p>${esc(e.message)}</p>`;
    }
    if (view !== "search") window.scrollTo(0, 0);
    document.title = (view ? (document.querySelector("main h1")?.textContent || "") + " · " : "") + D.meta.title;
  }

  // ---------- events ----------
  document.getElementById("searchForm").addEventListener("submit", (ev) => {
    ev.preventDefault();
    const q = document.getElementById("q").value.trim();
    if (!q) return;
    const mode = document.querySelector("input[name=mode]:checked").value;
    location.hash = `#/search/${mode}/${encodeURIComponent(q)}`;
  });
  document.querySelectorAll("input[name=mode]").forEach((r) => r.addEventListener("change", () => {
    const q = document.getElementById("q").value.trim();
    if (q && location.hash.startsWith("#/search/")) location.hash = `#/search/${r.value}/${encodeURIComponent(q)}`;
  }));
  const closeMenu = () => {
    document.getElementById("sidebar").classList.remove("open");
    document.getElementById("menuBtn").setAttribute("aria-expanded", "false");
  };
  document.addEventListener("keydown", (ev) => { if (ev.key === "Escape") closeMenu(); });
  document.querySelector(".topbar").addEventListener("click", (ev) => { if (!ev.target.closest("#menuBtn")) closeMenu(); });
  $main.addEventListener("click", (ev) => {
    if (document.getElementById("sidebar").classList.contains("open")) { closeMenu(); ev.preventDefault(); return; }
    const card = ev.target.closest(".card.link");
    if (card && !ev.target.closest("a")) location.hash = card.dataset.href;
  });
  document.getElementById("menuBtn").addEventListener("click", () => {
    const sb = document.getElementById("sidebar");
    const open = sb.classList.toggle("open");
    document.getElementById("menuBtn").setAttribute("aria-expanded", String(open));
  });
  window.addEventListener("hashchange", route);

  // expose for debugging / tests
  window.MRFPS_APP = { textSearch, rankByVector, REF, toolsOf,
    embedQuery: (q) => { decodeIndex(); return embedQuery(q, () => {}); },
    fallbackSemantic: (q) => { decodeIndex(); return fallbackSemantic(q); } };

  buildSidebar();
  route();
})();
