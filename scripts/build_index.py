"""Build embeddings.js: a precomputed semantic index of every item in data.js.

Model: intfloat/multilingual-e5-small (384 dims, supports Hebrew). The browser encodes the
query with the same model (Xenova/multilingual-e5-small via transformers.js), so query and
passages live in the same vector space. e5 expects the prefixes "passage: " and "query: ".

Each item gets several vectors: its full passage, its name + description, and each sentence of the
description. At query time an item's score is the best match among its vectors ("multi-vector").
On a labelled set of 18 Hebrew/English queries this raised hit@3 from 13 to 15 (see README).

Items with a logic-of-operation record (logic/*.json) get up to three more vectors: when it runs and
its steps; its processing and human stop; and what it reads and writes. So a query about how something
works ("to whom is an open question sent") finds the item even when its description does not say it.
Pass --no-logic to build without them (for comparison).

Vectors are L2-normalised, quantised to int8 (v * 127) and stored base64 to keep the file small.
Run after every change to data.js:  python scripts/build_index.py
"""
import base64
import glob
import json
import re
import sys

import numpy as np
from sentence_transformers import SentenceTransformer

from common import ROOT, load_data, validate

MODEL = "intfloat/multilingual-e5-small"
BROWSER_MODEL = "Xenova/multilingual-e5-small"


def passages(d):
    tools = {t["id"]: t for t in d["tools"]}
    comps = {c["id"]: c for c in d["components"]}
    cats = {c["id"]: c["name"] for c in d["categories"]}
    layers = {l["id"]: l for l in d["layers"]}
    # reverse map: which components / engines use each tool
    used_by = {t: [] for t in tools}
    for c in d["components"]:
        for t in c["tools"]:
            used_by[t].append(c["name"])
    for e in d["engines"]:
        for t in e["tools"]:
            used_by[t].append(e.get("he") or e["name"])

    out = []
    for t in d["tools"]:
        lay = "; ".join(layers[l]["name"] for l in t["layers"])
        uses = "; ".join(dict.fromkeys(used_by[t["id"]]))[:600]
        out.append(("tool", t["id"], f"{t['name']}. {cats[t['cat']]}. {t['desc']} שכבה: {lay}. משמש ב: {uses}"))
    for c in d["components"]:
        names = ", ".join(tools[t]["name"] for t in c["tools"])
        out.append(("component", c["id"], f"רכיב {c['num']}: {c['name']} ({c['en']}). {c['desc']} כלים: {names}"))
    for e in d["engines"]:
        names = ", ".join(tools[t]["name"] for t in e["tools"])
        cn = ", ".join(comps[c]["name"] for c in e["components"])
        kind = "סוכן AI" if e["kind"] == "agent" else "מנוע"
        out.append(("engine", e["id"], f"{kind}: {e['name']} — {e['he']}. {e['desc']} רכיב: {cn}. כלים: {names}"))
    for l in d["layers"]:
        extra = l.get("desc") or l.get("q", "")
        cn = ", ".join(comps[c]["name"] for c in l.get("components", []))
        out.append(("layer", l["id"], f"שכבה: {l['name']}. {extra} {cn}"))
    return out


def sentences(text):
    return [x for x in re.split(r"(?<=[.!?:])\s+", text) if len(x) > 15]


def load_logic():
    out = {}
    for f in sorted(glob.glob(str(ROOT / "logic" / "*.json"))):
        out.update(json.load(open(f, encoding="utf-8")))
    return out


def load_entity_names():
    text = (ROOT / "entities.js").read_text(encoding="utf-8")
    body = json.loads(text[text.index("{"):text.rindex("}") + 1])
    return {k: v["he"] for k, v in body["types"].items()}


def logic_texts(title, L, ent_he, limit=1200):
    """Up to three passages from an item's logic record, each anchored with the item's title."""
    def io_line(lst):
        parts = []
        for x in lst:
            name = ent_he.get(x["entity"], x["entity"]) if x["entity"] else x.get("sourceNote") or x.get("targetNote") or ""
            parts.append(f"{name}: {x.get('note', '')}".strip())
        return " ".join(parts)
    texts = [
        f"{title}. מתי פועל: {L.get('trigger', '')} שלבי הפעולה: {' '.join(L.get('logic', []))}",
        f"{title}. תהליך העיבוד: {' '.join(L.get('processing', []))} אישור אנושי: {L.get('human', '')}",
        f"{title}. קלט: {io_line(L.get('inputs', []))} פלט: {io_line(L.get('outputs', []))}",
    ]
    return [t[:limit] for t in texts if len(t) > len(title) + 30]


def vector_texts(d, items, with_logic=True):
    """Texts to embed for each item: full passage + name/description + each description sentence."""
    by_id = {x["id"]: x for x in d["tools"] + d["components"] + d["engines"] + d["layers"]}
    out = []
    for kind, iid, full in items:
        x = by_id[iid]
        desc = x.get("desc") or x.get("q", "")
        title = x["name"] + (f" — {x['he']}" if x.get("he") else "") + (f" ({x['en']})" if x.get("en") else "")
        texts = [full, f"{title}. {desc}"] + sentences(desc)
        if with_logic and iid in LOGIC:
            texts += logic_texts(title, LOGIC[iid], ENT_HE)
        out.append(list(dict.fromkeys(texts)))
    return out


LOGIC = load_logic()
ENT_HE = load_entity_names()


def main():
    d = load_data()
    problems = validate(d)
    if problems:
        raise SystemExit("data.js has problems:\n" + "\n".join(problems))
    items = passages(d)
    model = SentenceTransformer(MODEL)
    groups = vector_texts(d, items, with_logic="--no-logic" not in sys.argv)
    flat = [t for g in groups for t in g]
    owner = [i for i, g in enumerate(groups) for _ in g]
    vec = model.encode(["passage: " + t for t in flat], normalize_embeddings=True,
                       batch_size=32, show_progress_bar=False)
    q = np.clip(np.round(vec * 127), -127, 127).astype(np.int8)
    index = {
        "model": BROWSER_MODEL, "dims": int(vec.shape[1]), "prefix": "query: ",
        "items": [[p[0], p[1]] for p in items],
        "owner": owner,
        "vectors": base64.b64encode(q.tobytes()).decode("ascii"),
    }
    (ROOT / "embeddings.js").write_text(
        "// Generated by scripts/build_index.py — do not edit by hand.\n"
        "window.MRFPS_INDEX = " + json.dumps(index, ensure_ascii=False) + ";\n", encoding="utf-8")
    print(f"indexed {len(items)} items as {len(flat)} vectors, dims={vec.shape[1]}")


if __name__ == "__main__":
    main()
