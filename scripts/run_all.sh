#!/bin/bash
# run_all.sh — Run all workload × prefetcher combinations and collect stats
# Usage: bash run_all.sh
#
# Must be run from ~/gem5_workspace (or wherever your gem5/ directory is)
# Assumes benchmarks are compiled and in the current directory.

GEM5="./gem5/build/X86/gem5.opt"
CONFIG="./run_sim.py"

# Workloads (must be compiled first — see compile.sh)
WORKLOADS=("spmv86" "densemv86" "matmul86" "bfs86")

# Prefetcher configurations
PREFETCHERS=("none" "stride" "tagged" "spp")

# Output directory
RESULTS_DIR="./results"
mkdir -p "$RESULTS_DIR"

echo "=============================================="
echo "  Prefetcher Evaluation — Phase 1 & 2"
echo "=============================================="
echo ""

for workload in "${WORKLOADS[@]}"; do
    for pf in "${PREFETCHERS[@]}"; do
        outdir="${RESULTS_DIR}/${workload}_${pf}"
        echo "[Run] $workload + $pf -> $outdir"

        $GEM5 \
            --outdir="$outdir" \
            "$CONFIG" \
            "./$workload" \
            --prefetcher="$pf"

        echo "[Done] $workload + $pf"
        echo ""
    done
done

echo "=============================================="
echo "  All simulations complete."
echo "  Collecting summary stats..."
echo "=============================================="

# ---- Collect key metrics into a CSV ----------------------------------------
SUMMARY="${RESULTS_DIR}/summary.csv"
echo "workload,prefetcher,simSeconds,hostSeconds,ipc,cpi,l1d_miss_rate,l2_miss_rate,l3_miss_rate" > "$SUMMARY"

for workload in "${WORKLOADS[@]}"; do
    for pf in "${PREFETCHERS[@]}"; do
        stats="${RESULTS_DIR}/${workload}_${pf}/stats.txt"
        if [ ! -f "$stats" ]; then
            echo "[WARN] Missing: $stats"
            continue
        fi

        simSec=$(grep "^simSeconds" "$stats" | awk '{print $2}')
        hostSec=$(grep "^hostSeconds" "$stats" | awk '{print $2}')
        ipc=$(grep "system.cpu.ipc " "$stats" | awk '{print $2}')
        cpi=$(grep "system.cpu.cpi " "$stats" | awk '{print $2}')
        l1d_mr=$(grep "system.cpu.dcache.overallMissRate::total" "$stats" | awk '{print $2}')
        l2_mr=$(grep "system.l2cache.overallMissRate::total" "$stats" | awk '{print $2}')
        l3_mr=$(grep "system.l3cache.overallMissRate::total" "$stats" | awk '{print $2}')

        echo "${workload},${pf},${simSec},${hostSec},${ipc},${cpi},${l1d_mr},${l2_mr},${l3_mr}" >> "$SUMMARY"
    done
done

echo ""
echo "Summary written to: $SUMMARY"
echo ""
cat "$SUMMARY" | column -t -s','
