"""Shared helpers: load data.js (a JSON body wrapped in `window.MRFPS_DATA = ...;`) and validate it."""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data.js"


def load_data():
    text = DATA.read_text(encoding="utf-8")
    body = re.sub(r"^\s*window\.MRFPS_DATA\s*=\s*", "", text)
    body = re.sub(r";\s*$", "", body.strip())
    return json.loads(body)


def validate(d):
    """Return a list of problems (empty if the data is consistent)."""
    errs = []
    tools = {t["id"] for t in d["tools"]}
    cats = {c["id"] for c in d["categories"]}
    layers = {l["id"] for l in d["layers"]}
    comps = {c["id"] for c in d["components"]}
    ids = [t["id"] for t in d["tools"]] + [l["id"] for l in d["layers"]] + \
          [c["id"] for c in d["components"]] + [e["id"] for e in d["engines"]]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        errs.append(f"duplicate ids: {sorted(dup)}")
    used = set()
    for t in d["tools"]:
        if t["cat"] not in cats:
            errs.append(f"tool {t['id']}: unknown category {t['cat']}")
        for l in t["layers"]:
            if l not in layers:
                errs.append(f"tool {t['id']}: unknown layer {l}")
    for c in d["components"]:
        for t in c["tools"]:
            if t not in tools:
                errs.append(f"component {c['id']}: unknown tool {t}")
            used.add(t)
    for e in d["engines"]:
        for t in e["tools"]:
            if t not in tools:
                errs.append(f"engine {e['id']}: unknown tool {t}")
            used.add(t)
        for c in e["components"]:
            if c not in comps:
                errs.append(f"engine {e['id']}: unknown component {c}")
    for l in d["layers"]:
        for c in l.get("components", []):
            if c not in comps:
                errs.append(f"layer {l['id']}: unknown component {c}")
    for t in sorted(tools - used):
        errs.append(f"tool {t} is not used by any component or engine")
    return errs


if __name__ == "__main__":
    d = load_data()
    problems = validate(d)
    print(f"{len(d['tools'])} tools, {len(d['components'])} components, "
          f"{len(d['engines'])} engines/agents, {len(d['layers'])} layers")
    print("\n".join(problems) if problems else "OK: data is consistent")
