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
