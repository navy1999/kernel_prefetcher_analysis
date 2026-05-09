#!/bin/bash
set -euo pipefail
GEM5=./gem5/build/X86/gem5.opt
SIM=run_sim.py
LOG=scaling_runs.log

echo "[$(date)] Compiling binaries..." | tee "$LOG"

compile() {
    local src=$1 N=$2 out=$3
    [ -f "$out" ] && { echo "  SKIP: $out" | tee -a "$LOG"; return; }
    gcc -O0 -ggdb3 -static -std=c99 -DN=$N "$src" -o "$out" \
        && echo "  [OK] $out" | tee -a "$LOG" \
        || { echo "  [FAIL] $out" | tee -a "$LOG"; exit 1; }
}

for N in 1024 2048; do
    compile ternary_naive.c     $N ternary_naive_${N}.x86
    compile ternary_lut.c       $N ternary_lut_${N}.x86
    compile ternary_lut_tiled.c $N ternary_lut_tiled_${N}.x86
    compile ternary_true_lut.c  $N ternary_true_lut_${N}.x86
done

launch() {
    local binary=$1 workload=$2 pf=$3
    local dir="results_${workload}_${pf}"
    [ -f "$dir/stats.txt" ] && { echo "  SKIP: $dir" | tee -a "$LOG"; return; }
    mkdir -p "$dir"
    $GEM5 --outdir="$dir" $SIM --prefetcher="$pf" "$binary" > "$dir/run.log" 2>&1 &
    echo "  PID $! -> $dir" | tee -a "$LOG"
}

run_size() {
    local N=$1
    echo "" | tee -a "$LOG"
    echo "[$(date)] Launching N=$N (16 parallel runs)..." | tee -a "$LOG"
    for pf in none stride tagged spp; do
        launch ternary_naive_${N}.x86     ternary_naive_${N}     $pf
        launch ternary_lut_${N}.x86       ternary_lut_${N}       $pf
        launch ternary_lut_tiled_${N}.x86 ternary_lut_tiled_${N} $pf
        launch ternary_true_lut_${N}.x86  ternary_true_lut_${N}  $pf
    done
    echo "[$(date)] Waiting for N=$N..." | tee -a "$LOG"
    wait
    echo "[$(date)] N=$N DONE." | tee -a "$LOG"
}

run_size 1024
run_size 2048
echo "[$(date)] ALL DONE." | tee -a "$LOG"
