#!/usr/bin/env python3
"""
plot_results.py  —  Generate all figures for Project-navneets099.tex
Run: python3 plot_results.py
Requires: pandas matplotlib numpy
Output: figs/ directory with all PNGs
"""

import os, sys, re
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec

os.makedirs("figs", exist_ok=True)

# ── Colour palette (colour-blind safe) ────────────────────────────────────────
C_STRIDE  = "#2166ac"   # blue
C_TAGGED  = "#1a9641"   # green
C_SPP     = "#d6604d"   # red-orange

PREF_COLORS = {"stride": C_STRIDE, "tagged": C_TAGGED, "spp": C_SPP}
PREF_LABELS = {"stride": "Stride", "tagged": "Tagged", "spp": "SPP"}

FONT = "DejaVu Sans"
plt.rcParams.update({
    "font.family":       FONT,
    "axes.spines.top":   False,
    "axes.spines.right": False,
    "axes.grid":         True,
    "axes.grid.axis":    "y",
    "grid.alpha":        0.35,
    "grid.linestyle":    "--",
    "axes.titlesize":    13,
    "axes.labelsize":    11,
    "xtick.labelsize":   9,
    "ytick.labelsize":   9,
    "legend.fontsize":   9,
    "figure.dpi":        150,
})

# ── Load data ──────────────────────────────────────────────────────────────────
try:
    df = pd.read_csv("prefetch_summary.csv")
except FileNotFoundError:
    sys.exit("ERROR: prefetch_summary.csv not found. Run parse_prefetch_stats.py first.")

num_cols = [c for c in df.columns if c not in ("run_dir", "workload", "prefetcher")]
df[num_cols] = df[num_cols].apply(pd.to_numeric, errors="coerce")

# ── Size parsing: treat N=512/1024/2048/4096 as same base kernel ───────────────
def split_workload_size(wl):
    wl = str(wl)
    m = re.match(r"^(.*)_(1024|2048|4096)$", wl)
    if m:
        return m.group(1), int(m.group(2))
    return wl, 512

tmp = df["workload"].apply(split_workload_size)
df["base_workload"] = tmp.apply(lambda x: x[0])
df["N"]             = tmp.apply(lambda x: x[1])

# Size-filtered subsets
df_512      = df[df["N"] == 512].copy()
df_pf_512   = df_512[df_512["prefetcher"] != "none"].copy()
df_none_512 = df_512[df_512["prefetcher"] == "none"].copy()

df_pf   = df[df["prefetcher"] != "none"].copy()
df_none = df[df["prefetcher"] == "none"].copy()

PREFS = ["stride", "tagged", "spp"]

# ── Workload display labels ────────────────────────────────────────────────────
WL_LABELS = {
    "densemv":            "DenseMV",
    "matmul":             "MatMul",
    "spmv":               "SpMV",
    "ternary_naive":      "Tern-Naive",
    "ternary_lut":        "Tern-LUT",
    "ternary_lut_tiled":  "Tern-Tiled",
    "ternary_true_lut":   "Tern-TrueLUT",
}

BASE_WL_LABELS = {
    "densemv":            "DenseMV",
    "matmul":             "MatMul",
    "spmv":               "SpMV",
    "ternary_naive":      "Tern-Naive",
    "ternary_lut":        "Tern-LUT",
    "ternary_lut_tiled":  "Tern-Tiled",
    "ternary_true_lut":   "Tern-TrueLUT",
}

# ── Lookup helpers ─────────────────────────────────────────────────────────────
def get_val(base_wl, N, pref, col):
    row = df[(df["base_workload"] == base_wl) &
             (df["N"] == N) &
             (df["prefetcher"] == pref)]
    return float(row[col].iloc[0]) if len(row) else np.nan

def get_l2_reduction(base_wl, N, pref):
    base = df[(df["base_workload"] == base_wl) &
              (df["N"] == N) &
              (df["prefetcher"] == "none")]
    row  = df[(df["base_workload"] == base_wl) &
              (df["N"] == N) &
              (df["prefetcher"] == pref)]
    if len(base) and len(row):
        b = float(base["system.l2cache.demandMisses::total"].iloc[0])
        r = float(row["system.l2cache.demandMisses::total"].iloc[0])
        if b != 0:
            return (1.0 - r / b) * 100.0
    return np.nan

