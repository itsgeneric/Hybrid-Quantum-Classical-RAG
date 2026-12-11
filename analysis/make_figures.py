"""Draw the figures in figures/ from the measured data only.

Usage: python analysis/make_figures.py   (run reproduce_classical_baselines.py first)
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
H, F = ROOT / "data" / "hardware", ROOT / "figures"
S1, S2, S3, INK, INK2, GRID = "#257de0", "#f47230", "#00b894", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8, "axes.axisbelow": True})

def save(fig, name):
    fig.tight_layout(); fig.savefig(F / name, dpi=200); plt.close(fig); print("saved", name)

# 1. Classical baselines per class (original, unedited dataset)
d = pd.read_csv(ROOT / "results" / "classical_baselines_N1200_rerun.csv")
g = d.groupby("class")[["spacy_correct", "bge_correct"]].mean().mul(100)
pe = ROOT / "results" / "parser_and_echo_baselines_N1200.csv"
series = [("bge_correct", S2, "bge-reranker-v2-m3 (question vs answer only)"),
          ("spacy_correct", S1, "spaCy word-overlap heuristic")]
if pe.exists():
    g["parser"] = pd.read_csv(pe).groupby("class")["parser"].mean().mul(100)
    series.append(("parser", S3, "dependency-parse selector (ties = 0.5)"))
g = g.sort_values("bge_correct")
y = np.arange(len(g)); k = len(series); h = 0.8 / k
fig, ax = plt.subplots(figsize=(6.6, 5.0))
for j, (col, colr, lab) in enumerate(series):
    off = (j - (k - 1) / 2) * h
    ax.barh(y + off, g[col], h - 0.02, color=colr, label=lab)
    for yi, v in enumerate(g[col]):
        ax.text(v + 1, yi + off, f"{v:.1f}%" if (v < 10 or v > 99) else f"{v:.0f}%", va="center", fontsize=7.5, color=INK)
ax.axvline(50, color=INK2, lw=1, ls=(0, (3, 3))); ax.text(50.5, len(g) - 0.45, "chance (2 candidates)", fontsize=8, color=INK2)
ax.set_yticks(y, g.index); ax.set_xlim(0, 108); ax.set_xlabel("Picked the labelled answer (%)")
ax.set_title("Classical baselines, synthetic ambiguity set\n(N = 1200, 200 per class, original unedited items)", fontsize=10, loc="left")
h_, l_ = ax.get_legend_handles_labels()
ax.legend(h_[::-1], l_[::-1], loc="upper left", bbox_to_anchor=(-0.02, -0.13), fontsize=7.5, frameon=False, ncol=1); ax.grid(axis="y", visible=False)
save(fig, "classical_baselines_by_class.png")

# 2. CZ-removal ablation on hardware
a = pd.read_csv(H / "IEEE_TQE_Ablation1_N150_FINAL_1776688840.csv")
fig, ax = plt.subplots(figsize=(4.2, 4.0))
ax.plot([-1, 1], [-1, 1], color=INK2, lw=1, ls=(0, (3, 3)))
ax.scatter(a["Control E(θ)"], a["Ablated E(θ)"], s=26, color=S1, edgecolor="white", linewidth=0.8)
ax.set_xlim(-1.08, 1.08); ax.set_ylim(-1.08, 1.08)
ax.set_xlabel("⟨Z⟩ with CZ gates"); ax.set_ylabel("⟨Z⟩ with CZ gates removed")
ax.set_title("CZ removal on ibm_fez, 150 circuits:\nsame outcome sign on 150/150", fontsize=10, loc="left")
save(fig, "cz_ablation_hardware.png")

# 3. TREX: raw vs mitigated |<Z>| (run B)
t = pd.read_csv(H / "IEEE_TQE_Final_Telemetry_N150_1776681896_FIXED.csv")
raw, mit = t["Unmitigated E(θ)"].abs(), t["Mitigated E(θ) (TREX)"].abs()
fig, ax = plt.subplots(figsize=(4.2, 4.0))
lo = min(raw.min(), mit.min()) - 0.01
ax.plot([lo, 1.005], [lo, 1.005], color=INK2, lw=1, ls=(0, (3, 3)))
ax.scatter(raw, mit, s=26, color=S1, edgecolor="white", linewidth=0.8)
ax.set_xlim(lo, 1.005); ax.set_ylim(lo, 1.005)
ax.set_xlabel("|⟨Z⟩| without mitigation"); ax.set_ylabel("|⟨Z⟩| with TREX (clipped to 1)")
ax.set_title(f"TREX on ibm_fez, 150 circuits: mean {raw.mean():.3f} → {mit.mean():.3f}", fontsize=10, loc="left")
save(fig, "trex_raw_vs_mitigated.png")

# 4. ZNE: mean |<Z>| vs noise scale
z = pd.read_csv(H / "IEEE_TQE_Ablation2_ZNE_RECOVERED_1776696575.csv")
cols = [c for c in z.columns if "Noise" in c]
xs = [1, 3, 5]; ms = [z[c].abs().mean() for c in cols[:3]]; z0 = z[cols[3]].abs().mean()
fig, ax = plt.subplots(figsize=(4.6, 3.4))
ax.plot(xs, ms, color=S1, lw=2, marker="o", ms=8, markeredgecolor="white", markeredgewidth=2, label="measured")
ax.plot([0, 1], [z0, ms[0]], color=S1, lw=2, ls=(0, (3, 3)))
ax.plot([0], [z0], marker="o", ms=8, color="white", markeredgecolor=S1, markeredgewidth=2, label="extrapolated")
for x, m in zip([0] + xs, [z0] + ms):
    ax.text(x + 0.15, m - 0.0012, f"{m:.3f}", fontsize=8, color=INK)
ax.set_xticks([0, 1, 3, 5], ["0×", "1×", "3×", "5×"]); ax.set_xlabel("Noise scale (gate folding)")
ax.set_ylabel("mean |⟨Z⟩|, 150 circuits"); ax.set_ylim(0.92, 0.972); ax.legend(frameon=False, fontsize=8)
ax.set_title("Zero-noise extrapolation on ibm_fez", fontsize=10, loc="left")
save(fig, "zne_decay.png")
