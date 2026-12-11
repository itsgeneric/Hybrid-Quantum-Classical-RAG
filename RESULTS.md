# Results

Every number below comes from a real run and can be regenerated with the scripts in `analysis/`. Each result states what it does and does not show. Results are reported whether or not they favour the quantum approach.

## 1. Classical baselines on the synthetic ambiguity set

**Data.** `data/ambiguity_dataset_N1200.json`: 1,200 generated sentences, 200 in each of six classes (garden path, reduced relative clause, instrumental fronting, agent-patient inversion, SEIP, lexical echo). Each sentence comes with a question, the labelled answer and a distractor. The sentences were generated in July 2026 and filtered so that each one would trip up a classical method. Their labels follow the sentence's syntax even where the reading is implausible (e.g. *"The sliced bread cut the serrated bread knife"*: the subject is the bread).

**Baselines** (code copied verbatim from the 2026 runs in `analysis/baseline_parsers.py`):

- **spaCy heuristic.** Counts how many lemmas of the sentence's subject, root, object and prepositional-object tokens appear in each candidate answer. Ties go to the labelled answer. This is a word-overlap rule, not an evaluation of spaCy's parser.
- **bge-reranker-v2-m3.** Scores the *question* against each candidate answer and picks the higher score. **It is never shown the sentence**, so it cannot use the sentence's syntax.

**Re-run on the original, unedited items** (`analysis/reproduce_classical_baselines.py`, December 2026):

| Class (n = 200 each) | spaCy heuristic | BGE reranker | spaCy heuristic, question only |
|---|---|---|---|
| Agent-patient inversion | 64.0% | 53.5% | 91.5% |
| Reduced relative clause | 62.5% | 27.5% | 99.0% |
| SEIP | 46.0% | 18.5% | 78.5% |
| Garden path | 1.5% | 13.5% | 8.0% |
| Instrumental fronting | 3.5% | 5.5% | 5.5% |
| Lexical echo | 0.5% | 3.0% | 2.5% |
| **All 1,200** | **29.7%** | **20.3%** | **47.5%** |

![Classical baselines by class](figures/classical_baselines_by_class.png)

**What this shows**

- **Both baselines fall far below chance (50%) on three classes.** They reliably pick the distractor, which is what the dataset was built to make them do.
- **The heuristic does better *without* the sentence (47.5%) than with it (29.7%).** The sentences were written so that their main words overlap the distractor. In other words, the set tests resistance to surface word overlap, and it says little about syntactic disambiguation in general.
- **The 2026 run logs agree.** On the 831 rows that `smooth_syntactic_gradients` had not rewritten, they give spaCy 31.1% and BGE 20.1% (`data/original_runs/`). The reported 49.75% / 44.67% included 369 rewritten rows, on which BGE scored 100%.

### Added after peer review: a dependency-parse selector, an echo detector and McNemar tests

`analysis/parser_and_echo_baselines.py`; output in `results/parser_and_echo_baselines.txt`.

- **Dependency-parse selector.** Reads spaCy's parse directly, with no word overlap. The dataset's four question templates map by hand to a relation: the root verb; the root's subject; or the candidate closest to the question's verb in the tree. If neither or both candidates qualify, the item is a tie and is scored 0.5.
- **Echo detector.** A classical repetition rule that rejects the candidate repeating a content word of the question.

| Class | Parse selector (ties) | Echo detector (ties) | spaCy heuristic | BGE reranker |
|---|---|---|---|---|
| Agent-patient inversion | 99.5% (2) | 50.0% (200) | 64.0% | 53.5% |
| SEIP | 90.5% (32) | 65.0% (138) | 46.0% | 18.5% |
| Lexical echo | 83.2% (59) | 99.8% (1) | 0.5% | 3.0% |
| Garden path | 60.0% (160) | 50.0% (196) | 1.5% | 13.5% |
| Instrumental fronting | 51.0% (194) | 96.8% (1) | 3.5% | 5.5% |
| Reduced relative clause | 47.0% (16) | 50.0% (200) | 62.5% | 27.5% |
| **All** | **71.9%** (463) | **68.6%** (736) | **29.7%** | **20.3%** |

When it commits to an answer, the parse selector is right in 85.6% of cases (631 right, 106 wrong). Its ties come from parses that put both candidates in the same relation, or that misparse the garden-path sentences.

**McNemar exact tests** on the paired outcomes (all 1,200 items; ties excluded; n10 = first right and second wrong):

| Comparison | n10 | n01 | p |
|---|---|---|---|
| parse selector vs spaCy heuristic | 335 | 25 | 2.0e-70 |
| parse selector vs BGE | 470 | 32 | 6.0e-101 |
| echo detector vs BGE | 442 | 9 | 6.9e-118 |
| spaCy heuristic vs BGE | 221 | 108 | 4.5e-10 |