# ══════════════════════════════════════════════════════════════════════════════
# Fig 1 – Speedup (N=512)
# ══════════════════════════════════════════════════════════════════════════════
wls_512 = ["densemv", "matmul", "spmv", "ternary_naive", "ternary_lut",
           "ternary_lut_tiled", "ternary_true_lut"]

fig, ax = plt.subplots(figsize=(10, 4.5))
n_wl = len(wls_512)
x    = np.arange(n_wl)
w    = 0.25

for i, pref in enumerate(PREFS):
    vals = []
    for wl in wls_512:
        row = df_pf_512[(df_pf_512["workload"] == wl) & (df_pf_512["prefetcher"] == pref)]
        vals.append(float(row["speedup_vs_none"].iloc[0]) if len(row) else np.nan)
    ax.bar(x + (i-1)*w, vals, w, label=PREF_LABELS[pref],
           color=PREF_COLORS[pref], alpha=0.88, zorder=3)

ax.axhline(1.0, color="black", lw=0.9, ls="--", zorder=4)
ax.set_xticks(x)
ax.set_xticklabels([WL_LABELS.get(wl, wl) for wl in wls_512])
ax.set_ylabel("Speedup vs. no-prefetch")
ax.set_title("Speedup vs. No-Prefetch Baseline  (N=512)")
ax.legend(loc="upper right", framealpha=0.9)
ax.set_ylim(0.95, 1.32)
fig.tight_layout()
fig.savefig("figs/fig1_speedup.png", bbox_inches="tight")
plt.close()
print("Saved figs/fig1_speedup.png")

# ══════════════════════════════════════════════════════════════════════════════
# Fig 2 – Prefetch Accuracy (N=512)
# ══════════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(10, 4.5))
for i, pref in enumerate(PREFS):
    vals = []
    for wl in wls_512:
        row = df_pf_512[(df_pf_512["workload"] == wl) & (df_pf_512["prefetcher"] == pref)]
        v = float(row["system.l2cache.prefetcher.accuracy"].iloc[0]) if len(row) else np.nan
        vals.append(v * 100 if not np.isnan(v) else np.nan)
    ax.bar(x + (i-1)*w, vals, w, label=PREF_LABELS[pref],
           color=PREF_COLORS[pref], alpha=0.88, zorder=3)

ax.set_xticks(x)
ax.set_xticklabels([WL_LABELS.get(wl, wl) for wl in wls_512])
ax.set_ylabel("Prefetch Accuracy  (pfUseful / pfIssued) [%]")
ax.set_title("Prefetch Accuracy by Workload and Prefetcher  (N=512)")
ax.legend(loc="upper right", framealpha=0.9)
ax.set_ylim(0, 60)
fig.tight_layout()
fig.savefig("figs/fig2_accuracy.png", bbox_inches="tight")
plt.close()
print("Saved figs/fig2_accuracy.png")

# ══════════════════════════════════════════════════════════════════════════════
# Fig 3 – Prefetch Coverage (N=512)
# ══════════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(10, 4.5))
for i, pref in enumerate(PREFS):
    vals = []
    for wl in wls_512:
        row = df_pf_512[(df_pf_512["workload"] == wl) & (df_pf_512["prefetcher"] == pref)]
        v = float(row["system.l2cache.prefetcher.coverage"].iloc[0]) if len(row) else np.nan
        vals.append(v * 100 if not np.isnan(v) else np.nan)
    ax.bar(x + (i-1)*w, vals, w, label=PREF_LABELS[pref],
           color=PREF_COLORS[pref], alpha=0.88, zorder=3)

ax.set_xticks(x)
ax.set_xticklabels([WL_LABELS.get(wl, wl) for wl in wls_512])
ax.set_ylabel("Prefetch Coverage  [%]")
ax.set_title("Prefetch Coverage by Workload and Prefetcher  (N=512)")
ax.legend(loc="lower right", framealpha=0.9)
ax.set_ylim(0, 110)
fig.tight_layout()
fig.savefig("figs/fig3_coverage.png", bbox_inches="tight")
plt.close()
print("Saved figs/fig3_coverage.png")

