# kernel_prefetcher_analysis

This repository contains the source code, gem5 configuration files,
experiment drivers, analysis scripts, figures, and paper artifacts for the
Virginia Tech CS/ECE 5504 final project:

**Prefetcher Effectiveness Across Memory-Bound Linear Algebra Kernels:
Dense, Sparse, and Ternary Lookup-Table Workloads**

## What this project studies

The project evaluates three gem5 L2 hardware prefetchers:

- Stride
- Tagged
- SPP

against a no-prefetch baseline on the following workloads:

- densemv
- matmul
- spmv
- ternary_naive
- ternary_lut
- ternary_lut_tiled
- ternary_true_lut

The study includes:
- baseline experiments at N=512
- scaling experiments for ternary kernels at N=1024, 2048, and 4096
- parsing of gem5 statistics into a summary CSV
- regeneration of the figures used in the final paper

## Repository layout

```text
configs/      gem5 Python configuration files
docs/         notes and supplementary documentation
figs/         generated figures
paper/        LaTeX source and final PDF
results/      raw outputs, logs, and summary CSVs
scripts/      build, run, parse, and plotting scripts
src/          benchmark source code
bin/          compiled benchmark binaries
```

## Requirements

- Linux
- Python 3
- gcc
- bash
- gem5 v25.1
- X86 gem5 binary available at `gem5/build/X86/gem5.opt`

## Main workflow

Run all commands from the repository root.

### 1) Compile benchmarks

```bash
chmod +x scripts/*.sh
./scripts/compile.sh
```

This creates binaries in `bin/`.

### 2) Run baseline experiments

```bash
./scripts/run_all.sh
```

This runs the N=512 baseline experiments and writes raw gem5 outputs to:

```text
results/raw/
```

### 3) Run ternary scaling experiments

```bash
./scripts/run_scaling.sh
```

By default this uses a small amount of parallelism. To override:

```bash
MAX_JOBS=8 ./scripts/run_scaling.sh
```

### 4) Parse gem5 statistics

```bash
python3 scripts/parse_prefetch_stats.py
```

This writes:

```text
results/summary_csv/prefetch_summary.csv
prefetch_summary.csv
```

### 5) Regenerate figures

```bash
python3 scripts/plot_results.py
```

Figures are written to:

```text
figs/
```

### 6) Full reproduction

To run the full workflow end-to-end:

```bash
./scripts/reproduce_all.sh
```

## Output locations

- Raw gem5 outputs: `results/raw/`
- Run logs: `results/logs/`
- Summary CSVs: `results/summary_csv/`
- Figures: `figs/`

## Notes

- Scripts are written to be launched from the repository root.
- If a `stats.txt` file already exists for a run, the run scripts skip that case.
- Large raw result directories may be omitted from Git history if needed, but the
  final summary CSVs and generated figures should be retained.
