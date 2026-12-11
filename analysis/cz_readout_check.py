"""Exact (statevector) check: can the CZ gates in the QRAG circuits change what is measured?

Builds the circuit from qrag_150/qrag_1200 (Ry per token -> CZ on each dependency
edge -> CX from every token qubit into an ancilla -> measure the ancilla) for every
sentence in the dataset, with random angles. It compares P(ancilla = 0) with and
without the CZ layer. It also checks the 2025 design (Ry -> CZ -> measure all
qubits) on the full output distribution.

Control: a variant with a second Ry layer after the CZs, to show what kind of
circuit *would* let entanglement affect the readout.

Usage: python analysis/cz_readout_check.py
"""
import json
from pathlib import Path

import numpy as np
import spacy
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

ROOT = Path(__file__).resolve().parents[1]
data = json.load(open(ROOT / "data" / "ambiguity_dataset_N1200.json", encoding="utf8"))
nlp = spacy.load("en_core_web_sm")
rng = np.random.default_rng(0)

def build(doc, theta, use_cz, design, theta2=None):
    toks = [t for t in doc if t.pos_ not in ("DET", "PUNCT", "AUX")]
    idx = {t: i for i, t in enumerate(toks)}
    n = len(toks)
    qc = QuantumCircuit(n + 1 if design == "ancilla" else n)
    for t, i in idx.items():
        qc.ry(theta[i], i)
    if use_cz:
        for t, i in idx.items():
            if t.head in idx and t.head != t:
                qc.cz(i, idx[t.head])
    if theta2 is not None:
        for i in range(n):
            qc.ry(theta2[i], i)
    if design == "ancilla":
        for i in range(n):
            qc.cx(i, n)
    return qc, n

max_anc, max_all, max_ctrl, n_edges, n_items = 0.0, 0.0, 0.0, 0, 0
for it in data:
    doc = nlp(it["text"])
    n = len([t for t in doc if t.pos_ not in ("DET", "PUNCT", "AUX")])
    if n == 0 or n > 14:
        continue
    th, th2 = rng.uniform(0, np.pi, n), rng.uniform(0, np.pi, n)
    # 2026 design: ancilla readout
    a, _ = build(doc, th, True, "ancilla"); b, _ = build(doc, th, False, "ancilla")
    pa = Statevector(a).probabilities([n]); pb = Statevector(b).probabilities([n])
    max_anc = max(max_anc, float(np.abs(pa - pb).max()))
    # 2025 design: measure all token qubits
    a, _ = build(doc, th, True, "all"); b, _ = build(doc, th, False, "all")
    max_all = max(max_all, float(np.abs(Statevector(a).probabilities() - Statevector(b).probabilities()).max()))
    # control: Ry after CZ
    a, _ = build(doc, th, True, "ancilla", th2); b, _ = build(doc, th, False, "ancilla", th2)
    max_ctrl = max(max_ctrl, float(np.abs(Statevector(a).probabilities([n]) - Statevector(b).probabilities([n])).max()))
    n_edges += sum(1 for t in doc if t.pos_ not in ("DET", "PUNCT", "AUX") and t.head != t
                   and t.head.pos_ not in ("DET", "PUNCT", "AUX"))
    n_items += 1

report = (f"sentences checked: {n_items} (CZ edges: {n_edges})\n"
          f"2026 design (ancilla readout): max |P(CZ) - P(no CZ)| = {max_anc:.2e}\n"
          f"2025 design (measure all):     max |P(CZ) - P(no CZ)| = {max_all:.2e}\n"
          f"control (Ry after CZ):         max |P(CZ) - P(no CZ)| = {max_ctrl:.3f}\n")
print(report)
(ROOT / "results" / "cz_readout_check.txt").write_text(report, encoding="utf8")
