"""Turns the CSV results into two figures for the report."""
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import config

modes = list(config.MODES)

with open("results/attack_results.csv") as f:
    rows = list(csv.DictReader(f))
counts = [sum(r["mode"] == m and r["outcome"] == "SUCCESS" for r in rows) for m in modes]
plt.figure(figsize=(7, 4))
plt.bar_label(plt.bar(modes, counts))
plt.ylabel("Successful attacks (out of 9)")
plt.title("Successful attacks per configuration")
plt.tight_layout()
plt.savefig("results/fig_attacks.png", dpi=200)

with open("results/latency.csv") as f:
    rows = list(csv.DictReader(f))
fig, axes = plt.subplots(1, 3, figsize=(12, 4))
for axis, op in zip(axes, ["login", "search", "update"]):
    for m in modes:
        points = sorted((int(r["users"]), float(r["median_ms"])) for r in rows
                        if r["mode"] == m and r["operation"] == op)
        axis.plot(*zip(*points), marker="o", label=m)
    axis.set_title(op)
    axis.set_xlabel("Users in database")
    axis.set_ylabel("Median latency (ms)")
    axis.set_ylim(bottom=0)
axes[0].legend()
fig.tight_layout()
fig.savefig("results/fig_latency.png", dpi=200)
print("Saved figures in results/")
