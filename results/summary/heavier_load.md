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