# ══════════════════════════════════════════════════════════════════════════════
# Fig 4 – Late Prefetch Rate (N=512)
# ══════════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(10, 4.5))
for i, pref in enumerate(PREFS):
    vals = []
    for wl in wls_512:
        row = df_pf_512[(df_pf_512["workload"] == wl) & (df_pf_512["prefetcher"] == pref)]
        if len(row):
            issued = float(row["system.l2cache.prefetcher.pfIssued"].iloc[0])
            late   = float(row["system.l2cache.prefetcher.pfLate"].iloc[0])
            vals.append((late / issued * 100) if issued > 0 else np.nan)
        else:
            vals.append(np.nan)
    ax.bar(x + (i-1)*w, vals, w, label=PREF_LABELS[pref],
           color=PREF_COLORS[pref], alpha=0.88, zorder=3)

ax.set_xticks(x)
ax.set_xticklabels([WL_LABELS.get(wl, wl) for wl in wls_512])
ax.set_ylabel("Late Prefetch Rate  (pfLate / pfIssued) [%]")
ax.set_title("Late Prefetch Rate by Workload and Prefetcher  (N=512)")
ax.legend(loc="upper right", framealpha=0.9)
ax.set_ylim(0, 100)
fig.tight_layout()
fig.savefig("figs/fig4_late.png", bbox_inches="tight")
plt.close()
print("Saved figs/fig4_late.png")

# ══════════════════════════════════════════════════════════════════════════════
# Fig 5 – L2 Miss Reduction (N=512)
# ══════════════════════════════════════════════════════════════════════════════
df_none_l2 = df_none_512[df_none_512["workload"].isin(wls_512)][
    ["workload", "system.l2cache.demandMisses::total"]].copy()
df_none_l2.columns = ["workload", "base_l2"]

fig, ax = plt.subplots(figsize=(10, 4.5))
for i, pref in enumerate(PREFS):
    vals = []
    for wl in wls_512:
        row  = df_pf_512[(df_pf_512["workload"] == wl) & (df_pf_512["prefetcher"] == pref)]
        base = df_none_l2[df_none_l2["workload"] == wl]["base_l2"]
        if len(row) and len(base):
            reduction = (1 - float(row["system.l2cache.demandMisses::total"].iloc[0])
                         / float(base.iloc[0])) * 100
            vals.append(reduction)
        else:
            vals.append(np.nan)
    ax.bar(x + (i-1)*w, vals, w, label=PREF_LABELS[pref],
           color=PREF_COLORS[pref], alpha=0.88, zorder=3)

ax.set_xticks(x)
ax.set_xticklabels([WL_LABELS.get(wl, wl) for wl in wls_512])
ax.set_ylabel("L2 Demand Miss Reduction  [%]")
ax.set_title("L2 Miss Reduction vs. No-Prefetch Baseline  (N=512)")
ax.legend(loc="upper right", framealpha=0.9)
ax.set_ylim(0, 105)
fig.tight_layout()
fig.savefig("figs/fig5_l2miss.png", bbox_inches="tight")
plt.close()
print("Saved figs/fig5_l2miss.png")

# ══════════════════════════════════════════════════════════════════════════════
# Fig 6 – Ternary Speedup Scaling: N = 512 / 1024 / 2048 / 4096
# ══════════════════════════════════════════════════════════════════════════════
ternary_bases = ["ternary_naive", "ternary_lut", "ternary_lut_tiled", "ternary_true_lut"]
sizes = [512, 1024, 2048, 4096]

fig, axes = plt.subplots(2, 2, figsize=(12, 8), sharex=True)
axes = axes.flatten()
fig.suptitle("Ternary Kernel Speedup Scaling Across Problem Size", fontsize=14)

