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

# Findings (written 2026-11-28, after the runs)

**Short version: with the direction term tuned for lanes, opposing flows do separate.**
The earlier null result holds for M5 tuned for service time; it does not hold for the
direction term as such.

1. **T1 holds on both maps.** M5-lane (mu = 8, delta_dir = 10 on narrow_corridor; mu = 8,
   delta_dir = 20 on warehouse_small) raises the lane metric over M4 in 35/40 and 37/40
   pairs (p = 3e-9 and 5e-9). On narrow_corridor L reaches 0.652, at least the 0.643 of
   the hand-drawn one-way Highway (`lanes.md`). On warehouse_small S reaches 0.066, about
   half-way from M4 (0.047) to Highway (0.081, `lanes_warehouse.md`).
2. **The lanes come with fewer encounters, at little or no cost.** M5-lane has 7.7% and
   19.1% fewer head-on encounters than M4. On warehouse_small it also waits 22% less and
   its service time equals M4's (-0.4%, n.s.), i.e. 2.2% faster than TP (p = 4e-6). On
   narrow_corridor it is 0.7% slower than M4 (p = 0.024), and not different from TP.
3. **The lanes are short-lived at M5-lane.** Its flip rate (0.49 narrow, 0.49 warehouse)
   is as high as TP's: an aisle is one-way within a 50-step window, but the direction is
   not kept from one window to the next. Highway's is 0.30-0.42.
4. **T2 holds, and shows the price of strong lanes.** M5-max (mu = 32, delta_dir = 20)
   pushes L to 0.740 on narrow_corridor (40/40 pairs), lowers the flip rate to Highway's
   level (0.40) and cuts encounters by 30% vs M4, but costs 10.9% service time. On
   warehouse_small it adds little segregation over M5-lane and costs 4.0%.
5. **Why the earlier study missed it.** Lanes need a long direction window (delta_dir
   10-20, i.e. 21-41 steps) and mu of about 8 or more. The service-time tuning rule only
   tried delta_dir = 2, where c_opp sees a robot only just before it collides, so it can
   steer timing but not direction.

This is a second tuning round run after the first lane studies, so it is reported as a
follow-up: the parameters were chosen on the tuning seeds by the rule above, and the test
seeds were run once.

# Results: narrow_corridor

Lane metric: `lane_share_50`. Tuning seeds 100-104, 20 runs per setting.

## Tuning grid (mean over the tuning runs)

M4: lane_share_50 0.624, service 126.4, head-on 0.592.

| mu | delta_dir | lane_share_50 | service vs M4 | head-on | wait |
|---:|---:|---:|---:|---:|---:|
| 0.5 | 2 | 0.624 | +0.6% | 0.595 | 0.114 |
| 0.5 | 5 | 0.624 | +0.4% | 0.596 | 0.116 |
| 0.5 | 10 | 0.623 | +1.0% | 0.601 | 0.115 |
| 0.5 | 20 | 0.624 | +1.2% | 0.612 | 0.117 |
| 1 | 2 | 0.619 | +0.8% | 0.620 | 0.114 |
| 1 | 5 | 0.625 | +0.3% | 0.582 | 0.114 |
| 1 | 10 | 0.626 | +0.7% | 0.592 | 0.115 |
| 1 | 20 | 0.628 | +0.3% | 0.594 | 0.115 |
| 2 | 2 | 0.620 | +1.1% | 0.601 | 0.113 |
| 2 | 5 | 0.625 | +0.4% | 0.607 | 0.114 |
| 2 | 10 | 0.630 | +1.3% | 0.602 | 0.116 |
| 2 | 20 | 0.633 | +0.9% | 0.580 | 0.114 |
| 4 | 2 | 0.625 | +1.2% | 0.575 | 0.117 |
| 4 | 5 | 0.621 | +1.0% | 0.577 | 0.115 |
| 4 | 10 | 0.631 | +1.1% | 0.597 | 0.113 |
| 4 | 20 | 0.633 | +1.6% | 0.583 | 0.114 |
| 8 | 2 | 0.630 | +4.9% | 0.528 | 0.135 |
| 8 | 5 | 0.641 | +2.1% | 0.507 | 0.118 |
| 8 | 10 | 0.645 | +1.9% | 0.573 | 0.115 |
| 8 | 20 | 0.645 | +1.2% | 0.567 | 0.111 |
| 16 | 2 | 0.636 | +5.8% | 0.478 | 0.142 |
| 16 | 5 | 0.658 | +6.1% | 0.396 | 0.138 |
| 16 | 10 | 0.670 | +5.9% | 0.454 | 0.126 |
| 16 | 20 | 0.686 | +2.9% | 0.517 | 0.108 |
| 32 | 2 | 0.639 | +8.3% | 0.408 | 0.149 |
| 32 | 5 | 0.665 | +18.4% | 0.236 | 0.191 |
| 32 | 10 | 0.700 | +17.9% | 0.310 | 0.175 |
| 32 | 20 | 0.741 | +11.6% | 0.417 | 0.126 |

