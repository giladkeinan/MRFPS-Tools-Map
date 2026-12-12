"""Check the fictional world and the example records against the ontology schema and the logic records.

Usage:  python -X utf8 check.py                 (world + every examples/*.json)
        python -X utf8 check.py b3.json          (world + one file)
Prints one line per problem and a summary. Exit code 1 if there are errors.
"""
import glob
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent          # examples/data
TOOLS = HERE.parent.parent                               # mrfps-tools-site
ONTO = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].endswith("mrfps-ontology-app") else TOOLS.parent / "mrfps-ontology-app"
s = (ONTO / "js/schema.js").read_text(encoding="utf-8")
S = json.loads(s[s.index("{"):s.rindex("}") + 1])
TYPES = S["types"]
SKEL = {f["name"]: f for f in S["skeleton"]}
RELS = {}
for r in S["relations"]:
    RELS.setdefault(r["type"], []).append(r)
LOGIC = {}
for f in sorted((TOOLS / "logic").glob("*.json")):
    LOGIC.update(json.loads(f.read_text(encoding="utf-8")))
WORLD = json.loads((HERE / "world.json").read_text(encoding="utf-8"))["nodes"]


def label_of_id(i):
    hits = [k for k, t in TYPES.items() if re.match(t["idRegex"], i)]
    return hits[0] if len(hits) == 1 else (hits or [None])[0]


def check_node(nd, where, errs):
    lab, nid = nd.get("label"), nd.get("id", "")
    t = TYPES.get(lab)
    if not t:
        errs.append(f"{where}: unknown label {lab}")
        return
    if not re.match(t["idRegex"], nid):
        errs.append(f"{where}: id {nid} does not match {t['idPattern']}")
    fields = {f["name"]: f for f in t["fields"]}
    for k, v in nd.get("fields", {}).items():
        f = fields.get(k) or SKEL.get(k)
        if k == "node_id":
            continue
        if not f:
            errs.append(f"{where} {nid}: field {k} is not in {lab}")
            continue
        opts = f.get("options")
        if opts and v not in ("", None):
            vals = v if isinstance(v, list) else [v]
            bad = [x for x in vals if x not in opts]
            if bad:
                errs.append(f"{where} {nid}: {k}={bad} not in {opts}")
    for r in nd.get("rels", []):
        defs = RELS.get(r.get("type"))
        if not defs:
            errs.append(f"{where} {nid}: unknown relation {r.get('type')}")
            continue
        tl = label_of_id(r.get("to", ""))
        ok = any((lab in d["from"] or "*" in d["from"]) and (tl in d["to"] or "*" in d["to"] or not d["to"]) for d in defs)
        if ok:
            for k, v in (r.get("props") or {}).items():
                pd = [pp for d in defs for pp in d["props"] if pp["name"] == k]
                if not pd:
                    errs.append(f"{where} {nid}: {r['type']} has no property {k}")
                elif pd[0].get("options") and v not in pd[0]["options"]:
                    errs.append(f"{where} {nid}: {r['type']}.{k}={v} not in {pd[0]['options']}")
        if not ok:
            errs.append(f"{where} {nid}: {lab} -{r['type']}-> {r.get('to')} ({tl}) not allowed; allowed "
                        + "; ".join(f"{d['from']}→{d['to']}" for d in defs))


def check_example(iid, ex, where, errs, warns):
    L = LOGIC.get(iid)
    if not L:
        errs.append(f"{where}: no logic record for {iid}")
        return
    for key in ("title", "scenario", "inputs", "processing", "outputs"):
        if not ex.get(key):
            errs.append(f"{where} {iid}: missing {key}")
    for side, lst in (("inputs", L.get("inputs", [])), ("outputs", L.get("outputs", []))):
        got = {}
        for e in ex.get(side, []):
            got.setdefault(e.get("io"), []).append(e)
        for idx, io in enumerate(lst):
            es = got.get(idx)
            if not es:
                errs.append(f"{where} {iid}: {side}[{idx}] ({io.get('entity') or io.get('sourceNote', '')[:30]}) has no example")
                continue
            for e in es:
                if not (e.get("source") if side == "inputs" else e.get("target")):
                    errs.append(f"{where} {iid}: {side}[{idx}] has no {'source' if side == 'inputs' else 'target'}")
                nodes = e.get("nodes", [])
                if io.get("entity"):
                    if not nodes:
                        errs.append(f"{where} {iid}: {side}[{idx}] {io['entity']} has no nodes")
                    for nd in nodes:
                        if nd.get("label") != io["entity"]:
                            errs.append(f"{where} {iid}: {side}[{idx}] node {nd.get('id')} is {nd.get('label')}, expected {io['entity']}")
                    for fld in io.get("fields", []):
                        if nodes and not any(fld in nd.get("fields", {}) for nd in nodes):
                            errs.append(f"{where} {iid}: {side}[{idx}] {io['entity']} lacks field {fld}")
                    for rel in io.get("rels", []):
                        outgoing = any(io["entity"] in d["from"] or ("*" in d["from"] and io["entity"] not in d["to"]) for d in RELS.get(rel, []))
                        if not outgoing:
                            continue  # the relation points into this label; it is drawn on the node at the other end
                        if nodes and not any(r.get("type") == rel for nd in nodes for r in nd.get("rels", [])):
                            warns.append(f"{where} {iid}: {side}[{idx}] {io['entity']} shows no {rel}")
                elif not (e.get("raw") or nodes):
                    errs.append(f"{where} {iid}: {side}[{idx}] non-entity io needs raw")
                for j, nd in enumerate(nodes):
                    check_node(nd, f"{where} {iid} {side}[{idx}]", errs)
        for e in ex.get(side, []):
            if not isinstance(e.get("io"), int) or e["io"] >= len(lst):
                errs.append(f"{where} {iid}: {side} io index {e.get('io')} out of range")


def main():
    errs, warns = [], []
    ids = [n["id"] for n in WORLD]
    for d in {i for i in ids if ids.count(i) > 1}:
        errs.append(f"world: duplicate id {d}")
    for nd in WORLD:
        check_node(nd, "world", errs)
    args = [a for a in sys.argv[1:] if not a.endswith("mrfps-ontology-app")]
    files = args or sorted(glob.glob(str(HERE / "b*.json")))
    seen = {}
    for f in files:
        try:
            data = json.loads(pathlib.Path(f).read_text(encoding="utf-8"))
        except Exception as ex:
            errs.append(f"{f}: JSON error {ex}")
            continue
        for iid, ex in data.items():
            if iid in seen:
                errs.append(f"{f}: {iid} also in {seen[iid]}")
            seen[iid] = pathlib.Path(f).name
            check_example(iid, ex, pathlib.Path(f).name, errs, warns)
    if not args:
        for iid in sorted(set(LOGIC) - set(seen)):
            warns.append(f"missing example for {iid}")
    for e in errs:
        print("ERROR", e)
    for w in warns:
        print("WARN ", w)
    print(f"{len(seen)} examples, {len(errs)} errors, {len(warns)} warnings")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
