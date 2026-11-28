# Lane emergence with the direction term tuned for lanes

Follow-up to `lanes.md` and `lanes_warehouse.md` (owner of this follow-up: member 1).
Those studies used the M5 parameters from `tune_foresight.md`, which were chosen for
service time, not for lanes, and found no lanes. `lanes.md` lists "larger mu with lam > 0"
as not tried. This study tries it: it tunes mu and delta_dir of M5 for the lane metric
itself, on the tuning seeds, and then tests once on the test seeds.

## Design (fixed 2026-11-28, before any run of this study)

### Metrics

Unchanged from the earlier studies: on narrow_corridor the lane share L (window 50); on
warehouse_small the segregation S = L_row - L_band (window 50). Head-on encounters per
task, mean service time and wait fraction are reported next to them.

### Tuning (tuning seeds 100-104 only)

- Same configurations as the lane studies: agents {30, 50} x rates {1, 5}, 500 tasks.
- M5 with the density term fixed at M4's tuned values (narrow_corridor: lam = 0.5,
  delta = 2; warehouse_small: lam = 2, delta = 10).
- Grid: mu in {0.5, 1, 2, 4, 8, 16, 32} x delta_dir in {2, 5, 10, 20} (28 settings),
  plus M4 itself as the reference. 580 runs per map.

Two settings are selected per map, by these rules:

- **M5-lane** (constrained): among settings whose mean service time is at most 2% above
  M4's on the tuning seeds, the one with the highest mean lane metric. Ties (within
  0.002) go to the lower mu.
- **M5-max** (unconstrained): the setting with the highest mean lane metric, whatever it
  costs. It shows how far the direction term can push lanes, and at what price.

### Test (test seeds 0-9, run once)

Methods TP, M4, M5 (tuned for service, as before), M5-lane, M5-max; same 4 configurations;
200 runs per map, all must complete with 0 conflicts.

Paired by (agents, rate, seed), Wilcoxon signed-rank, two-sided, pooled over 40 pairs:

- **T1 (main):** lane metric of M5-lane > M4.
- **T2:** lane metric of M5-max > M4.
- Service time, head-on encounters and wait fraction of M5-lane and M5-max vs M4, same
  test (the cost of lanes).

Nothing is dropped if a hypothesis fails. The earlier null results stay in the report:
this study adds a different operating point, it does not replace them.