Selected by the rules: **M5-lane** = {"lam": 0.5, "delta": 2, "mu": 8, "delta_dir": 10}, **M5-max** = {"lam": 0.5, "delta": 2, "mu": 32, "delta_dir": 20}.

## Test (seeds 0-9, 200 runs, 0 incomplete or conflicting)

| method | lane_share_50 | head-on | service | wait | flip rate |
|---|---:|---:|---:|---:|---:|
| TP | 0.607 | 1.253 | 130.5 | 0.050 | 0.486 |
| M4 | 0.626 | 0.603 | 130.3 | 0.114 | 0.483 |
| M5 | 0.623 | 0.596 | 130.1 | 0.114 | 0.479 |
| M5-lane | 0.652 | 0.556 | 131.2 | 0.113 | 0.488 |
| M5-max | 0.740 | 0.420 | 144.4 | 0.128 | 0.403 |

Paired vs M4, 40 pairs, Wilcoxon signed-rank (two-sided).

| comparison | metric | mean difference | % change | first higher | p |
|---|---|---:|---:|---:|---:|
| M5-lane vs M4 | lane_share_50 | +0.0268 | +4.3% | 35/40 | 2.7e-09 |
| M5-lane vs M4 | head_on_per_task | -0.0462 | -7.7% | 9/40 | 2.7e-05 |
| M5-lane vs M4 | service_time_mean | +0.9133 | +0.7% | 30/40 | 0.024 |
| M5-lane vs M4 | wait_fraction | -0.0016 | -1.4% | 16/40 | 0.11 |
| M5-max vs M4 | lane_share_50 | +0.1147 | +18.3% | 40/40 | 1.8e-12 |
| M5-max vs M4 | head_on_per_task | -0.1826 | -30.3% | 0/40 | 3.6e-08 |
| M5-max vs M4 | service_time_mean | +14.1687 | +10.9% | 40/40 | 1.8e-12 |
| M5-max vs M4 | wait_fraction | +0.0133 | +11.6% | 31/40 | 9.6e-06 |
| M5 vs M4 | lane_share_50 | -0.0028 | -0.4% | 15/40 | 0.21 |
| M5 vs M4 | head_on_per_task | -0.0065 | -1.1% | 18/40 | 0.26 |
| M5 vs M4 | service_time_mean | -0.1465 | -0.1% | 19/40 | 0.65 |
| M5 vs M4 | wait_fraction | -0.0004 | -0.4% | 20/40 | 0.67 |
| M5-lane vs TP | lane_share_50 | +0.0457 | +7.5% | 39/40 | 5.5e-12 |
| M5-lane vs TP | service_time_mean | +0.6298 | +0.5% | 23/40 | 0.19 |
| M5-lane vs TP | head_on_per_task | -0.6967 | -55.6% | 0/40 | 3.6e-08 |

For reference, Highway (1.2) on the same seeds is in `lanes.md`.

# Results: warehouse_small

Lane metric: `segregation_50`. Tuning seeds 100-104, 20 runs per setting.

## Tuning grid (mean over the tuning runs)

M4: segregation_50 0.049, service 79.7, head-on 0.385.

