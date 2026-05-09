import os, csv
from pathlib import Path

ROOTS = [
    "results_densemv_none", "results_densemv_stride",
    "results_densemv_tagged", "results_densemv_spp",
    "results_matmul_none", "results_matmul_stride",
    "results_matmul_tagged", "results_matmul_spp",
    "results_spmv_none", "results_spmv_stride",
    "results_spmv_tagged", "results_spmv_spp",
    "results_ternary_naive_none", "results_ternary_naive_stride",
    "results_ternary_naive_tagged", "results_ternary_naive_spp",
    "results_ternary_lut_none", "results_ternary_lut_stride",
    "results_ternary_lut_tagged", "results_ternary_lut_spp",
    "results_ternary_lut_tiled_none", "results_ternary_lut_tiled_stride",
    "results_ternary_lut_tiled_tagged", "results_ternary_lut_tiled_spp",
    "results_ternary_true_lut_none", "results_ternary_true_lut_stride",
    "results_ternary_true_lut_tagged", "results_ternary_true_lut_spp",
    "results_ternary_true_lut_4096_none", "results_ternary_true_lut_4096_stride",
    "results_ternary_true_lut_4096_tagged", "results_ternary_true_lut_4096_spp",
    "results_ternary_naive_4096_none", "results_ternary_naive_4096_stride",
    "results_ternary_naive_4096_tagged", "results_ternary_naive_4096_spp",
    "results_ternary_lut_4096_none", "results_ternary_lut_4096_stride",
    "results_ternary_lut_4096_tagged", "results_ternary_lut_4096_spp",
    "results_ternary_lut_tiled_4096_none", "results_ternary_lut_tiled_4096_stride",
    "results_ternary_lut_tiled_4096_tagged", "results_ternary_lut_tiled_4096_spp",
    "results_ternary_naive_1024_none", "results_ternary_naive_1024_stride",
    "results_ternary_naive_1024_tagged", "results_ternary_naive_1024_spp",
    "results_ternary_lut_1024_none", "results_ternary_lut_1024_stride",
    "results_ternary_lut_1024_tagged", "results_ternary_lut_1024_spp",
    "results_ternary_lut_tiled_1024_none", "results_ternary_lut_tiled_1024_stride",
    "results_ternary_lut_tiled_1024_tagged", "results_ternary_lut_tiled_1024_spp",
    "results_ternary_true_lut_1024_none", "results_ternary_true_lut_1024_stride",
    "results_ternary_true_lut_1024_tagged", "results_ternary_true_lut_1024_spp",
    "results_ternary_naive_2048_none", "results_ternary_naive_2048_stride",
    "results_ternary_naive_2048_tagged", "results_ternary_naive_2048_spp",
    "results_ternary_lut_2048_none", "results_ternary_lut_2048_stride",
    "results_ternary_lut_2048_tagged", "results_ternary_lut_2048_spp",
    "results_ternary_lut_tiled_2048_none", "results_ternary_lut_tiled_2048_stride",
    "results_ternary_lut_tiled_2048_tagged", "results_ternary_lut_tiled_2048_spp",
    "results_ternary_true_lut_2048_none", "results_ternary_true_lut_2048_stride",
    "results_ternary_true_lut_2048_tagged", "results_ternary_true_lut_2048_spp",
]

KEYS = [
    "simSeconds", "hostSeconds", "simInsts", "simOps",
    "system.cpu.numCycles", "system.cpu.cpi", "system.cpu.ipc",
    "system.cpu.dcache.demandMisses::total",
    "system.cpu.dcache.demandMissRate::total",
    "system.cpu.dcache.demandAvgMissLatency::total",
    "system.l2cache.demandMisses::total",
    "system.l2cache.demandMissRate::total",
    "system.l2cache.demandAvgMissLatency::total",
    "system.l3cache.demandMisses::total",
    "system.l3cache.demandMissRate::total",
    "system.l3cache.demandAvgMissLatency::total",
    "system.l2cache.prefetcher.pfIssued",
    "system.l2cache.prefetcher.pfUseful",
    "system.l2cache.prefetcher.pfUnused",
    "system.l2cache.prefetcher.accuracy",
    "system.l2cache.prefetcher.coverage",
    "system.l2cache.prefetcher.pfLate",
    "system.l2cache.prefetcher.demandMshrMisses",
]

def parse_stats(path):
    stats = {}
    with open(path, encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("-") or line.startswith("#"):
                continue
            parts = line.split("#", 1)[0].split()
            if len(parts) < 2:
                continue
            k, v = parts[0], parts[1]
            try:
                stats[k] = float(v) if any(c in v.lower() for c in [".", "nan", "inf"]) else int(v)
            except ValueError:
                stats[k] = v
    return stats

def wl_pf(dirname):
    p = os.path.basename(dirname).split("_")
    return "_".join(p[1:-1]), p[-1]

def sf(val, default=""):
    try: return float(val)
    except: return default

rows = []
for root in ROOTS:
    sp = Path(root) / "stats.txt"
    if not sp.exists():
        print(f"Missing: {sp}"); continue
    stats = parse_stats(sp)
    wl, pf = wl_pf(root)
    row = {"run_dir": root, "workload": wl, "prefetcher": pf}
    for k in KEYS:
        row[k] = stats.get(k, "")
    rows.append(row)

bc, bi, bd = {}, {}, {}
for r in rows:
    if r["prefetcher"] == "none":
        wl = r["workload"]
        c, i, d = sf(r.get("system.cpu.numCycles")), sf(r.get("system.cpu.ipc")), sf(r.get("system.cpu.dcache.demandMisses::total"), 0.0)
        if c != "": bc[wl] = c
        if i != "": bi[wl] = i
        bd[wl] = d if d != "" else 0.0

for r in rows:
    wl = r["workload"]
    c, i = sf(r.get("system.cpu.numCycles")), sf(r.get("system.cpu.ipc"))
    r["speedup_vs_none"]  = bc[wl] / c if c != "" and wl in bc and bc[wl] else ""
    r["ipc_gain_vs_none"] = i / bi[wl] if i != "" and wl in bi and bi[wl] else ""
    d = sf(r.get("system.cpu.dcache.demandMisses::total"), 0.0)
    r["dcache_miss_delta"] = (d - bd.get(wl, 0.0)) if d != "" else ""

out = "prefetch_summary.csv"
fields = ["run_dir","workload","prefetcher"] + KEYS + ["speedup_vs_none","ipc_gain_vs_none","dcache_miss_delta"]
with open(out, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader(); w.writerows(rows)

print(f"Wrote {out} with {len(rows)} rows.")
print("Workloads:", sorted(set(r["workload"] for r in rows)))
miss = [wl for wl in set(r["workload"] for r in rows) if wl not in bc]
if miss: print(f"WARNING — no baseline for: {miss}")
