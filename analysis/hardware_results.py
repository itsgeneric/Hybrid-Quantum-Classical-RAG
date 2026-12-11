"""Recompute every hardware number in RESULTS.md from the CSVs in data/hardware/.

These are engineering measurements of signal strength (|<Z>|) on ibm_fez. They do
not measure parsing correctness: the circuits' parameters were either random or
optimised per sentence toward outcome 0, and the quantum model never saw the
candidate answers (see WITHDRAWN.md).

Usage: python analysis/hardware_results.py   -> results/hardware_results.txt
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
H = ROOT / "data" / "hardware"
lines = []
def say(s=""):
    print(s); lines.append(s)

def trex(name, file, raw_col, mit_col):
    d = pd.read_csv(H / file)
    raw, mit = d[raw_col].abs(), d[mit_col].abs()
    say(f"{name}: n={len(d)}  mean|<Z>| raw {raw.mean():.4f} -> TREX {mit.mean():.4f}  "
        f"(median {raw.median():.4f} -> {mit.median():.4f}); increased on {(mit > raw).sum()}/{len(d)}, "
        f"equal on {(mit == raw).sum()}, decreased on {(mit < raw).sum()}")

say("== TREX readout mitigation (resilience_level 0 vs 1), ibm_fez ==")
trex("Run A (random parameters, 150 circuits)", "QEM_Probability_Drift_Logs_N150_1776624096_Publication_Ready.csv",
     "Unmitigated E(θ)", "Mitigated E(θ) (TREX)")
trex("Run B (locally trained parameters, 150 circuits)", "IEEE_TQE_Final_Telemetry_N150_1776681896_FIXED.csv",
     "Unmitigated E(θ)", "Mitigated E(θ) (TREX)")
trex("Run C (random parameters, 12 circuits)", "hardware_qem_isolation_ibm_fez_rescued_1776592142.csv",
     "Unmitigated E(Z)", "Mitigated E(Z) (TREX)")
say("Note: runs A and B were clipped to [-1, 1] after mitigation (qrag_assets1 cells 5/8); TREX can overshoot.")

say("\n== Zero-noise extrapolation by gate folding (resilience_level 0), ibm_fez, 150 circuits ==")
z = pd.read_csv(H / "IEEE_TQE_Ablation2_ZNE_RECOVERED_1776696575.csv")
cols = [c for c in z.columns if "Noise" in c]
for c in cols:
    say(f"  {c:24s} mean|<Z>| {z[c].abs().mean():.4f}")
mono = ((z[cols[0]].abs() >= z[cols[1]].abs()) & (z[cols[1]].abs() >= z[cols[2]].abs())).sum()
say(f"  |<Z>| decays monotonically 1x>=3x>=5x on {mono}/{len(z)} circuits")

say("\n== CZ-removal ablation, ibm_fez, 150 circuits (TREX on) ==")
a = pd.read_csv(H / "IEEE_TQE_Ablation1_N150_FINAL_1776688840.csv")
c, r, p = a["Control E(θ)"], a["Ablated E(θ)"], a["Depth-Parity E(θ)"]
say(f"  same outcome sign, control vs Ry-only:        {(np.sign(c) == np.sign(r)).sum()}/{len(a)}")
say(f"  same outcome sign, control vs depth-matched: {(np.sign(c) == np.sign(p)).sum()}/{len(a)}")
say(f"  mean|<Z>| control {c.abs().mean():.4f}, Ry-only {r.abs().mean():.4f}, depth-matched {p.abs().mean():.4f}")
say(f"  mean |control - Ry-only| = {(c - r).abs().mean():.4f}")

say("\n== Batched submission on disjoint qubit regions, ibm_fez (job d7iakpk93s0c738tpcp0) ==")
t = pd.read_csv(H / "hardware_disjoint_topology_ibm_fez.csv")
for _, row in t.iterrows():
    say(f"  {row['Target SubGraph']}: {row['Logical Qubits']} qubits on physical {row['Confirmed Physical Qubits (IBM Hardware)']}")
queue, qpu = 129.12, 4.00   # IBM job metrics printed in qrag_assets2 (cell 4 output)
say(f"  IBM-recorded queue {queue:.2f} s + QPU {qpu:.2f} s = {queue + qpu:.2f} s for 5 circuits -> {(queue + qpu) / 5:.2f} s per circuit")
say("  A one-circuit job was not timed; the 'sequential' comparison assumes a similar queue wait per job.")

(ROOT / "results" / "hardware_results.txt").write_text("\n".join(lines) + "\n", encoding="utf8")
