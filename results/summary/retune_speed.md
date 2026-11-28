# Re-tuning M4 / M5 for speed, with M2's rule

Follow-up (owner: member 1). In the final experiment M4 and M5 were about 1% slower than
the history heatmap M2 on warehouse_small and equal on narrow_corridor. Two things in
`tune_foresight.md` favoured M2: (1) M2 was chosen by best mean service time alone, while
M4 / M5 were chosen by least waiting among settings within 0.5% of the best; (2) on
warehouse_small M4 / M5 chose delta = 10, the largest value tried, and on narrow_corridor
lam = 0.5 and delta = 2, the smallest, so the best setting may lie outside the grid. This
study removes both: it extends the grid and selects with M2's rule.

## Design (fixed 2026-11-28, before any run of this study)

### Tuning (tuning seeds 100-104; 30 agents, rates 1 and 5, 500 tasks; as for M2)

- warehouse_small: lam in {1, 2, 4} x delta in {10, 20, 40}.
- narrow_corridor: lam in {0.25, 0.5, 1} x delta in {1, 2, 5, 10}.
- M4 over lam x delta; M5 jointly over lam x delta x mu in {0.5, 2, 8} x delta_dir in {2, 10}.
- Configs: `experiments/configs/retune_speed_{map}.toml`.
- **Rule (M2's):** per map and method, the setting with the lowest mean service time over
  its 10 runs. Exact ties go to the smaller lam, then delta, mu, delta_dir.

### Test (test seeds 0-9, run once)

The main-experiment grid: agents {10, 30, 50} x rates {0.2, 1, 5}, 90 pairs per map.
Methods: M2 (tuned as before), M4-speed, M5-speed. Paired Wilcoxon signed-rank, two-sided:

- **R1:** mean service time of M4-speed < M2, per map.
- **R2:** mean service time of M5-speed < M2, per map.
- Also reported: p95, head-on encounters, wait fraction.

Results are reported whatever they are. The final-experiment M4 / M5 results stay as they
are; this is a second tuning round run after seeing them.

Selected on the tuning seeds (M2 there: 90.8 warehouse, 140.2 narrow):
warehouse M4-speed lam = 4, delta = 20 (90.8); M5-speed lam = 1, delta = 40, mu = 2,
delta_dir = 10 (90.7). narrow M4-speed lam = 1, delta = 10 (140.0); M5-speed lam = 1,
delta = 10, mu = 0.5, delta_dir = 10 (139.2). Test configs:
`experiments/configs/retune_speed_test_{map}.toml`.

# Findings (written 2026-11-28, after the runs)

**R1 and R2 fail: re-tuned M4 / M5 are as fast as M2, not faster.** Mean service time vs
M2: warehouse -0.2% (M4, p = 0.08) and -0.3% (M5, p = 0.52); narrow -0.3% (p = 0.13) and
-0.2% (p = 0.55). What changes is that the 1% gap of the final experiment on
warehouse_small closes: with the same tuning rule and a wider grid, forward-looking and
backward-looking costs deliver equally fast. Both stay about 1.5% faster than TP on
warehouse_small (p < 1e-8).

The re-tuned costs wait 6-14% more than M2 (all p < 1e-4), and on narrow_corridor they
have 9-10% more head-on encounters than M2 (the larger delta = 10 trades encounters for
the small speed gain). The only p < 0.05 in favour of M4 / M5 is a secondary metric
(narrow M4 p95 -0.5%, p = 0.022), one of 16 tests, so it is not a finding.

# Results

Test seeds 0-9, 90 pairs per map; paired Wilcoxon signed-rank, two-sided. M2 was re-run
and matches the final experiment exactly.

## warehouse_small (270 runs, 0 incomplete or conflicting; M2 matches the final experiment to 0.0e+00)

| comparison | metric | % change | first lower | p |
|---|---|---:|---:|---:|
| M4-speed vs M2 | service_time_mean | -0.2% | 32/90 | 0.076 |
| M4-speed vs M2 | service_time_p95 | -0.2% | 31/90 | 0.41 |
| M4-speed vs M2 | head_on_per_task | -0.9% | 47/90 | 0.68 |
| M4-speed vs M2 | wait_fraction | +10.2% | 23/90 | 9.4e-08 |
| M5-speed vs M2 | service_time_mean | -0.3% | 36/90 | 0.52 |
| M5-speed vs M2 | service_time_p95 | -0.1% | 30/90 | 0.38 |
| M5-speed vs M2 | head_on_per_task | -1.5% | 46/90 | 0.28 |
| M5-speed vs M2 | wait_fraction | +14.4% | 22/90 | 2.7e-09 |
| M2 vs TP | service_time_mean | -1.2% | 72/90 | 1.7e-08 |
| M2 vs TP | head_on_per_task | -50.4% | 90/90 | 1.7e-16 |
| M4-speed vs TP | service_time_mean | -1.4% | 66/90 | 3.4e-09 |
| M4-speed vs TP | head_on_per_task | -50.8% | 90/90 | 1.7e-16 |
| M5-speed vs TP | service_time_mean | -1.5% | 77/90 | 7.9e-12 |
| M5-speed vs TP | head_on_per_task | -51.1% | 90/90 | 1.7e-16 |

## narrow_corridor (270 runs, 0 incomplete or conflicting; M2 matches the final experiment to 0.0e+00)

| comparison | metric | % change | first lower | p |
|---|---|---:|---:|---:|
| M4-speed vs M2 | service_time_mean | -0.3% | 45/90 | 0.13 |
| M4-speed vs M2 | service_time_p95 | -0.5% | 51/90 | 0.022 |
| M4-speed vs M2 | head_on_per_task | +9.5% | 22/90 | 7.6e-09 |
| M4-speed vs M2 | wait_fraction | +5.8% | 25/90 | 4.3e-08 |
| M5-speed vs M2 | service_time_mean | -0.2% | 47/90 | 0.55 |
| M5-speed vs M2 | service_time_p95 | -0.4% | 48/90 | 0.078 |
| M5-speed vs M2 | head_on_per_task | +8.8% | 22/90 | 1.8e-08 |
| M5-speed vs M2 | wait_fraction | +5.6% | 29/90 | 4.3e-05 |
| M2 vs TP | service_time_mean | -0.0% | 52/90 | 0.31 |
| M2 vs TP | head_on_per_task | -52.0% | 90/90 | 1.7e-16 |
| M4-speed vs TP | service_time_mean | -0.3% | 57/90 | 0.01 |
| M4-speed vs TP | head_on_per_task | -47.5% | 90/90 | 1.7e-16 |
| M5-speed vs TP | service_time_mean | -0.2% | 46/90 | 0.28 |
| M5-speed vs TP | head_on_per_task | -47.8% | 90/90 | 1.7e-16 |
