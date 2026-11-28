"""Direction term tuned for lanes (design: results/summary/lanes_tuned.md).

Usage:
    python experiments/lanes_tuned.py tune --map narrow_corridor --jobs 8
    python experiments/lanes_tuned.py test --map narrow_corridor --jobs 8
    python experiments/lanes_tuned.py summarize --map narrow_corridor

Reuses the corridor definitions and metrics of experiments/lanes.py. Writes
results/lanes_tuned/<map>_{tune,test}.csv and appends the results to
results/summary/lanes_tuned.md. Owner: member 1.
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import lanes  # noqa: E402
from foresight.experiment import _grid, build_cost_model, planners  # noqa: E402
from foresight.lanes import corridor_moves, flip_rate, lane_share  # noqa: E402
from foresight.sim.instance import make_instance  # noqa: E402
from foresight.sim.metrics import RunResult  # noqa: E402
from foresight.sim.simulator import Simulator  # noqa: E402

OUT = Path("results/lanes_tuned")
DOC = Path("results/summary/lanes_tuned.md")
TUNE_SEEDS = list(range(100, 105))
TEST_SEEDS = list(range(10))
MUS = [0.5, 1, 2, 4, 8, 16, 32]
DELTA_DIRS = [2, 5, 10, 20]
DENSITY = {"narrow_corridor": {"lam": 0.5, "delta": 2}, "warehouse_small": {"lam": 2.0, "delta": 10}}
METRIC = {"narrow_corridor": "lane_share_50", "warehouse_small": "segregation_50"}
SERVICE_SLACK = 1.02
TIE = 0.002


def run_one(job):
    map_name, label, method, params, n_agents, rate, seed = job
    study = lanes.STUDIES[map_name]
    grid = _grid(f"maps/{map_name}.map")
    instance = make_instance(grid, n_agents, lanes.N_TASKS, rate, seed)
    log = Simulator(instance, planners()["tp"](), build_cost_model(method, params, grid)).run(check=False)
    result = log.to_result(RunResult(method, map_name, n_agents, rate, seed, params))
    moves = corridor_moves(log.paths, study["rows"], study["cols"])
    row = {"label": label, "params": json.dumps(params), "n_agents": n_agents, "arrival_rate": rate, "seed": seed}
    if study["bands"] is None:
        row["lane_share_50"] = lane_share(moves, 50)
    else:
        l_row, l_band = lane_share(moves, 50), lane_share(moves, 50, study["bands"])
        row.update({"lane_share_row_50": l_row, "lane_share_band_50": l_band, "segregation_50": l_row - l_band})
    row.update({
        "flip_rate_50": flip_rate(moves, 50),
        "head_on_per_task": result.head_on_per_task,
        "service_time_mean": result.service_time_mean,
        "wait_fraction": result.wait_fraction,
        "completed": log.completed,
        "n_conflicts": result.n_conflicts,
    })
    return row


def run_jobs(jobs, jobs_n, path):
    with Pool(jobs_n) as pool:
        rows = pool.map(run_one, jobs, chunksize=1)
    df = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    bad = df[~df["completed"] | (df["n_conflicts"] != 0)]
    print(f"{len(df)} runs, {len(bad)} incomplete or conflicting -> {path}")
    return df


def configs(seeds):
    return list(itertools.product(lanes.AGENTS, lanes.RATES, seeds))


def cmd_tune(args):
    d = DENSITY[args.map]
    methods = [("M4", "foresight_st", dict(d))]
    for mu, dd in itertools.product(MUS, DELTA_DIRS):
        methods.append((f"mu={mu},dd={dd}", "foresight_std", {**d, "mu": mu, "delta_dir": dd}))
    jobs = [(args.map, lab, m, p, a, r, s) for lab, m, p in methods for a, r, s in configs(TUNE_SEEDS)]
    run_jobs(jobs, args.jobs, OUT / f"{args.map}_tune.csv")


def select(map_name):
    df = pd.read_csv(OUT / f"{map_name}_tune.csv")
    metric = METRIC[map_name]
    g = df.groupby(["label", "params"], as_index=False)[[metric, "service_time_mean", "head_on_per_task", "wait_fraction"]].mean()
    m4 = g[g["label"] == "M4"].iloc[0]
    cand = g[g["label"] != "M4"].copy()
    cand["mu"] = cand["params"].map(lambda p: json.loads(p)["mu"])
    cand["dd"] = cand["params"].map(lambda p: json.loads(p)["delta_dir"])
    cand["service_vs_m4"] = cand["service_time_mean"] / m4["service_time_mean"] - 1

    def pick(sub):
        best = sub[metric].max()
        near = sub[sub[metric] >= best - TIE].sort_values(["mu", "dd"])
        return near.iloc[0]

    lane = pick(cand[cand["service_time_mean"] <= SERVICE_SLACK * m4["service_time_mean"]])
    mx = pick(cand)
    return g, m4, cand, lane, mx


def cmd_test(args):
    _, _, _, lane, mx = select(args.map)
    st = lanes.STUDIES[args.map]["methods"]
    methods = [
        ("TP", *st["TP"]),
        ("M4", *st["M4"]),
        ("M5", *st["M5"]),
        ("M5-lane", "foresight_std", json.loads(lane["params"])),
        ("M5-max", "foresight_std", json.loads(mx["params"])),
    ]
    print({lab: p for lab, _, p in methods})
    jobs = [(args.map, lab, m, p, a, r, s) for lab, m, p in methods for a, r, s in configs(TEST_SEEDS)]
    run_jobs(jobs, args.jobs, OUT / f"{args.map}_test.csv")


def paired(df, a, b, col):
    key = ["n_agents", "arrival_rate", "seed"]
    x = df[df["label"] == a].set_index(key)[col]
    y = df[df["label"] == b].set_index(key)[col].reindex(x.index)
    d = x - y
    p = wilcoxon(x, y).pvalue if (d != 0).any() else 1.0
    return d.mean(), int((d > 0).sum()), len(d), p, (x.mean() / y.mean() - 1) * 100


def cmd_summarize(args):
    m = args.map
    metric = METRIC[m]
    g, m4, cand, lane, mx = select(m)
    lines = [f"\n# Results: {m}\n", f"Lane metric: `{metric}`. Tuning seeds 100-104, 20 runs per setting.\n",
             "## Tuning grid (mean over the tuning runs)\n",
             f"M4: {metric} {m4[metric]:.3f}, service {m4['service_time_mean']:.1f}, head-on {m4['head_on_per_task']:.3f}.\n",
             f"| mu | delta_dir | {metric} | service vs M4 | head-on | wait |", "|---:|---:|---:|---:|---:|---:|"]
    for _, r in cand.sort_values(["mu", "dd"]).iterrows():
        lines.append(f"| {r['mu']:g} | {r['dd']:g} | {r[metric]:.3f} | {r['service_vs_m4']*100:+.1f}% | {r['head_on_per_task']:.3f} | {r['wait_fraction']:.3f} |")
    lines += ["", f"Selected by the rules: **M5-lane** = {lane['params']}, **M5-max** = {mx['params']}.\n"]
    test_path = OUT / f"{m}_test.csv"
    if test_path.exists():
        df = pd.read_csv(test_path)
        bad = df[~df["completed"] | (df["n_conflicts"] != 0)]
        lines += [f"## Test (seeds 0-9, {len(df)} runs, {len(bad)} incomplete or conflicting)\n",
                  "| method | " + " | ".join([metric, "head-on", "service", "wait", "flip rate"]) + " |",
                  "|---|---:|---:|---:|---:|---:|"]
        for lab in ["TP", "M4", "M5", "M5-lane", "M5-max"]:
            s = df[df["label"] == lab]
            lines.append(f"| {lab} | {s[metric].mean():.3f} | {s['head_on_per_task'].mean():.3f} | "
                         f"{s['service_time_mean'].mean():.1f} | {s['wait_fraction'].mean():.3f} | {s['flip_rate_50'].mean():.3f} |")
        lines += ["", "Paired vs M4, 40 pairs, Wilcoxon signed-rank (two-sided).\n",
                  "| comparison | metric | mean difference | % change | first higher | p |", "|---|---|---:|---:|---:|---:|"]
        for a in ["M5-lane", "M5-max", "M5"]:
            for col in [metric, "head_on_per_task", "service_time_mean", "wait_fraction"]:
                d, hi, n, p, pct = paired(df, a, "M4", col)
                lines.append(f"| {a} vs M4 | {col} | {d:+.4f} | {pct:+.1f}% | {hi}/{n} | {p:.2g} |")
        for col in [metric, "service_time_mean", "head_on_per_task"]:
            d, hi, n, p, pct = paired(df, "M5-lane", "TP", col)
            lines.append(f"| M5-lane vs TP | {col} | {d:+.4f} | {pct:+.1f}% | {hi}/{n} | {p:.2g} |")
        hw = lanes.STUDIES[m]["methods"]["Highway"]
        lines.append(f"\nFor reference, Highway ({hw[1]['w_h']}) on the same seeds is in `lanes{'_warehouse' if m == 'warehouse_small' else ''}.md`.")
    text = DOC.read_text()
    marker = f"\n# Results: {m}\n"
    if marker in text:
        start = text.index(marker)
        nxt = text.find("\n# Results: ", start + len(marker))
        text = text[:start] + (text[nxt:] if nxt != -1 else "")
    DOC.write_text(text.rstrip() + "\n" + "\n".join(lines) + "\n")
    print("\n".join(lines))


# Highway on the same test seeds and configurations: pooled mean of the per-configuration
# means in lanes.md / lanes_warehouse.md (equal runs per configuration).
HIGHWAY = {"narrow_corridor": 0.643, "warehouse_small": 0.081}
FIG_COLORS = {"TP": "#52514e", "M4": "#2a78d6", "M5": "#eb6834", "M5-lane": "#1baf7a", "M5-max": "#eda100"}


def cmd_figure(args):
    from matplotlib.figure import Figure

    fig = Figure(figsize=(10, 3.6), dpi=150)
    axes = fig.subplots(1, 2)
    titles = {"narrow_corridor": "narrow_corridor · lane share L (1 = one-way)",
              "warehouse_small": "warehouse_small · row segregation S"}
    for ax, m in zip(axes, ["narrow_corridor", "warehouse_small"]):
        df = pd.read_csv(OUT / f"{m}_test.csv")
        col = METRIC[m]
        labels = list(FIG_COLORS)
        means, cis = [], []
        for lab in labels:
            v = df[df["label"] == lab][col]
            means.append(v.mean())
            cis.append(1.96 * v.std(ddof=1) / np.sqrt(len(v)))
        x = np.arange(len(labels))
        ax.bar(x, means, width=0.62, color=[FIG_COLORS[l] for l in labels], yerr=cis, capsize=3,
               error_kw={"elinewidth": 1.2, "ecolor": "#222"})
        ax.axhline(HIGHWAY[m], color="#8a8780", ls="--", lw=1.5)
        ax.text(-0.45, HIGHWAY[m], "Highway (hand-drawn lanes)", ha="left", va="bottom",
                fontsize=9, color="#55534e")
        for xi, mv, ci in zip(x, means, cis):
            ax.text(xi + 0.33, mv, f"{mv:.3f}", ha="left", va="center", fontsize=9, color="#222")
        ax.set_xticks(x, labels)
        ax.set_ylim(*((0.5, 0.8) if m == "narrow_corridor" else (0.0, 0.09)))
        ax.set_title(titles[m], loc="left", fontsize=10.5)
        for s in ["top", "right"]:
            ax.spines[s].set_visible(False)
    fig.tight_layout()
    out = Path("results/summary/lanes_tuned.png")
    fig.savefig(out)
    print(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ["tune", "test", "summarize", "figure"]:
        p = sub.add_parser(name)
        p.add_argument("--map", choices=sorted(DENSITY), required=name != "figure")
        p.add_argument("--jobs", type=int, default=8)
    args = ap.parse_args()
    {"tune": cmd_tune, "test": cmd_test, "summarize": cmd_summarize, "figure": cmd_figure}[args.cmd](args)


if __name__ == "__main__":
    main()
