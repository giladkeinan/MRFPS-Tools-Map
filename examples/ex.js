/* MRFPS fictional worked examples. Data: ../data.js (MRFPS_DATA), ../entities.js, ../logic.js, examples.js (MRFPS_EXAMPLES). */
(function () {
  "use strict";
  const D = window.MRFPS_DATA, ENT = window.MRFPS_ENTITIES, LOGIC = window.MRFPS_LOGIC || {}, X = window.MRFPS_EXAMPLES;
  const ONTO = ENT.appUrl || "https://giladkeinan.github.io/MRFPS-Ontology-App/";
  const MAP = "../";
  const $main = document.getElementById("main");
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  // ---------- items ----------
  const TOOLS = Object.fromEntries(D.tools.map((t) => [t.id, t]));
  const COMPS = Object.fromEntries(D.components.map((c) => [c.id, c]));
  const ENG = Object.fromEntries(D.engines.map((e) => [e.id, e]));
  const CATS = Object.fromEntries(D.categories.map((c) => [c.id, c]));
  const kindOf = (id) => (TOOLS[id] ? "tool" : COMPS[id] ? "component" : ENG[id] ? ENG[id].kind : null);
  const kindLabel = { tool: "כלי", component: "רכיב", engine: "מנוע", agent: "סוכן AI" };
  const titleOf = (id) => {
    const k = kindOf(id);
    if (k === "tool") return TOOLS[id].name;
    if (k === "component") return (COMPS[id].group === "core" ? `רכיב ${COMPS[id].num}: ` : "") + COMPS[id].name;
    return ENG[id] ? ENG[id].he || ENG[id].name : id;
  };
  const mapHref = (id) => MAP + "#/" + (kindOf(id) === "agent" ? "engine" : kindOf(id)) + "/" + encodeURIComponent(id) + "/logic";
  const itemHref = (id) => "#/item/" + encodeURIComponent(id);
  const badge = (k) => `<span class="kind k-${k}">${kindLabel[k]}</span>`;

  // ---------- nodes ----------
  const WORLD = Object.fromEntries(X.world.nodes.map((n) => [n.id, n]));
  const USES = {}; // node id -> [{item, side, op}]
  const FIRST = {}; // node id -> first node object seen in examples (for nodes not in the world)
  for (const [iid, ex] of Object.entries(X.examples)) {
    for (const side of ["inputs", "outputs"]) for (const e of ex[side] || []) for (const nd of e.nodes || []) {
      (USES[nd.id] = USES[nd.id] || []).push({ item: iid, side, op: e.op });
      if (!WORLD[nd.id] && !FIRST[nd.id]) FIRST[nd.id] = { node: nd, item: iid };
      for (const r of nd.rels || []) if (r.to && !WORLD[r.to] && !FIRST[r.to]) FIRST[r.to] = null;
    }
  }
  const knownNode = (id) => WORLD[id] || (FIRST[id] && FIRST[id].node);
  const nodeHref = (id) => "#/node/" + encodeURIComponent(id);
  const nodeLink = (id) => knownNode(id) ? `<a class="ltr nid" href="${nodeHref(id)}">${esc(id)}</a>` : `<span class="ltr nid">${esc(id)}</span>`;
  const entName = (label) => (ENT.types[label] ? ENT.types[label].he : label);
  const fieldLabel = (label, f) => (ENT.types[label] && ENT.types[label].fields[f]) || "";
  const ontoHref = (label) => ONTO + "#/type/" + encodeURIComponent(label);
  const entTag = (label) => `<a href="${ontoHref(label)}" target="_blank" rel="noopener" title="ההגדרה באפליקציית האונטולוגיה">${esc(entName(label))} <span class="ltr code">${esc(label)}</span> ↗</a>`;

  const fmt = (v) => {
    if (v === true) return "כן";
    if (v === false) return "לא";
    if (v === null || v === undefined || v === "") return `<span class="muted">—</span>`;
    if (Array.isArray(v)) return v.map((x) => `<span class="val">${esc(x)}</span>`).join(" ");
    if (typeof v === "number") return `<bdi>${v.toLocaleString("he-IL")}</bdi>`;
    const s = String(v);
    const m = s.match(/^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})/);
    if (m) return `<bdi>${m[3]}.${m[2]}.${m[1]}${m[4] !== "00" || m[5] !== "00" ? ` ${m[4]}:${m[5]}` : ""}</bdi>`;
    if (/^[A-Z][A-Z0-9_]+$/.test(s)) return `<span class="val ltr">${esc(s)}</span>`;
    if (/^[A-Z]{2,4}-[A-Za-z0-9-]+$/.test(s) && knownNode(s)) return nodeLink(s);
    return esc(s);
  };
  const relChips = (rels) => (rels || []).map((r) => {
    const props = r.props ? Object.entries(r.props).map(([k, v]) => `${k}: ${v}`).join(", ") : "";
    return `<span class="relx"><span class="rel ltr">${esc(r.type)}</span> → ${nodeLink(r.to)}${props ? ` <span class="muted small">(${esc(props)})</span>` : ""}</span>`;
  }).join("");
  function nodeCard(nd, opts = {}) {
    const changed = new Set(nd.changed || []);
    const f = nd.fields || {};
    const rows = Object.entries(f).map(([k, v]) => `<tr class="${changed.has(k) ? "chg" : ""}"><th>${esc(fieldLabel(nd.label, k) || k)}<div class="ltr code">${esc(k)}</div></th><td>${fmt(v)}${changed.has(k) ? ' <span class="tag-chg">עודכן</span>' : ""}</td></tr>`).join("");
    const name = f.name_he || f.title || f.statement || f.question || "";
    return `<div class="node">
      <div class="node-h">${nodeLink(nd.id)} <span class="muted">·</span> ${entTag(nd.label)}${name && !opts.noName ? `<div class="node-name">${esc(String(name).slice(0, 140))}</div>` : ""}</div>
      ${rows ? `<table class="kv">${rows}</table>` : ""}
      ${(nd.rels || []).length ? `<div class="rels">${relChips(nd.rels)}</div>` : ""}
    </div>`;
  }
  const OP = { CREATE: ["נוצר", "op-create"], UPDATE: ["עודכן", "op-update"], RELATE: ["קשרים", "op-relate"], EMIT: ["נשלח / מוצג", "op-emit"], NONE: ["", ""] };
  function ioBlock(e, side, L) {
    const io = ((side === "inputs" ? L.inputs : L.outputs) || [])[e.io] || {};
    const head = io.entity ? entTag(io.entity) : `<span class="muted">${esc(io.sourceNote || io.targetNote || "לא ישות בגרף")}</span>`;
    const op = side === "outputs" && e.op && OP[e.op] ? `<span class="op ${OP[e.op][1]}">${OP[e.op][0]}</span>` : "";
    return `<div class="io-block">
      <div class="io-h"><span class="io-n">${side === "inputs" ? "קלט" : "פלט"} ${e.io + 1}</span> ${head} ${op}</div>
      <p class="where"><b>${side === "inputs" ? "מקור:" : "יעד:"}</b> ${esc(side === "inputs" ? e.source : e.target)}</p>
      ${io.note ? `<p class="muted small">${esc(io.note)}</p>` : ""}
      ${e.raw ? `<pre class="raw">${esc(e.raw)}</pre>` : ""}
      ${(e.nodes || []).map((nd) => nodeCard(nd)).join("")}
    </div>`;
  }

  // ---------- sidebar ----------
  const coreComps = D.components.filter((c) => c.group === "core");
  const infraComps = D.components.filter((c) => c.group !== "core");
  const engines = D.engines.filter((e) => e.kind === "engine");
  const agents = D.engines.filter((e) => e.kind === "agent");
  function buildSidebar() {
    const li = (id, label) => `<li><a href="${itemHref(id)}" data-id="${esc(id)}">${esc(label)}${X.examples[id] ? "" : ' <span class="muted">(חסר)</span>'}</a></li>`;
    const sec = (title, items, open) => `<details${open ? " open" : ""}><summary>${esc(title)}</summary><ul>${items.join("")}</ul></details>`;
    document.getElementById("sidebar").innerHTML = `
      <div class="top-links"><a href="#/">דף הבית</a><a href="#/world">העולם הבדוי: כל הצמתים</a><a href="${MAP}">מפת הכלים ↗</a></div>
      ${sec(`רכיבים (${coreComps.length})`, coreComps.map((c) => li(c.id, `${c.num}. ${c.name}`)), true)}
      ${sec(`תשתית והיבטי רוחב (${infraComps.length})`, infraComps.map((c) => li(c.id, c.name)), false)}
      ${sec(`מנועים (${engines.length})`, engines.map((e) => li(e.id, e.he || e.name)), false)}
      ${sec(`סוכני AI (${agents.length})`, agents.map((e) => li(e.id, e.name)), false)}
      ${D.categories.map((c) => sec(`${c.name} (${D.tools.filter((t) => t.cat === c.id).length})`, D.tools.filter((t) => t.cat === c.id).map((t) => li(t.id, t.name)), false)).join("")}`;
  }
  function markActive(id) {
    document.querySelectorAll("#sidebar a[data-id]").forEach((a) => {
      const on = a.dataset.id === id;
      a.classList.toggle("active", on);
      if (on) { a.closest("details").open = true; a.scrollIntoView({ block: "nearest" }); }
    });
  }

  // ---------- views ----------
  const footer = () => `<footer class="page">כל הדוגמאות באתר <b>בדויות</b>: היישובים, הגופים, התוכניות, המסמכים והמספרים הומצאו לצורך המחשה, על בסיס האונטולוגיה האידיאלית ומסמכי הפיילוט. הם לא מתארים מקום, גוף או אירוע אמיתי.</footer>`;
  function listCards(ids) {
    return `<div class="cards">${ids.filter((id) => X.examples[id]).map((id) => `<div class="card link" data-href="${itemHref(id)}"><h4>${badge(kindOf(id))}<a href="${itemHref(id)}">${esc(titleOf(id))}</a></h4><p>${esc(X.examples[id].title)}</p></div>`).join("")}</div>`;
  }
  function viewHome() {
    const n = Object.keys(X.examples).length;
    const w = X.world.nodes;
    const com = w.filter((x) => x.label === "Community");
    const mis = w.filter((x) => x.label === "Mission");
    $main.innerHTML = `<h1>דוגמאות פיקטיביות: כך פועל כל פריט במודל MRFPS</h1>
      <p class="lead">לכל רכיב, מנוע, סוכן AI וכלי במפת הכלים יש כאן הרצה אחת לדוגמה: הצמתים בגרף הידע שהוא קורא עם ערכי השדות שלהם, מקור כל קלט, שלבי העיבוד עם המספרים, והצמתים שהוא כותב, עם היעד של כל פלט. הדוגמאות בנויות לפי לוגיקת הפעולה שבמפת הכלים ולפי השדות שבאונטולוגיה האידיאלית.</p>
      <div class="notice warn"><b>הכול בדוי.</b> כל הדוגמאות מתרחשות בעולם אחד מומצא: מועצה אזורית "עמק הדרור", העיר "נווה צפון" והרשות הקולטת "חוף התכלת". ההשראה למבנה, לפערים ולסדרי הגודל באה ממסמכי הגלם של פיילוט פינוי היישובים, אבל אף שם, מספר או מסמך כאן אינו אמיתי.</div>
      <div class="stats"><div class="card"><b>${n}</b> דוגמאות</div><div class="card"><b>${w.length}</b> צמתים בעולם הבדוי</div><div class="card"><b>${Object.keys(FIRST).filter((k) => FIRST[k]).length}</b> צמתים נוספים שהדוגמאות יוצרות</div></div>
      <h2>העולם הבדוי בקצרה</h2>
      <div class="panel"><h3>המשימות</h3><ul>${mis.map((m) => `<li>${nodeLink(m.id)} ${esc(m.fields.name_he)} <span class="muted small">· מצב תוכנית: ${esc(m.fields.plan_status)} · שער איכות: ${esc(m.fields.quality_gate_status)}</span></li>`).join("")}</ul>
      <h3>היישובים</h3><ul>${com.map((c) => `<li>${nodeLink(c.id)} ${esc(c.fields.name_he)} <span class="muted small">· ${c.fields.distance_km} ק"מ מהגבול · ${c.fields.population.toLocaleString("he-IL")} תושבים</span></li>`).join("")}</ul>
      <p class="small">הסיפור המרכזי: תוכנית הקליטה הארצית ישנה ואישורה פג, ליישובי 0–2 ק"מ יש תוכנית מבצעית בלי הסעה נגישה מספקת, ולטווח 2–7 ק"מ (כולל העיר) אין תוכנית בכלל. <a href="#/world">כל הצמתים בעולם הבדוי</a></p></div>
      <h2>רכיבים</h2>${listCards(coreComps.map((c) => c.id))}
      <h2>תשתית והיבטי רוחב</h2>${listCards(infraComps.map((c) => c.id))}
      <h2>מנועים</h2>${listCards(engines.map((e) => e.id))}
      <h2>סוכני AI</h2>${listCards(agents.map((e) => e.id))}
      <h2>כלים</h2>${D.categories.map((c) => `<h3>${esc(c.name)}</h3>${listCards(D.tools.filter((t) => t.cat === c.id).map((t) => t.id))}`).join("")}
      ${footer()}`;
  }
  function viewItem(id) {
    const ex = X.examples[id], L = LOGIC[id] || {};
    markActive(id);
    const k = kindOf(id);
    if (!ex) { $main.innerHTML = `<h1>${badge(k)} ${esc(titleOf(id))}</h1><p class="muted">עוד אין דוגמה לפריט הזה.</p><p><a href="${mapHref(id)}">לוגיקת הפעולה במפת הכלים ↗</a></p>${footer()}`; return; }
    const sortIo = (a, b) => a.io - b.io;
    $main.innerHTML = `<p class="crumbs"><a href="#/">דוגמאות</a> › ${kindLabel[k]}</p>
      <h1>${k === "component" && COMPS[id].group === "core" ? "" : badge(k) + " "}${esc(titleOf(id))}</h1>
      <p><a class="btn-link" href="${mapHref(id)}">לוגיקת הפעולה של הפריט במפת הכלים ↗</a></p>
      <section class="ex">
        <h2>${esc(ex.title)}</h2>
        <p class="scenario">${esc(ex.scenario)}</p>
        ${L.trigger ? `<p class="muted small"><b>מתי הפריט פועל (מלוגיקת הפעולה):</b> ${esc(L.trigger)}</p>` : ""}
        <h3>קלט</h3>${[...ex.inputs].sort(sortIo).map((e) => ioBlock(e, "inputs", L)).join("")}
        <h3>תהליך העיבוד</h3><ol class="proc">${ex.processing.map((s) => `<li>${esc(s)}</li>`).join("")}</ol>
        <h3>פלט</h3>${[...ex.outputs].sort(sortIo).map((e) => ioBlock(e, "outputs", L)).join("")}
        ${ex.human ? `<p class="notice"><b>האישור האנושי בדוגמה:</b> ${esc(ex.human)}</p>` : ""}
      </section>${footer()}`;
  }
  function viewNode(id) {
    const w = WORLD[id], f = FIRST[id];
    const uses = USES[id] || [];
    const nd = w || (f && f.node);
    if (!nd) { $main.innerHTML = `<h1 class="ltr">${esc(id)}</h1><p class="muted">הצומת מוזכר בקשר, אבל אין לו פירוט באף דוגמה.</p>${footer()}`; return; }
    const ins = [...new Set(uses.filter((u) => u.side === "inputs").map((u) => u.item))];
    const outs = [...new Set(uses.filter((u) => u.side === "outputs").map((u) => u.item))];
    const incoming = [];
    for (const n of X.world.nodes) for (const r of n.rels || []) if (r.to === id) incoming.push({ from: n.id, type: r.type });
    const chips = (ids) => ids.length ? `<div class="chips">${ids.map((i) => `<a class="chip" href="${itemHref(i)}">${esc(titleOf(i))}</a>`).join("")}</div>` : `<p class="muted">—</p>`;
    $main.innerHTML = `<p class="crumbs"><a href="#/world">העולם הבדוי</a> › ${esc(entName(nd.label))}</p>
      <h1><span class="ltr">${esc(id)}</span> ${esc((nd.fields || {}).name_he || "")}</h1>
      <p class="lead">${w ? "צומת בעולם הבדוי המשותף לכל הדוגמאות." : `צומת שנוצר בדוגמה של <a href="${itemHref(f.item)}">${esc(titleOf(f.item))}</a>.`}</p>
      ${nodeCard(w ? nd : { ...nd, changed: [] }, { noName: true })}
      ${incoming.length ? `<h3>קשרים נכנסים בעולם הבדוי</h3><div class="rels">${incoming.map((r) => `<span class="relx">${nodeLink(r.from)} → <span class="rel ltr">${esc(r.type)}</span></span>`).join("")}</div>` : ""}
      <h3>פריטים שקוראים את הצומת בדוגמה שלהם (${ins.length})</h3>${chips(ins)}
      <h3>פריטים שכותבים או מעדכנים אותו (${outs.length})</h3>${chips(outs)}
      ${footer()}`;
  }
  function viewWorld() {
    const byLayer = {};
    for (const n of X.world.nodes) {
      const l = (ENT.types[n.label] || {}).layer || 0;
      (byLayer[l] = byLayer[l] || []).push(n);
    }
    $main.innerHTML = `<h1>העולם הבדוי: ${X.world.nodes.length} צמתים</h1>
      <p class="lead">הצמתים שכל הדוגמאות חולקות, לפי שכבות האונטולוגיה. ${esc(X.world.note)}</p>
      ${Object.keys(byLayer).sort((a, b) => a - b).map((l) => `<h2>שכבה ${l}: ${esc(ENT.layers[l] || "")}</h2>
        <div class="scroll-x"><table class="io"><thead><tr><th>מזהה</th><th>ישות</th><th>שם או תיאור</th><th>בשימוש בדוגמאות</th></tr></thead><tbody>
        ${byLayer[l].map((n) => `<tr><td>${nodeLink(n.id)}</td><td>${esc(entName(n.label))}</td><td>${esc(String(n.fields.name_he || n.fields.statement || n.fields.title || n.fields.indicator || n.fields.question || n.fields.description || n.fields.magnitude || "").slice(0, 110))}</td><td>${(USES[n.id] || []).length || '<span class="muted">0</span>'}</td></tr>`).join("")}
        </tbody></table></div>`).join("")}${footer()}`;
  }

  // ---------- router ----------
  function route() {
    const [view, a] = location.hash.replace(/^#\/?/, "").split("/").map(decodeURIComponent);
    markActive(null);
    document.getElementById("sidebar").classList.remove("open");
    try {
      if (!view) viewHome();
      else if (view === "item" && kindOf(a)) viewItem(a);
      else if (view === "node" && a) viewNode(a);
      else if (view === "world") viewWorld();
      else $main.innerHTML = `<h1>הדף לא נמצא</h1><p><a href="#/">חזרה לדף הבית</a></p>`;
    } catch (e) {
      console.error(e);
      $main.innerHTML = `<h1>שגיאה בהצגת הדף</h1><p>${esc(e.message)}</p>`;
    }
    window.scrollTo(0, 0);
    document.title = (view ? (document.querySelector("main h1")?.textContent || "") + " · " : "") + "MRFPS — דוגמאות פיקטיביות";
  }
  document.addEventListener("click", (ev) => {
    const card = ev.target.closest(".card.link");
    if (card && !ev.target.closest("a")) location.hash = card.dataset.href;
  });
  document.getElementById("menuBtn").addEventListener("click", () => document.getElementById("sidebar").classList.toggle("open"));
  buildSidebar();
  window.addEventListener("hashchange", route);
  route();
})();
