"""Rebuild the N = 1200 ambiguity dataset exactly as it was generated, before any edits.

The 2026 pipeline (qrag_1200_on_simulator8, main branch) applied
`smooth_syntactic_gradients` to every third item, rewriting its `truth` and
`conflict` strings. This script takes the 1,200 sentences that run used and pulls
their original, unedited fields from the source JSON files in data/dataset_sources/.

Usage: python analysis/build_dataset.py <path to qrag_telemetry_N1200.csv from the main branch>
"""
import csv, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "dataset_sources"

source = {}
for f in sorted(SRC.glob("*.json")):
    for item in json.load(open(f, encoding="utf8")):
        source.setdefault(item["text"], dict(item, source_file=f.name))

rows = list(csv.DictReader(open(sys.argv[1], encoding="utf8")))
out, missing = [], []
for r in rows:
    item = source.get(r["Sentence"])
    if item is None:
        missing.append(r["Sentence"]); continue
    out.append({k: item[k] for k in ("class", "text", "query", "truth", "conflict", "source_file")})

assert not missing, f"{len(missing)} sentences not found in sources"
json.dump(out, open(ROOT / "data" / "ambiguity_dataset_N1200.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)
print(len(out), "items written to data/ambiguity_dataset_N1200.json")
