# Brief: fictional worked examples for the MRFPS tools map

You write one **fictional worked example** for each item in your batch (a component, engine, AI agent or third-party tool of the MRFPS model). The examples go on a website that shows, for every item, a concrete run: the input nodes with their field values, the processing with real numbers, and the output nodes, with the source of every input and the target of every output. All text the reader sees is in **Hebrew**. Field names, enum values, IDs and relation types stay in English, exactly as in the schema.

Everything is fictional. Do not use real towns, real people, real organisations' internal data, or real plan names. Use the fictional world below; invent new fictional details only when needed.

## Files (all paths relative to the folder that holds this brief)

- `world.json`: the shared fictional world, 140 nodes (`label`, `id`, `fields`, `rels`). **Reuse these nodes and their exact field values** wherever an input fits them, so examples are consistent across items. Read it whole before writing.
- `../mrfps-tools-site/logic/*.json`: the logic-of-operation record of each item (`trigger`, `logic[]`, `inputs[]`, `processing[]`, `outputs[]`, `human`). Each `inputs[i]` / `outputs[i]` has `entity` (ontology label or null), `source`/`target` kind, `sourceNote`/`targetNote`, `fields[]`, `rels[]`, `note`. **Your example must follow this record**: one example entry per io, in the same order.
- `../mrfps-tools-site/data.js`: names and descriptions of items (`window.MRFPS_DATA`), including which tools serve which component/engine/agent.
- `../mrfps-ontology-app/js/schema.js`: the ontology (`window.SCHEMA`): `types[label].fields[]` with `options` for enums, `idRegex`, `skeleton` (generic fields such as name_he, status, version, valid_from, confidence, epistemic_class, created_by_type), `relations[]` with allowed `from`/`to` and `props`.
- `check.py`: the validator. Run `python -X utf8 check.py examples/<your file>.json` and fix every ERROR. WARN lines about a relation not shown should be fixed where it makes sense.

## Output: `examples/<batch>.json`

One JSON object keyed by item id. UTF-8, `ensure_ascii=False` style (Hebrew as is), indent 1. Shape:

```json
{
 "c4": {
  "title": "רכיב 4 מזהה שאין ראיה מוכחת להסעה נגישה בנחל אלה",
  "scenario": "2–4 משפטים: מה קרה בעולם הבדוי, מה הפעיל את הפריט ומתי (תאריך בדוי).",
  "inputs": [
   {"io": 0, "source": "Neo4j, צומת RR-01 ושכניו (שאילתת Cypher: MATCH (r:ReadinessRequirement {node_id:'RR-01'})<-[:ABOUT]-(c:Claim) ...)",
    "nodes": [{"label": "ReadinessRequirement", "id": "RR-01", "fields": {"statement": "...", "req_type": "PERFORMANCE"}, "rels": [{"type": "ACTIVE_UNDER", "to": "SCR-B"}]}]},
   {"io": 1, "source": "SharePoint: sharepoint://exercises/even-derech-25.docx, עמ' 7", "raw": "קטע מהמסמך או רשומת האירוע, כפי שהיא מגיעה"}
  ],
  "processing": ["שלב 1 עם ערכים: ...", "שלב 2: 24 מקומות מול 49 נדרשים → פער של 25 ..."],
  "outputs": [
   {"io": 0, "target": "Neo4j: צומת חדש GAP-150, קשר AFFECTS אל TSK-04", "op": "CREATE",
    "nodes": [{"label": "Gap", "id": "GAP-150", "fields": {"gap_kind": "READINESS"}, "rels": [{"type": "AFFECTS", "to": "TSK-04"}]}]}
  ],
  "human": "מה רואה המאשר האנושי בדוגמה הזו ומה הוא מחליט (אם רלוונטי)."
 }
}
```

Rules:
1. **Cover every io.** For each `inputs[i]` and `outputs[i]` of the logic record write at least one entry with `"io": i`. Several entries for one io are fine (e.g. two Evidence sources).
2. **Entity io (`entity` not null):** give `nodes` of exactly that label. Across the nodes of the entry, **every field listed in the io's `fields` must appear with a concrete value**, and show the io's `rels` where possible. You may add other schema fields (and skeleton fields like `name_he`) when they help. Use only fields that exist in schema.js for that label or in the skeleton, and only enum values from `options`. IDs must match the label's `idRegex`. Relations must be allowed by schema.js (`from`/`to`; `*` means any); relation props go in `"props"`.
3. **Non-entity io (`entity` null: documents, event streams, logs, user input, external systems):** give `raw`: a short, realistic, fictional excerpt or record (a document paragraph, a JSON event, a log line, an API response) in the form it arrives.
4. **source / target:** concrete and specific, matching the io's `source`/`target` kind and note: e.g. `"Neo4j, צומת SIT-102"`, `"PostgreSQL, טבלה readiness.state_records, שורה 58123"`, `"Kafka topic mrfps.state.changes, offset 88412"`, `"SharePoint: sharepoint://plans/shaar-habayit-v1.3.pdf, סעיף 4.2"`, `"משתמש: ROL-EHD-02 בטופס Power Apps"`. For outputs say where it is written and how (new node, updated field, new relation, message, dashboard tile).
5. **op** on outputs: `CREATE`, `UPDATE` (show the new values; add `"changed": ["field", ...]` on the node), `RELATE` (only relations change), or `EMIT` (message, event, dashboard, file).
6. **processing:** 3–8 concrete steps that follow the record's `logic` and `processing`, with the actual values from the inputs, the rule or algorithm applied, thresholds, intermediate numbers and the result. The numbers must add up and must lead to the outputs.
7. **New nodes you create** (outputs, or inputs that the world lacks) use only your batch's ID range so batches never collide: for 3-digit ids (EV-nnn, GAP-nnn, SIT-nnn …) use **N50–N99** where N is your batch number (batch 3 → EV-350 … EV-399); for 2-digit ids (RR-nn, RSK-nn, ER-nn …) use **N0–N9** (batch 3 → RR-30 … RR-39); for Finding use `FND-EXN-nn`; for StateRecord `STR-<asset>-N50…`. Never reuse an id from `world.json` for a different thing; you may update a world node (op UPDATE) by its id.
8. **Tools:** a tool's example shows the tool doing its job inside one specific MRFPS item that uses it (name that item in the scenario, e.g. "Kafka בתוך רכיב 3"). Keep the tool's real, public behaviour accurate (APIs, query languages, config formats); only the data is fictional.
9. **Human stop:** if the record has a `human` stop, the example must respect it (AI output stays `PROPOSED_BY_AI` / `CANDIDATE` / `INDICATION` until approved), and `human` says what the approver sees and decides.
10. Privacy: no person-level data about named residents; aggregate counts only, roles by ROL code. Component 8 (C8) findings never go down to a single employee.
11. Keep each example tight: realistic, specific, no filler. Typical size 2–6 KB of JSON per item.

When done, run the checker on your file until it reports 0 errors, and report: the file name, the count of examples, and any io you could not fit cleanly (with the reason).
