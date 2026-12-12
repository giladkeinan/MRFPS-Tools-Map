"""בניית לוגיקת הפעולה וקישור דו-כיווני לאונטולוגיה.

קלט:
  logic/*.json            רשומות לוגיקת פעולה לפי מזהה פריט (רכיב, מנוע, סוכן, כלי)
  ONTOLOGY_APP/js/schema.js  הסכמה של אפליקציית האונטולוגיה (סוגי ישויות, שדות, קשרים)
פלט:
  logic.js                window.MRFPS_LOGIC   (באתר הזה)
  entities.js             window.MRFPS_ENTITIES (שמות ישויות, שדות וקשרים, לתצוגה)
  ONTOLOGY_APP/js/usage.js window.MRFPS_USAGE   (הכיוון ההפוך: ישות -> פריטים)

הרצה:  python -X utf8 scripts/build_logic.py [נתיב לתיקיית MRFPS-Ontology-App]
"""
import glob, json, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ONTO = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), "mrfps-ontology-app")
TOOLS_URL = "https://giladkeinan.github.io/MRFPS-Tools-Map/"
ONTO_URL = "https://giladkeinan.github.io/MRFPS-Ontology-App/"


def load_js_json(path):
    s = open(path, encoding="utf-8").read()
    return json.loads(s[s.index("{"): s.rindex("}") + 1])


data = load_js_json(os.path.join(HERE, "data.js"))
schema = load_js_json(os.path.join(ONTO, "js", "schema.js"))

items = {}
for c in data["components"]:
    items[c["id"]] = {"route": "component", "kindHe": "רכיב", "name": (f"רכיב {c['num']}: " if c["group"] == "core" else "") + c["name"]}
for e in data["engines"]:
    items[e["id"]] = {"route": "engine", "kindHe": "סוכן" if e["kind"] == "agent" else "מנוע", "name": e["name"]}
for t in data["tools"]:
    items[t["id"]] = {"route": "tool", "kindHe": "כלי", "name": t["name"]}

skel = {f["name"]: f.get("label", "") for f in schema["skeleton"]}
types = {}
for label, t in schema["types"].items():
    fields = dict(skel)
    fields.update({f["name"]: f.get("label", "") for f in t.get("fields", [])})
    types[label] = {"he": t["he"], "layer": t["layer"], "fields": fields}
relations = {r["type"]: {"from": r["from"], "to": r["to"], "meaning": r.get("meaning", "")} for r in schema["relations"]}

logic = {}
for f in sorted(glob.glob(os.path.join(HERE, "logic", "*.json"))):
    part = json.load(open(f, encoding="utf-8"))
    dup = set(part) & set(logic)
    if dup:
        sys.exit(f"{os.path.basename(f)}: מזהים כפולים {sorted(dup)}")
    logic.update(part)

errors = []
for iid, L in logic.items():
    if iid not in items:
        errors.append(f"{iid}: מזהה פריט לא קיים ב-data.js")
    for kind in ("inputs", "outputs"):
        for i, x in enumerate(L.get(kind, [])):
            e = x.get("entity")
            if e is None:
                if x.get("fields"):
                    errors.append(f"{iid}.{kind}[{i}]: שדות בלי ישות")
                continue
            if e not in types:
                errors.append(f"{iid}.{kind}[{i}]: ישות לא קיימת {e}")
                continue
            for fl in x.get("fields", []):
                if fl not in types[e]["fields"]:
                    errors.append(f"{iid}.{kind}[{i}]: לישות {e} אין שדה {fl}")
            for r in x.get("rels", []):
                if r not in relations:
                    errors.append(f"{iid}.{kind}[{i}]: קשר לא קיים {r}")
if errors:
    print("\n".join(errors))
    sys.exit(f"{len(errors)} שגיאות")

missing = [i for i in items if i not in logic]

usage = {label: {"reads": {}, "writes": {}} for label in types}
for iid, L in logic.items():
    for kind, key in (("inputs", "reads"), ("outputs", "writes")):
        for x in L.get(kind, []):
            if x.get("entity"):
                usage[x["entity"]][key].setdefault(iid, set()).update(x.get("fields", []))
order = list(items)
usage_out = {label: {k: [[i, sorted(v[k][i])] for i in sorted(v[k], key=order.index)] for k in ("reads", "writes")} for label, v in usage.items()}

head = "/* נוצר אוטומטית מ-scripts/build_logic.py – לא לערוך ידנית. */\n"
with open(os.path.join(HERE, "logic.js"), "w", encoding="utf-8", newline="\n") as fh:
    fh.write(head + "window.MRFPS_LOGIC = " + json.dumps(logic, ensure_ascii=False, indent=1) + ";\n")
with open(os.path.join(HERE, "entities.js"), "w", encoding="utf-8", newline="\n") as fh:
    fh.write(head + "window.MRFPS_ENTITIES = " + json.dumps({"appUrl": ONTO_URL, "layers": schema["layers"], "types": types, "relations": relations}, ensure_ascii=False) + ";\n")
with open(os.path.join(ONTO, "js", "usage.js"), "w", encoding="utf-8", newline="\n") as fh:
    fh.write("/* נוצר אוטומטית מ-MRFPS-Tools-Map/scripts/build_logic.py – לא לערוך ידנית. */\n"
             + "window.MRFPS_USAGE = " + json.dumps({"toolsUrl": TOOLS_URL, "items": {i: items[i] for i in logic}, "types": usage_out}, ensure_ascii=False) + ";\n")

unused = [l for l in types if not usage[l]["reads"] and not usage[l]["writes"]]
print(f"{len(logic)} רשומות · חסרות {len(missing)}: {missing}")
print(f"ישויות בלי שימוש ({len(unused)}): {unused}")
