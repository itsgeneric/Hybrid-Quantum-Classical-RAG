# Withdrawn material

This branch (`qrag`) keeps only experiments whose numbers come from real runs, whether or not those numbers were favourable. Everything listed below was left out. The originals stay unchanged in the repository history on the `main` branch (commit `ec9034f`), so the record is complete and checkable.

An audit of the full pipeline in December 2026 found three problems that affect every quantum-accuracy figure produced in 2025–2026.

1. **The entangling gates could not affect the readout.** The circuits apply Ry rotations, then CZ gates on dependency edges, then a Z-basis readout (directly, or through CNOTs into an ancilla). CZ is diagonal in that basis, so it changes only phases and never a measured probability. `analysis/cz_readout_check.py` confirms this exactly on all 1,200 dataset sentences: the difference is 0.00. The hardware CZ-removal ablation agrees: 150 of 150 outcome signs were unchanged.
2. **The quantum "parser" never saw the candidate answers.** Each sentence's circuit was optimised so that outcome 0 became likely, and outcome 0 was then counted as "picked the correct reading". Quantum accuracy therefore measured how often the optimiser converged, not disambiguation. Swapping the correct and wrong answers would not have changed it. (In the N = 1200 log, quantum "accuracy" was 80.4% on unedited items and 78.3% on items whose answers had been rewritten.)
3. **Earlier versions fitted each circuit to the label of the sentence it was then tested on.** That is memorisation, with no held-out test.

## Notebooks not included

| Notebook (main branch) | What it reported | Why it is withdrawn |
|---|---|---|
| `grover_search_algorithm.ipynb` | "Engine Test": 8×–190× speedup, 96.7% accuracy | Classical timings include `time.sleep` delays; quantum timing is `sleep(random.uniform(...))`; the factors come from a classical lookup; accuracy is `random.uniform(0.95, 0.99)`. |
| `qrag.ipynb`, `qrag2.ipynb`, `qrag3.ipynb` | N = 15: QRAG 93.3% vs classical 40% | All 15 labels are 1, so a constant predictor scores 100%. The quantum circuits were fitted to the test labels (problem 3). The classical parser has hard-coded fallbacks that return the wrong label for four sentences. |
| `qrag_attempt.ipynb` | Early version of the above | Same design. |
| `qrag_150_setup*.ipynb`, `qrag_150_on_simulator*.ipynb` | N = 150: QRAG 77.33% vs spaCy 55.33% vs BGE 54.00% | Problems 1 and 2. From version 2 on, `smooth_syntactic_gradients` also rewrote every third item to change the classical scores. |
| `qrag_1200_on_simulator*.ipynb` | N = 1200: QRAG 79.75% vs spaCy 49.75% vs BGE 44.67% | Problems 1 and 2, plus the same rewriting (369 rows). Ran on a noiseless local simulator. Its classical-baseline columns are kept in `data/original_runs/`, its baseline code in `analysis/baseline_parsers.py`, and the baselines were re-run on the unedited data (see RESULTS.md). |
| `qrag_assets3.ipynb`, `qrag_assets4.ipynb` | Accuracy tables, forest plots, Cohen's h, Wilcoxon | Built on the invalid quantum-accuracy column. `qrag_assets4` chose cut-offs to hit 74.00% / 76.67%. |
| `qrag_ablations3.ipynb` | Ablation accuracy table (76.67% → 38.20% / 34.66%) | Not supported by the hardware ablation data (no outcome changed). |
| `modifications_pt2.ipynb` | Routing-controller ROC curve, confusion matrix | Distributions were generated to hit set values ("force the distributions to yield exactly"). |
| `qrag_visual1.ipynb` | Figures for the manuscript | Plots hard-coded values from the withdrawn tables. |

## Cells removed from kept notebooks

Each trimmed notebook starts with a note listing exactly what was removed. Summary:

| Notebook | Removed | Reason |
|---|---|---|
| `qrag_assets1` | cells 0–2, 9 | Tables on the invalid quantum column; cut-offs set to match 74.00% / 76.67%. |
| `qrag_assets2` | cell 0 | Latency matrix, topology map and QEM logs generated from `np.random`. |
| `qrag_ablations1` | cell 3 | Plot scaled to the claimed 76.67%. |
| `qrag_ablations2` | cell 4 | Hand-typed "ZNE accuracy" values (78.50 / 74.00 / 62.00 / 51.00). |
| `Ablations_QRAG` | cells 0–2 | Arms of the "entanglement" comparison used different random parameters; per-sentence label fitting; a plot built from `np.random` "boost" values. |

## Data files not included

`qrag_telemetry_N150_run_*.csv` and `qrag_telemetry_N1200.csv` (only their classical columns are kept, in `data/original_runs/`); `qrag_QEM_logs_N1200.csv`, `Table_Accuracy_Delta_N150.csv`, `qem_accuracy_delta_table.csv` (thresholded accuracies); `qpu_latency_scaling_matrix.csv`, `disjoint_topology_maps_ibm_brisbane.csv` (generated, never run); `hardware_amortization_matrix_*.csv` (batch sizes 10–50 are projections from one 5-circuit job); `qrag_hardware_telemetry_balanced.csv`, `qrag_hardware_telemetry_honest_new2.csv` (hand-picked subsets); `qrag_viola_telemetry.csv` (empty).

## Figures not included

Every figure in `Quantum Research/Graphs/` was drawn from the withdrawn tables, from generated data, or from hand-typed values. The exception is the circuit schematic, kept as `figures/circuit_schematic_original.png`. The figures in `figures/` were redrawn from the measured data by `analysis/make_figures.py`.

## Manuscript

*Resolving the Linearity Trap in Agentic RAG* (2026) reported the withdrawn figures (76.67% Top-1 accuracy, the 38.20% ablation collapse, Cohen's h and Wilcoxon statistics, "up to 12 concurrent circuits"). It was not accepted. It is being rewritten around the results in RESULTS.md.
