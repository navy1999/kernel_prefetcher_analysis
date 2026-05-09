#!/bin/bash
# compile.sh — Compile all benchmarks for gem5 SE mode (x86, static, no optimization)
# Usage: bash compile.sh
#
# Run this on glogin BEFORE running simulations.
# -O0: no compiler optimizations (preserves natural access patterns)
# -static: required for gem5 SE mode
# -std=c99: C99 standard

echo "Compiling benchmarks..."

gcc -O0 -ggdb3 -static -std=c99 spmv.c    -o spmv86    && echo "  [OK] spmv86"
gcc -O0 -ggdb3 -static -std=c99 densemv.c  -o densemv86  && echo "  [OK] densemv86"
gcc -O0 -ggdb3 -static -std=c99 matmul.c   -o matmul86   && echo "  [OK] matmul86"
gcc -O0 -ggdb3 -static -std=c99 bfs.c      -o bfs86      && echo "  [OK] bfs86"

echo ""
echo "All benchmarks compiled. Ready for gem5 simulation."
echo "Run: bash run_all.sh"
