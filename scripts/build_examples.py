"""Build examples/examples.js from examples/data/world.json and examples/data/b*.json.

Validates first with examples/data/check.py (fields, enum values, ids, relations against the ontology schema,
and coverage of every input and output of each logic record). Refuses to build if there are errors.
Run from the mrfps-tools-site folder:  python -X utf8 scripts/build_examples.py
"""
import glob
import json
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "examples" / "data"


def main():
    r = subprocess.run([sys.executable, "-X", "utf8", str(DATA / "check.py")], capture_output=True, text=True, encoding="utf-8")
    print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr)
    if r.returncode:
        print(r.stdout)
        raise SystemExit("examples have errors; not building")
    world = json.loads((DATA / "world.json").read_text(encoding="utf-8"))
    examples = {}
    for f in sorted(glob.glob(str(DATA / "b*.json"))):
        examples.update(json.loads(pathlib.Path(f).read_text(encoding="utf-8")))
    out = {"world": world, "examples": examples}
    (ROOT / "examples" / "examples.js").write_text(
        "/* נוצר אוטומטית מ-scripts/build_examples.py – לא לערוך ידנית. כל הנתונים בדויים. */\n"
        "window.MRFPS_EXAMPLES = " + json.dumps(out, ensure_ascii=False) + ";\n", encoding="utf-8")
    print(f"wrote examples.js: {len(examples)} examples, {len(world['nodes'])} world nodes")


if __name__ == "__main__":
    main()
