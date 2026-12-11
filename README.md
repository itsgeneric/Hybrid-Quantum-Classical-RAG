# QRAG: quantum circuits for syntactic ambiguity in RAG, with the record corrected

This branch (`qrag`) is the corrected version of the repository. It keeps every experiment from 2025–2026 whose numbers come from real runs, whether or not they favoured the quantum approach. Material that did not meet that bar is listed in [WITHDRAWN.md](WITHDRAWN.md), with the reason for each item; the originals remain in the history of the `main` branch.

## What the project asked

Retrieval-augmented generation (RAG) systems sometimes pass an ambiguous sentence to the language model with the wrong syntactic reading. A classic example: *"We painted the wall with cracks"*, where "with cracks" can attach to the wall or to the painting. The project asked whether a DisCoCat-style quantum circuit, built from a sentence's dependency parse and run on IBM quantum hardware, could pick the intended reading more reliably than classical methods. If it could, a RAG pipeline would send such sentences to it.

## What the evidence shows

**That question has not yet been tested.** The circuits used so far cannot answer it, because:

- **The entangling gates have no effect on the output.** The circuit applies Ry rotations, then a CZ gate on each dependency edge, then a measurement in the Z basis. CZ is diagonal in that basis, so it cannot change any measured probability. An exact simulation over all 1,200 dataset sentences gives a difference of 0.00 with vs without the CZ layer, and the CZ-removal run on ibm_fez left all 150 outcome signs unchanged ([results/cz_readout_check.txt](results/cz_readout_check.txt), [RESULTS.md](RESULTS.md) §3).
- **The quantum model never saw the candidate readings.** Its earlier "accuracy" figures measured optimiser convergence, not disambiguation (see [WITHDRAWN.md](WITHDRAWN.md)).

What the work does establish is listed in [RESULTS.md](RESULTS.md):

1. **Classical baselines on a 1,200-sentence synthetic ambiguity set** (re-run on the original, unedited data). The two original baselines fall below chance on the classes designed to mislead them, because neither one actually reads the sentence's syntax. A selector that reads the dependency parse directly reaches 71.9%, and a repetition rule solves the lexical-echo class (McNemar p < 1e-69 against both original baselines).
2. **The only held-out quantum-vs-classical comparison** (thematic correlator, ibm_brisbane, 2025): classical 70.8%, VQC 62.5%; both close to the majority-class rate.
3. **Hardware engineering on IBM ibm_fez (156-qubit Heron r2):** TREX readout mitigation, zero-noise extrapolation by gate folding, and batching circuits on disjoint qubit regions into one job.
4. **The CZ-removal null result**, which matches theory exactly.
5. **Learning and toy experiments** from 2025, kept as a record and labelled as such.

## Layout

| Path | Contents |
|---|---|
| `RESULTS.md` | Every result with its numbers, source file and limits |
| `WITHDRAWN.md` | What was removed and why |
| `experiments/00_learning/` | First Qiskit and QML notebooks (toy data) |
| `experiments/01_spacy_heuristic_and_per_sentence_circuits/` | 2025 spaCy heuristic on hand-made ambiguous sentences; per-sentence circuits on ibm_brisbane |
| `experiments/02_thematic_correlator/` | 2025 held-out classical vs VQC comparison |
| `experiments/03_hardware_engineering/` | 2026 ibm_fez runs: TREX, ZNE, CZ ablation, batching (trimmed; each notebook opens with a curation note) |
| `data/ambiguity_dataset_N1200.json` | The synthetic dataset, original and unedited (6 classes × 200) |
| `data/dataset_sources/` | The generated JSON files the dataset is drawn from |
| `data/original_runs/` | Classical columns of the 2026 run logs, with edited rows flagged |
| `data/hardware/` | Expectation values measured on ibm_fez |
| `analysis/` | Scripts that reproduce every number in RESULTS.md and every figure |
| `results/`, `figures/` | Their outputs |
| `main/`, `Classical Metrics Analysis/` | The classical RAG system (MongoDB vector RAG, Neo4j knowledge-graph RAG, plain LLM) and its evaluation |

## Reproduce

```bash
pip install qiskit spacy sentence-transformers pandas matplotlib
python -m spacy download en_core_web_sm
python analysis/cz_readout_check.py            # exact CZ check, about 1 min
python analysis/reproduce_classical_baselines.py  # downloads bge-reranker-v2-m3; CPU about 20 min
python analysis/hardware_results.py
python analysis/make_figures.py
```

`analysis/build_dataset.py` and `analysis/extract_original_classical_runs.py` show how `data/` was derived from the 2026 run logs on the `main` branch.

## What a real test of the question needs

1. A circuit where entanglement can change the output, e.g. rotations after the CZ layer or readout in another basis. `cz_readout_check.py` shows that adding one rotation layer is enough to make CZ matter.
2. A model that sees both candidate readings.
3. One set of parameters, trained on some sentences and tested on held-out ones.
4. An established ambiguity dataset (e.g. PP-attachment benchmarks) alongside the synthetic set, plus a real dependency parser and an LLM as baselines.

## People

The multi-institution study involved Rajeshwari M. R. (B.M.S. College of Engineering), Swetha M. D. (IIHMR Bengaluru), Madhura K. (Manipal Institute of Technology Bengaluru), Arun Kumar G. Hiremath (Bapuji Institute of Engineering and Technology), Anirudh R and Aman Fayazahmed Soudagar (BNM Institute of Technology). Anirudh R implemented, ran and analysed the experiments in this repository; the `*-Aman` notebooks are Aman Fayazahmed Soudagar's.