| mu | delta_dir | segregation_50 | service vs M4 | head-on | wait |
|---:|---:|---:|---:|---:|---:|
| 0.5 | 2 | 0.049 | +0.1% | 0.382 | 0.069 |
| 0.5 | 5 | 0.050 | +0.1% | 0.381 | 0.068 |
| 0.5 | 10 | 0.052 | +0.3% | 0.370 | 0.067 |
| 0.5 | 20 | 0.055 | -0.3% | 0.372 | 0.067 |
| 1 | 2 | 0.051 | +0.2% | 0.365 | 0.069 |
| 1 | 5 | 0.051 | +0.2% | 0.361 | 0.068 |
| 1 | 10 | 0.053 | +0.4% | 0.358 | 0.068 |
| 1 | 20 | 0.053 | -0.2% | 0.366 | 0.066 |
| 2 | 2 | 0.051 | +0.1% | 0.369 | 0.068 |
| 2 | 5 | 0.051 | +0.1% | 0.351 | 0.069 |
| 2 | 10 | 0.052 | +0.1% | 0.354 | 0.064 |
| 2 | 20 | 0.058 | +0.0% | 0.355 | 0.066 |
| 4 | 2 | 0.048 | -0.2% | 0.355 | 0.066 |
| 4 | 5 | 0.053 | +0.6% | 0.331 | 0.065 |
| 4 | 10 | 0.052 | +0.5% | 0.344 | 0.062 |
| 4 | 20 | 0.061 | -0.3% | 0.360 | 0.060 |
| 8 | 2 | 0.054 | +1.0% | 0.347 | 0.073 |
| 8 | 5 | 0.055 | +1.3% | 0.291 | 0.061 |
| 8 | 10 | 0.059 | +1.1% | 0.312 | 0.057 |
| 8 | 20 | 0.068 | -0.2% | 0.331 | 0.054 |
| 16 | 2 | 0.047 | +2.1% | 0.325 | 0.074 |
| 16 | 5 | 0.054 | +3.7% | 0.258 | 0.069 |
| 16 | 10 | 0.059 | +3.8% | 0.275 | 0.056 |
| 16 | 20 | 0.069 | +1.8% | 0.288 | 0.052 |
| 32 | 2 | 0.047 | +3.6% | 0.315 | 0.078 |
| 32 | 5 | 0.052 | +8.3% | 0.242 | 0.082 |
| 32 | 10 | 0.060 | +8.7% | 0.240 | 0.065 |
| 32 | 20 | 0.073 | +4.1% | 0.253 | 0.047 |

Selected by the rules: **M5-lane** = {"lam": 2.0, "delta": 10, "mu": 8, "delta_dir": 20}, **M5-max** = {"lam": 2.0, "delta": 10, "mu": 32, "delta_dir": 20}.

## Test (seeds 0-9, 200 runs, 0 incomplete or conflicting)

| method | segregation_50 | head-on | service | wait | flip rate |
|---|---:|---:|---:|---:|---:|
| TP | 0.049 | 0.687 | 82.8 | 0.053 | 0.502 |
| M4 | 0.047 | 0.390 | 81.3 | 0.072 | 0.502 |
| M5 | 0.048 | 0.360 | 81.1 | 0.069 | 0.496 |
| M5-lane | 0.066 | 0.316 | 81.0 | 0.056 | 0.485 |
| M5-max | 0.067 | 0.250 | 84.5 | 0.048 | 0.469 |

Paired vs M4, 40 pairs, Wilcoxon signed-rank (two-sided).

| comparison | metric | mean difference | % change | first higher | p |
|---|---|---:|---:|---:|---:|
| M5-lane vs M4 | segregation_50 | +0.0190 | +40.6% | 37/40 | 5e-09 |
| M5-lane vs M4 | head_on_per_task | -0.0744 | -19.1% | 1/40 | 4.1e-08 |
| M5-lane vs M4 | service_time_mean | -0.3330 | -0.4% | 18/40 | 0.37 |
| M5-lane vs M4 | wait_fraction | -0.0159 | -22.0% | 0/40 | 1.8e-12 |
| M5-max vs M4 | segregation_50 | +0.0198 | +42.3% | 36/40 | 2.5e-10 |
| M5-max vs M4 | head_on_per_task | -0.1399 | -35.8% | 0/40 | 3.5e-08 |
| M5-max vs M4 | service_time_mean | +3.2368 | +4.0% | 38/40 | 2e-10 |
| M5-max vs M4 | wait_fraction | -0.0248 | -34.3% | 0/40 | 1.8e-12 |
| M5 vs M4 | segregation_50 | +0.0012 | +2.6% | 22/40 | 0.5 |
| M5 vs M4 | head_on_per_task | -0.0302 | -7.7% | 10/40 | 0.00011 |
| M5 vs M4 | service_time_mean | -0.2269 | -0.3% | 19/40 | 0.44 |
| M5 vs M4 | wait_fraction | -0.0037 | -5.1% | 11/40 | 0.0018 |
| M5-lane vs TP | segregation_50 | +0.0171 | +35.1% | 34/40 | 1.2e-07 |
| M5-lane vs TP | service_time_mean | -1.8245 | -2.2% | 5/40 | 4.4e-06 |
| M5-lane vs TP | head_on_per_task | -0.3711 | -54.0% | 0/40 | 3.6e-08 |

For reference, Highway (1.5) on the same seeds is in `lanes_warehouse.md`.
