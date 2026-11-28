# M5 vs M4 under heavier load

Follow-up to the final experiment (owner: member 1). At 80 agents on warehouse_small, M5
had a 1.2% lower mean service time than M4 (16/20 pairs, p = 0.017), and its edge over M4
on head-on encounters grew from -5.4% (10-50 agents) to -11.5%. This study asks whether
the service-time advantage holds, or grows, at higher density.

## Design (fixed 2026-11-28, before any run of this study)

- Maps: warehouse_small and narrow_corridor (both have 152 start cells).
- Agents {100, 120, 150} x task frequencies {1, 5} x test seeds 0-9, 500 tasks.
- Methods TP, M4, M5 with the tuned parameters of the final experiment
  (`tune_foresight.md`); no new tuning.
- Configs: `experiments/configs/heavier_{warehouse_small,narrow_corridor}.toml`. Run once.

Paired by (agents, rate, seed), Wilcoxon signed-rank, two-sided:

- **K1 (main):** mean service time of M5 < M4, pooled per map (60 pairs).
- Also reported: per agent count (20 pairs), p95 service time, head-on encounters, wait
  fraction, and M4 / M5 vs TP.

Every run must complete all tasks with 0 conflicts. Results are reported whatever they are.

# Findings (written 2026-11-28, after the runs)

**K1 fails on both maps.** M5 is not faster than M4 at 100-150 agents: -0.4% on
warehouse_small (35/60 pairs, p = 0.25) and +0.2% on narrow_corridor (p = 0.84), with no
trend over the agent count. The 1.2% at 80 agents on warehouse_small does not hold up at
higher density. M5 keeps 9.0% fewer head-on encounters than M4 on warehouse_small
(54/60, p = 2e-10), but not on narrow_corridor (-1.7%, n.s.).

Secondary: at this density both foresight costs beat TP on narrow_corridor, M4 by 2.9% in
mean and 2.5% in p95 service time (p = 5e-7 and 1e-4), M5 by 2.7% and 1.7%. On
warehouse_small M5 is 0.5% faster than TP (p = 0.03), M4 not significantly.

# Results

Test seeds 0-9. Produced from `results/heavier_{map}.csv`; paired Wilcoxon signed-rank, two-sided.

## warehouse_small (180 runs, 0 incomplete or conflicting)

| agents | TP service | M4 | M5 | M5 vs M4 service | faster pairs | p | M5 vs M4 head-on | p |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 | 59.9 | 59.8 | 59.7 | -0.3% | 14/20 | 0.39 | -8.9% | 0.00039 |
| 120 | 63.9 | 64.1 | 63.9 | -0.3% | 11/20 | 0.55 | -8.3% | 0.00022 |
| 150 | 68.3 | 67.9 | 67.6 | -0.5% | 10/20 | 0.57 | -9.8% | 3.8e-06 |
| pooled | 64.0 | 63.9 | 63.7 | -0.4% | 35/60 | 0.25 | -9.0% | 1.8e-10 |

Pooled, 60 pairs:

| comparison | metric | % change | first lower | p |
|---|---|---:|---:|---:|
| M5 vs M4 | service_time_mean | -0.4% | 35/60 | 0.25 |
| M5 vs M4 | service_time_p95 | -0.5% | 31/60 | 0.42 |
| M5 vs M4 | head_on_per_task | -9.0% | 54/60 | 1.8e-10 |
| M5 vs M4 | wait_fraction | -0.5% | 30/60 | 0.57 |
| M4 vs TP | service_time_mean | -0.2% | 35/60 | 0.47 |
| M4 vs TP | service_time_p95 | +0.2% | 35/60 | 0.85 |
| M4 vs TP | head_on_per_task | -35.5% | 60/60 | 1.6e-11 |
| M4 vs TP | wait_fraction | +49.8% | 0/60 | 1.6e-11 |
| M5 vs TP | service_time_mean | -0.5% | 39/60 | 0.03 |
| M5 vs TP | service_time_p95 | -0.4% | 35/60 | 0.26 |
| M5 vs TP | head_on_per_task | -41.4% | 60/60 | 1.6e-11 |
| M5 vs TP | wait_fraction | +48.9% | 0/60 | 1.6e-11 |

## narrow_corridor (180 runs, 0 incomplete or conflicting)

| agents | TP service | M4 | M5 | M5 vs M4 service | faster pairs | p | M5 vs M4 head-on | p |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 | 135.2 | 131.2 | 131.9 | +0.6% | 8/20 | 0.55 | -1.3% | 0.28 |
| 120 | 137.6 | 134.0 | 134.0 | -0.1% | 9/20 | 0.84 | -3.0% | 0.044 |
| 150 | 144.4 | 140.1 | 140.2 | +0.1% | 10/20 | 0.9 | -0.8% | 0.87 |
| pooled | 139.1 | 135.1 | 135.4 | +0.2% | 27/60 | 0.84 | -1.7% | 0.12 |

Pooled, 60 pairs:

| comparison | metric | % change | first lower | p |
|---|---|---:|---:|---:|
| M5 vs M4 | service_time_mean | +0.2% | 27/60 | 0.84 |
| M5 vs M4 | service_time_p95 | +0.8% | 28/60 | 0.15 |
| M5 vs M4 | head_on_per_task | -1.7% | 34/60 | 0.12 |
| M5 vs M4 | wait_fraction | -0.5% | 35/60 | 0.25 |
| M4 vs TP | service_time_mean | -2.9% | 45/60 | 4.8e-07 |
| M4 vs TP | service_time_p95 | -2.5% | 43/60 | 0.0001 |
| M4 vs TP | head_on_per_task | -58.7% | 60/60 | 1.6e-11 |
| M4 vs TP | wait_fraction | +116.1% | 0/60 | 1.6e-11 |
| M5 vs TP | service_time_mean | -2.7% | 46/60 | 2.6e-06 |
| M5 vs TP | service_time_p95 | -1.7% | 40/60 | 0.0016 |
| M5 vs TP | head_on_per_task | -59.4% | 60/60 | 1.6e-11 |
| M5 vs TP | wait_fraction | +115.0% | 0/60 | 1.6e-11 |