**What this adds.** Structure-aware classical methods solve much of the set. Reading the dependency parse directly nearly solves agent-patient inversion and SEIP, and a repetition rule solves lexical echo and instrumental fronting. The low scores in the table above are therefore limits of the two original baselines, not of classical computation. The reduced-relative-clause and garden-path classes remain hard for spaCy's small English model.

**Limits.** Synthetic, filtered data; the selector's question-to-relation mapping is hand-written for four templates; no LLM baseline; no quantum model was compared fairly (§3).

## 2. Held-out comparison: thematic correlator (2025)

`experiments/02_thematic_correlator/`. Documents from the project's news corpus were labelled "link" (50) or "co-occurrence" (27) and split 53 train / 24 test.

| Model | Test accuracy | Class-0 recall |
|---|---|---|
| Classical: SGD logistic regression, engineered features | 70.83% | 0.12 |
| Quantum: VQC (ZZFeatureMap + RealAmplitudes) on ibm_brisbane | 62.50% | 0.00 |

The VQC predicted only the majority class. The majority-class rate is about 67%, so neither model learned much, and **the classical model scored slightly higher.** This is the only held-out quantum-vs-classical comparison in the project.

## 3. The CZ gates do not affect the output: exactly, and on hardware

All 2025–2026 QRAG circuits apply Ry rotations, then a CZ gate on each dependency edge, then a Z-basis measurement (of every qubit, or of an ancilla via CNOTs). CZ is diagonal in the Z basis, so it can change only phases, never a measured probability.

- **Exact check** (`analysis/cz_readout_check.py`, statevector, random angles, all 1,200 sentences, 7,675 CZ edges): the largest change any CZ layer makes to a measured probability is **0.00** in both designs. Control: add one Ry layer after the CZ gates, and the CZ layer changes probabilities by up to **0.73**.
- **Hardware** (`experiments/03_hardware_engineering/qrag_ablations1.ipynb`, ibm_fez, 150 circuits, TREX on): removing CZ left **the outcome sign unchanged on 150/150 circuits**. Mean |⟨Z⟩| was 0.979 with CZ, 0.994 with Ry only, and 0.994 with depth-matched identity gates.

![CZ ablation](figures/cz_ablation_hardware.png)

**What this shows.** In this circuit design, entanglement plays no part in the result. This is why the earlier quantum accuracy figures were withdrawn (WITHDRAWN.md), and it fixes what a corrected design must change.

## 4. Hardware engineering on ibm_fez (IBM Heron r2, 156 qubits)

These measure signal strength (|⟨Z⟩|), not parsing correctness. Recomputed by `analysis/hardware_results.py`; the full output is in `results/hardware_results.txt`.

**TREX readout mitigation** (resilience level 0 vs 1):

| Run | Circuits | Mean \|⟨Z⟩\| raw → TREX | Improved |
|---|---|---|---|
| B: locally trained parameters | 150 | 0.961 → 0.987 | 147 |
| A: random parameters | 150 | 0.617 → 0.641 | 115 |
| C: random parameters | 12 | 0.425 → 0.446 | 9 |

Values were clipped to [-1, 1] after mitigation, because TREX can overshoot.

![TREX](figures/trex_raw_vs_mitigated.png)

**Zero-noise extrapolation** by gate folding (resilience level 0, 150 circuits): mean |⟨Z⟩| was 0.959 at 1×, 0.941 at 3× and 0.925 at 5× noise, extrapolating to 0.967 at zero noise. The decay is monotone on 122 of 150 circuits.

![ZNE](figures/zne_decay.png)

**Batching on disjoint qubit regions** (job `d7iakpk93s0c738tpcp0`): five circuits of 3–6 qubits were placed on physical qubits [0–2], [14–19], [27–31], [41–46] and [53–58] and sent as one job. IBM recorded a 129.12 s queue wait plus 4.00 s of QPU time, i.e. **26.6 s per circuit**. The circuits ran one after another inside the job, not simultaneously. A single-circuit job was not timed, so the comparison with sending circuits one at a time assumes each job would wait a similar time in the queue.

## 5. 2025 notebooks on hand-made sentences

`experiments/01_spacy_heuristic_and_per_sentence_circuits/` (ibm_brisbane).

- **spaCy rule heuristic** on author-labelled PP-attachment and garden-path sentences: 40% (5 sentences), 44% (25 sentences). Some of the labels are debatable.
- **Per-sentence circuits** trained on each sentence's own label and then run on that same sentence reproduced the label 60–100% of the time across runs of 5–25 sentences. This is memorisation: it measures how reliably hardware plus optimiser reach a target bit, not disambiguation.

## 6. Learning notebooks

`experiments/00_learning/`:

- **First Qiskit circuits** (`helloqiskit`).
- **An 8-document VQC** (`helloqml`). It reaches 100%, but its feature encodes the label.
- **Aman Fayazahmed Soudagar's VQC vs logistic-regression trials** on 4–12 synthetic samples.

These are kept as a record of how the project began. None is a research result.
