"""Pull the classical-baseline columns out of the 2026 run logs, and flag edited rows.

Input: qrag_telemetry_N150_run_1776587682.csv and qrag_telemetry_N1200.csv (main branch).
Output: data/original_runs/*_classical_only.csv.

Dropped: every Quantum_* and Quantum_Outperformed_* column. The quantum parser
never saw the candidate answers, so those columns record optimiser convergence,
not disambiguation (see WITHDRAWN.md).
Added: `edited_by_smoothing`. It is True where `smooth_syntactic_gradients`
rewrote the row's truth/conflict strings: every third item, marked by the
appended text " is the target for: ".

Usage: python analysis/extract_original_classical_runs.py <N150 csv> <N1200 csv>
"""
import csv, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for src, name in zip(sys.argv[1:3], ["N150", "N1200"]):
    rows = list(csv.DictReader(open(src, encoding="utf8")))
    keep = [k for k in rows[0] if not k.startswith("Quantum")]
    out = ROOT / "data" / "original_runs" / f"telemetry_{name}_classical_only.csv"
    with open(out, "w", newline="", encoding="utf8") as fh:
        w = csv.DictWriter(fh, fieldnames=keep + ["edited_by_smoothing"])
        w.writeheader()
        for r in rows:
            d = {k: r[k] for k in keep}
            d["edited_by_smoothing"] = " is the target for: " in r["Ground-Truth Contextual Target"]
            w.writerow(d)
    print(out.name, len(rows), "rows")