for ax, base_wl in zip(axes, ternary_bases):
    for pref in PREFS:
        vals = [get_val(base_wl, N, pref, "speedup_vs_none") for N in sizes]
        ax.plot(sizes, vals, marker="o", markersize=5, linewidth=2,
                color=PREF_COLORS[pref], label=PREF_LABELS[pref])
    ax.axhline(1.0, color="black", lw=0.8, ls="--")
    ax.set_title(BASE_WL_LABELS[base_wl], fontsize=11)
    ax.set_xlabel("Problem Size N")
    ax.set_ylabel("Speedup")
    ax.set_xticks(sizes)
    ax.tick_params(axis='x', which='both', labelbottom=True)

# Global y-range: find actual min/max across all lines
all_vals = [get_val(bwl, N, p, "speedup_vs_none")
            for bwl in ternary_bases for N in sizes for p in PREFS]
all_vals = [v for v in all_vals if not np.isnan(v)]
ymin = min(0.97, min(all_vals) - 0.01)
ymax = max(1.02, max(all_vals) + 0.01)
for ax in axes:
    ax.set_ylim(ymin, ymax)

handles = [mpatches.Patch(color=PREF_COLORS[p], label=PREF_LABELS[p]) for p in PREFS]
fig.legend(handles=handles, loc="lower center", ncol=3, bbox_to_anchor=(0.5, 0.01))
fig.tight_layout(rect=[0, 0.06, 1, 0.96])
fig.savefig("figs/fig6_scaling_speedup.png", bbox_inches="tight")
plt.close()
print("Saved figs/fig6_scaling_speedup.png")

# ══════════════════════════════════════════════════════════════════════════════
# Fig 7 – Ternary L2 Miss Reduction Scaling: N = 512 / 1024 / 2048 / 4096
# ══════════════════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(2, 2, figsize=(12, 8), sharex=True)
axes = axes.flatten()
fig.suptitle("Ternary Kernel L2 Miss Reduction Scaling Across Problem Size", fontsize=14)

for ax, base_wl in zip(axes, ternary_bases):
    for pref in PREFS:
        vals = [get_l2_reduction(base_wl, N, pref) for N in sizes]
        ax.plot(sizes, vals, marker="o", markersize=5, linewidth=2,
                color=PREF_COLORS[pref], label=PREF_LABELS[pref])
    ax.set_title(BASE_WL_LABELS[base_wl], fontsize=11)
    ax.set_xlabel("Problem Size N")
    ax.set_ylabel("L2 Miss Reduction [%]")
    ax.set_xticks(sizes)
    ax.tick_params(axis='x', which='both', labelbottom=True)
    ax.set_ylim(0, 105)

handles = [mpatches.Patch(color=PREF_COLORS[p], label=PREF_LABELS[p]) for p in PREFS]
fig.legend(handles=handles, loc="lower center", ncol=3, bbox_to_anchor=(0.5, 0.01))
fig.tight_layout(rect=[0, 0.06, 1, 0.96])
fig.savefig("figs/fig7_scaling_l2miss.png", bbox_inches="tight")
plt.close()
print("Saved figs/fig7_scaling_l2miss.png")

# ══════════════════════════════════════════════════════════════════════════════
# Fig 8 – Prefetch Accuracy Scaling (ternary kernels across N)
# ══════════════════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(2, 2, figsize=(12, 8), sharex=True)
axes = axes.flatten()
fig.suptitle("Prefetch Accuracy Scaling Across Problem Size", fontsize=14)

for ax, base_wl in zip(axes, ternary_bases):
    for pref in PREFS:
        vals = [get_val(base_wl, N, pref, "system.l2cache.prefetcher.accuracy") for N in sizes]
        vals_pct = [v * 100 if not np.isnan(v) else np.nan for v in vals]
        ax.plot(sizes, vals_pct, marker="o", markersize=5, linewidth=2,
                color=PREF_COLORS[pref], label=PREF_LABELS[pref])
    ax.set_title(BASE_WL_LABELS[base_wl], fontsize=11)
    ax.set_xlabel("Problem Size N")
    ax.set_ylabel("Accuracy [%]")
    ax.set_xticks(sizes)
    ax.tick_params(axis='x', which='both', labelbottom=True)
    ax.set_ylim(0, 60)

