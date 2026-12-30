# Retiming study: `main_street`

Common cycle 100 s, progression speed 40 mph, seeds 11, 23, 37, 41, 59, 67, 73, 89, 97, 101 (common random numbers; paired t-tests vs. existing actuated-coordinated operation). 1 h analysis after 5 min warm-up.

## Progression bandwidth

| Plan | Offsets (s) | EB band | WB band | Efficiency |
|---|---|---|---|---|
| Existing (simultaneous) | 0, 0, 0, 0 | 0.0 s | 0.0 s | 0% |
| Max bandwidth (MAXBAND-style) | 0, 12, 45, 72 | 35.0 s | 0.0 s | 18% |
| Min total delay (simulation-based) | 0, 40, 45, 90 | 18.4 s | 10.4 s | 14% |

Delay optimiser: 117 closed-loop evaluations on tuning seeds 1001-1002 (disjoint from the evaluation seeds below).

## Operations (mean ± 95% CI over seeds)

| Metric | Existing (simultaneous), actuated-coord. | Max-bandwidth offsets, actuated-coord. | Min-delay offsets, actuated-coord. | Min-delay offsets, pretimed |
|---|---|---|---|---|
| EB arterial delay per trip (s) | 90.5 ± 1.7 | 27.9 ± 0.8 (-69%, p <0.001) | 57.8 ± 2.3 (-36%, p <0.001) | 80.7 ± 1.4 (-11%, p <0.001) |
| WB arterial delay per trip (s) | 93.0 ± 1.8 | 136.6 ± 2.1 (+47%, p <0.001) | 58.3 ± 2.2 (-37%, p <0.001) | 76.5 ± 1.7 (-18%, p <0.001) |
| EB stops per trip | 2.25 ± 0.04 | 1.16 ± 0.03 (-48%, p <0.001) | 2.70 ± 0.07 (+20%, p <0.001) | 3.20 ± 0.02 (+42%, p <0.001) |
| WB stops per trip | 2.33 ± 0.05 | 3.37 ± 0.03 (+44%, p <0.001) | 2.62 ± 0.04 (+12%, p <0.001) | 2.97 ± 0.02 (+27%, p <0.001) |
| Arterial arrivals on green (share) | 0.50 ± 0.00 | 0.54 ± 0.01 (+9%, p <0.001) | 0.60 ± 0.01 (+21%, p <0.001) | 0.49 ± 0.00 (-0%, p 0.359) |
| Side-street delay (s/veh) | 35.2 ± 0.5 | 35.5 ± 0.7 (+1%, p 0.384) | 35.6 ± 0.5 (+1%, p 0.332) | 32.4 ± 0.5 (-8%, p <0.001) |
| Arterial left-turn delay (s/veh) | 56.6 ± 2.4 | 57.3 ± 2.2 (+1%, p 0.139) | 57.1 ± 1.8 (+1%, p 0.473) | 54.9 ± 2.3 (-3%, p 0.003) |
| All-movement stop-line delay (s/veh) | 27.5 ± 0.3 | 25.4 ± 0.3 (-8%, p <0.001) | 21.7 ± 0.3 (-21%, p <0.001) | 24.5 ± 0.3 (-11%, p <0.001) |
| All-movement stops per vehicle per signal | 0.66 ± 0.01 | 0.65 ± 0.00 (-2%, p 0.003) | 0.73 ± 0.01 (+10%, p <0.001) | 0.80 ± 0.00 (+21%, p <0.001) |
| Green utilization (used / displayed green) | 0.61 ± 0.00 | 0.61 ± 0.00 (+0%, p 0.932) | 0.61 ± 0.00 (-0%, p 0.620) | 0.61 ± 0.00 (+1%, p <0.001) |
| Highest lane-group v/c | 0.86 ± 0.02 | 0.87 ± 0.02 (+0%, p 0.111) | 0.87 ± 0.02 (+0%, p 0.235) | 0.83 ± 0.01 (-4%, p <0.001) |
| All-movement LOS (stop-line delay) | C | C | C | C |

## HCM 7 cross-check (min-delay offsets, actuated-coordinated)

HCM delay uses the simulated average green and, for coordinated phases, the simulated share of arrivals on green in the progression factor. Simulated delay is stop-line queue delay only (no acceleration/deceleration delay), so it should sit somewhat below HCM.

| Int | Phase | v (vph) | avg green (s) | v/c | P on green | HCM delay (LOS) | Sim delay |
|---|---|---|---|---|---|---|---|
| 101 | 2 | 1039 | 40.8 | 0.71 | 0.41 | 27.3 (C) | 25.6 |
| 101 | 6 | 920 | 41.3 | 0.62 | 0.56 | 19.5 (B) | 15.9 |
| 101 | 4 | 286 | 25.7 | 0.62 | 0.26 | 38.9 (D) | 33.2 |
| 101 | 8 | 276 | 26.7 | 0.57 | 0.28 | 36.6 (D) | 31.7 |
| 102 | 2 | 1049 | 56.5 | 0.52 | 0.57 | 14.0 (B) | 13.4 |
| 102 | 6 | 932 | 55.5 | 0.47 | 0.84 | 5.6 (A) | 5.0 |
| 102 | 4 | 234 | 24.1 | 0.54 | 0.25 | 37.8 (D) | 33.7 |
| 102 | 8 | 256 | 24.1 | 0.59 | 0.23 | 39.4 (D) | 34.5 |
| 103 | 2 | 1044 | 44.0 | 0.66 | 0.79 | 10.6 (B) | 10.5 |
| 103 | 6 | 936 | 44.5 | 0.58 | 0.33 | 26.7 (C) | 21.0 |
| 103 | 4 | 250 | 25.1 | 0.55 | 0.26 | 37.3 (D) | 33.2 |
| 103 | 8 | 283 | 24.7 | 0.64 | 0.25 | 40.4 (D) | 33.9 |
| 104 | 2 | 1045 | 51.5 | 0.56 | 0.79 | 8.6 (A) | 8.0 |
| 104 | 6 | 935 | 52.1 | 0.50 | 0.51 | 16.7 (B) | 16.4 |
| 104 | 4 | 321 | 26.6 | 0.67 | 0.27 | 40.1 (D) | 33.6 |
| 104 | 8 | 298 | 26.6 | 0.62 | 0.28 | 38.3 (D) | 32.3 |

![Time-space diagram](figures/time_space.png)
