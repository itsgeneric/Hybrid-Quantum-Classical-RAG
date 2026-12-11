"""Re-run both classical baselines on the original, unedited N = 1200 dataset.

Writes results/classical_baselines_N1200_rerun.csv (one row per item) and prints
accuracy overall and per class. Also writes a sentence-blind control for spaCy:
the same heuristic with the sentence replaced by the question, to show how much
of the heuristic's score comes from the sentence at all.

Usage: python analysis/reproduce_classical_baselines.py
"""
import csv, json, sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from baseline_parsers import SpacyParser, AgenticParser

ROOT = Path(__file__).resolve().parents[1]
data = json.load(open(ROOT / "data" / "ambiguity_dataset_N1200.json", encoding="utf8"))

sp, ag = SpacyParser(), AgenticParser()
rows = []
for i, it in enumerate(data):
    rows.append({
        "class": it["class"], "text": it["text"], "query": it["query"],
        "truth": it["truth"], "conflict": it["conflict"],
        "spacy_correct": sp.parse(it["text"], it["truth"], it["conflict"]),
        "spacy_on_question_only": sp.parse(it["query"], it["truth"], it["conflict"]),
        "bge_correct": ag.parse(it["query"], it["truth"], it["conflict"]),
    })
    if (i + 1) % 200 == 0:
        print(f"  {i + 1}/{len(data)}", flush=True)

out = ROOT / "results" / "classical_baselines_N1200_rerun.csv"
with open(out, "w", newline="", encoding="utf8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)

def acc(rs, k): return 100 * sum(r[k] for r in rs) / len(rs)
by = defaultdict(list)
for r in rows: by[r["class"]].append(r)
print(f"\nALL ({len(rows)}): spaCy {acc(rows,'spacy_correct'):.2f}%  BGE {acc(rows,'bge_correct'):.2f}%  "
      f"spaCy-question-only {acc(rows,'spacy_on_question_only'):.2f}%")
for c, rs in by.items():
    print(f"  {c:26s} n={len(rs)}  spaCy {acc(rs,'spacy_correct'):5.1f}%  BGE {acc(rs,'bge_correct'):5.1f}%  "
          f"spaCy-q-only {acc(rs,'spacy_on_question_only'):5.1f}%")