handles = [mpatches.Patch(color=PREF_COLORS[p], label=PREF_LABELS[p]) for p in PREFS]
fig.legend(handles=handles, loc="lower center", ncol=3, bbox_to_anchor=(0.5, 0.01))
fig.tight_layout(rect=[0, 0.06, 1, 0.96])
fig.savefig("figs/fig8_scaling_accuracy.png", bbox_inches="tight")
plt.close()
print("Saved figs/fig8_scaling_accuracy.png")

# ══════════════════════════════════════════════════════════════════════════════
# Fig 9 – Cache Hierarchy Diagram
# ══════════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(5, 6))
ax.set_xlim(0, 10)
ax.set_ylim(0, 12)
ax.axis("off")

def draw_box(ax, x, y, w, h, label, sublabel="", color="#d0e4f7", fontsize=10):
    rect = mpatches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.15",
                                   linewidth=1.2, edgecolor="#444", facecolor=color)
    ax.add_patch(rect)
    ax.text(x+w/2, y+h/2+(0.15 if sublabel else 0), label,
            ha="center", va="center", fontsize=fontsize, fontweight="bold")
    if sublabel:
        ax.text(x+w/2, y+h/2-0.3, sublabel,
                ha="center", va="center", fontsize=8, color="#555")

def draw_arrow(ax, x, y1, y2):
    ax.annotate("", xy=(x, y2), xytext=(x, y1),
                arrowprops=dict(arrowstyle="<->", color="#444", lw=1.2))

draw_box(ax, 2.0, 10.2, 6, 1.2, "CPU  (TimingSimpleCPU @ 2 GHz)", color="#fff2cc", fontsize=9)
draw_box(ax, 1.5, 8.4,  3, 1.3, "L1-I Cache", "32 KB · 8-way · 2-cycle", color="#cfe2f3")
draw_box(ax, 5.5, 8.4,  3, 1.3, "L1-D Cache", "32 KB · 8-way · 2-cycle", color="#cfe2f3")
ax.annotate("", xy=(3.0,  9.9), xytext=(3.0,  9.7),
            arrowprops=dict(arrowstyle="<->", color="#444", lw=1.2))
ax.annotate("", xy=(7.0,  9.9), xytext=(7.0,  9.7),
            arrowprops=dict(arrowstyle="<->", color="#444", lw=1.2))
draw_box(ax, 2.5, 6.4,  5, 1.4, "L2 Cache + Prefetcher", "256 KB · 4-way · 10-cycle", color="#d9ead3")
ax.annotate("", xy=(4.0, 8.4), xytext=(4.0, 7.8),
            arrowprops=dict(arrowstyle="<->", color="#444", lw=1.2))
ax.annotate("", xy=(6.0, 8.4), xytext=(6.0, 7.8),
            arrowprops=dict(arrowstyle="<->", color="#444", lw=1.2))
draw_box(ax, 2.5, 4.4,  5, 1.4, "L3 Cache (shared)", "2 MB · 16-way · 30-cycle", color="#fce5cd")
draw_arrow(ax, 5.0, 6.4, 5.8)
draw_box(ax, 2.5, 2.4,  5, 1.4, "DDR3-1600 DRAM", "8x8 channel · ~100 ns", color="#ead1dc")
draw_arrow(ax, 5.0, 4.4, 4.8)
ax.text(5.0, 1.8, "Memory Hierarchy — gem5 v25.1", ha="center", va="center",
        fontsize=9, style="italic", color="#666")
ax.annotate("Stride / Tagged / SPP\nattached here", xy=(7.5, 7.1), xytext=(8.8, 7.1),
            ha="left", fontsize=8, color="#274e13",
            arrowprops=dict(arrowstyle="->", color="#274e13", lw=1.0))

fig.tight_layout()
fig.savefig("figs/hierarchy.pdf", bbox_inches="tight")
fig.savefig("figs/hierarchy.png", bbox_inches="tight")
plt.close()
print("Saved figs/hierarchy.pdf + .png")

# ══════════════════════════════════════════════════════════════════════════════
print("\nAll figures written to figs/")
print("Files:", sorted(os.listdir("figs")))