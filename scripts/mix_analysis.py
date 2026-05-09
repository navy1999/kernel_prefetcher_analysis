import pandas as pd

df = pd.read_csv("hw8_summary.csv")
df["ipc"] = pd.to_numeric(df["system.cpu.ipc"])

pivot = df.pivot(index="rob", columns="workload", values="ipc").sort_index()

mixes = {
    "A": {"densemv": 0.80, "spmv": 0.10, "nq": 0.10},
    "B": {"densemv": 0.10, "spmv": 0.80, "nq": 0.10},
    "C": {"densemv": 0.10, "spmv": 0.10, "nq": 0.80},
    "D": {"densemv": 0.33, "spmv": 0.34, "nq": 0.33},
    "E": {"densemv": 0.20, "spmv": 0.70, "nq": 0.10},
    "F": {"densemv": 0.50, "spmv": 0.10, "nq": 0.40},
}

mix_table = pd.DataFrame(index=pivot.index)

for mix_name, w in mixes.items():
    mix_table[mix_name] = (
        w["densemv"] * pivot["densemv"] +
        w["spmv"] * pivot["spmv"] +
        w["nq"] * pivot["nq"]
    )

mix_table.to_csv("mix_ipc_table.csv")

sat_rows = []
for workload in pivot.columns:
    series = pivot[workload]
    max_ipc = series.max()
    threshold = 0.97 * max_ipc
    sat_rob = series[series >= threshold].index.min()
    sat_rows.append([workload, max_ipc, threshold, sat_rob])

for mix_name in mix_table.columns:
    series = mix_table[mix_name]
    max_ipc = series.max()
    threshold = 0.97 * max_ipc
    sat_rob = series[series >= threshold].index.min()
    sat_rows.append([mix_name, max_ipc, threshold, sat_rob])

sat_df = pd.DataFrame(
    sat_rows,
    columns=["name", "max_ipc", "threshold_97pct", "effective_sat_rob"]
)
sat_df.to_csv("effective_saturation.csv", index=False)

print("Wrote mix_ipc_table.csv and effective_saturation.csv")
