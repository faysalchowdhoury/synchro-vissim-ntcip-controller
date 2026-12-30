# synchro-vissim-ntcip-controller

**A signal operations toolkit: Synchro-style timing plan in, emulated NEMA dual-ring controller, corridor performance out.** It parses UTDF files, times all eight phases with ring-barrier, gap-out, max-out, force-off and pedestrian WALK / flashing DON'T WALK logic, optimises offsets, and exposes each controller over NTCIP 1202 (SNMP).

**Study result (4-signal arterial, C = 100 s, 10 evaluation seeds of 1 h):** optimised offsets cut all-movement stop-line delay **21%** (27.5 to 21.7 s/veh) against all offsets at zero. Stops per vehicle **rose 10%** (0.66 to 0.73), because the search minimises delay only.

> **Scope.** The corridor, volumes and timing plan are study inputs written for this project, not an agency export. Nothing here has been run in Synchro, Vissim or MaxTime, or on controller hardware. All results come from the bundled mesoscopic model.

![Dual-ring barrier diagram](assets/fig1_ring_barrier_diagram.png)

![Time-space diagram](assets/fig2_time_space_diagram.png)

![Delay and stops before and after offset optimisation](assets/fig3_delay_vs_offset_optimization.png)

---

## 1. Problem

A retiming project is usually split across tools: Synchro (capacity, splits, offsets), Vissim (operations) and the field controller (NTCIP). Each hand-off can introduce errors: wrong reference phase, sequence, force-off mode or a split too short for pedestrians. This repository puts those steps in one tested code path.

**Study corridor.** Four signals at 0, 420, 820 and 1,350 m, 40 mph, two arterial through lanes, lead-lead protected lefts. Arterial through volume is 930 to 1,050 vph per direction, side-street through 240 to 320 vph, lefts 50 to 100 vph.

## Timing inputs and sources

| Input | Value used | Basis |
|---|---|---|
| Walk | 7 s | MUTCD 11th Ed. §4I.06: at least 7 s (4 s allowed in some conditions) |
| Flashing DON'T WALK, crossing the arterial (φ4, φ8) | 20 s | Assumed 70 ft crossing at 3.5 ft/s (§4I.06) |
| Flashing DON'T WALK, crossing the side street (φ2, φ6) | 14 s | Assumed 48 ft crossing at 3.5 ft/s |
| Buffer after flashing DON'T WALK | yellow + red, at least 5 s | §4I.06: at least 2 s |
| Yellow change | 4.0 s | §4F.17: 3 to 6 s. Kinematic formula with t = 1.0 s, a = 10 ft/s², level grade, 40 mph gives 3.9 s |
| Red clearance, through phases | 2.0 s | §4F.17: not over 6 s. (W + 20 ft) / speed gives 1.2 s (arterial) and 2.0 s (side street at an assumed 30 mph) |
| Red clearance, left turns | 1.0 s | Study assumption |
| Minimum green: arterial / side through / lefts | 15 / 8 / 5 s | Within the typical ranges of FHWA Signal Timing Manual (2008), Table 5-3 |
| Passage time: through / lefts | 3.0 / 2.5 s | Study assumption |
| Saturation flow: through / left | 1800 / 1700 veh/h/lane | Study assumption |
| Volumes, spacing, splits, pedestrian calls (20/h per side-street crossing) | see `examples/`, `configs/` | Study assumptions |

Sources: [MUTCD 11th Edition, Part 4](https://mutcd.fhwa.dot.gov/pdfs/11th_Edition/part4.pdf); [FHWA Traffic Signal Timing Manual, Ch. 5](https://ops.fhwa.dot.gov/publications/fhwahop08024/chapter5.htm) (2008 edition, since replaced by a second edition), which also gives the yellow and red clearance formula.

The yellow value treats the posted 40 mph as the approach speed. With an 85th-percentile speed of 47 mph the same formula gives about 4.5 s.

---

## 2. Architecture

```mermaid
flowchart LR
    U["Synchro UTDF<br/>(Timeplans, Phases, Volume)"] --> P["utdf.py parser<br/>-> IntersectionTiming (Pydantic)"]
    G["corridor.yaml<br/>positions, lanes, speed"] --> C
    P --> C["Corridor model<br/>ring-barrier + cycle validation"]
    C --> B["Bandwidth optimiser<br/>vectorised coordinate descent"]
    C --> D["Delay optimiser<br/>closed-loop, common random numbers"]
    B --> S
    D --> S["Closed-loop meso simulation<br/>NemaController per signal"]
    S --> R["RESULTS.md, time-space diagram,<br/>HCM 7 cross-check"]
    D --> W["write_utdf -> recommended plan<br/>back to Synchro"]
    C --> N["NemaController"]
    N --> A["NTCIP 1202 agent<br/>SNMPv1 / UDP 1161"]
    A <--> M["Central system / snmp-get"]
    N --> V["Vissim COM bridge<br/>SigState per time step"]
    C --> API["FastAPI<br/>/v1/bandwidth /v1/optimize /v1/utdf/parse"]
```

---

## 3. Methodology

### 3.1 Controller (`nema/controller.py`)

Local cycle time is referenced to the begin of green of the coordinated phases 2 and 6:

$$t_c = (t - \text{offset}) \bmod C$$

Each phase has a **fixed force-off** at the end of its programmed green, $FO_p$. A non-coordinated phase:

* starts only if it has a vehicle or pedestrian call and its permissive window is open;
* ends on **gap-out** (passage timer expired after minimum green), **max-out** or **force-off**, whichever comes first.

Coordinated phases rest in green and yield at their force-off only when a conflicting call exists, so unused side-street time returns to the arterial (**early return**). Both rings cross a barrier together. A ring with no demand in a barrier group is served by **dual entry**.

**Pedestrians.** A push-button call is latched until served. The green cannot end until WALK and flashing DON'T WALK have timed. A side-street WALK is served only if it fits before the force-off; otherwise it waits for the next cycle. Coordinated phases time a WALK every green.

### 3.2 Bandwidth

A vehicle entering the first signal eastbound at $\tau$ arrives at signal $k$ at $\tau + x_k/v$. It is in the band if

$$\big(\tau + x_k/v - \text{offset}_k\big) \bmod C \in [s_{2,k},\, e_{2,k}) \quad \forall k,$$

and the EB bandwidth is the measure of such $\tau$ (westbound uses phase 6). The optimiser
maximises $b_{EB}+b_{WB}-0.05\,|b_{EB}-b_{WB}|$ by coordinate descent over a 1-s offset grid.
Each update scores all 100 candidates for one signal as one boolean array operation, with 25
starts in total; the whole corridor optimises in 1.6 s.

### 3.3 Delay-based offset optimisation

Bandwidth ignores volumes and queues. The delay optimiser instead minimises the total
stop-line delay (veh·h) from the closed-loop simulation, by coordinate descent on a 5-s grid
starting from the bandwidth solution. Every candidate is scored on the same two **tuning**
seeds (common random numbers). The study then **evaluates** on ten different seeds.

### 3.4 Closed-loop corridor model (`corridor/meso.py`)

Each lane group is a FIFO vertical queue discharging at saturation headway from 2 s after green onset (waived for vehicles arriving on green) until 2 s into yellow. Queue presence places a call and each arrival is an actuation. Arterial vehicles leave one stop line and reach the next after distance / speed, so offsets matter.

| Measure | Definition |
|---|---|
| Delay | Stop-line queue delay. It excludes deceleration and acceleration, so it is **less than HCM control delay** |
| Stops | Share of vehicles delayed more than 1 s at a signal |
| Green utilization | Departures x saturation headway / displayed green |
| v/c | Served flow / (saturation flow x green share of time) |

### 3.5 HCM cross-check

$$d = d_1\,PF + d_2,\quad d_1=\frac{0.5\,C\,(1-g/C)^2}{1-\min(1,X)\,g/C},\quad PF=\frac{1-P}{1-g/C},\quad
d_2 = 900T\Big[(X-1)+\sqrt{(X-1)^2+\tfrac{8kIX}{cT}}\Big]$$

using the simulated average green and share of arrivals on green ($P$).

---

## 4. Results

Full report: [`results/main_street/RESULTS.md`](results/main_street/RESULTS.md). Mean ± 95% CI over 10 seeds (1 h after a 5 min warm-up); percentages are against the zero-offset plan.

| Plan | Offsets 101 to 104 (s) | EB band | WB band |
|---|---|---|---|
| Before (simultaneous) | 0 / 0 / 0 / 0 | 0 s | 0 s |
| Max bandwidth | 0 / 12 / 45 / 72 | 35 s | 0 s |
| After (minimum delay) | 0 / 40 / 45 / 90 | 18 s | 10 s |

| Metric | Before | Max bandwidth | After | After, pretimed |
|---|---|---|---|---|
| All-movement delay (s/veh) | 27.5 ± 0.3 | 25.4 (-8%) | **21.7 (-21%)** | 24.5 (-11%) |
| Stops per vehicle per signal | 0.66 ± 0.01 | 0.65 (-2%) | 0.73 (+10%) | 0.80 (+21%) |
| EB delay per trip (s) | 90.5 ± 1.7 | 27.9 (-69%) | 57.8 (-36%) | 80.7 (-11%) |
| WB delay per trip (s) | 93.0 ± 1.8 | 136.6 (+47%) | 58.3 (-37%) | 76.5 (-18%) |
| EB stops per trip | 2.25 ± 0.04 | 1.16 (-48%) | 2.70 (+20%) | 3.20 (+42%) |
| WB stops per trip | 2.33 ± 0.05 | 3.37 (+44%) | 2.62 (+12%) | 2.97 (+27%) |
| Arterial arrivals on green | 0.50 | 0.54 | 0.60 | 0.49 |
| Side-street delay (s/veh) | 35.2 ± 0.5 | 35.5 (n.s.) | 35.6 (n.s.) | 32.4 (-8%) |
| Green utilization | 0.61 | 0.61 | 0.61 | 0.61 |
| Highest lane-group v/c | 0.86 | 0.87 | 0.87 | 0.83 |

**Engineering reading.**

* **Widest band is not least delay.** Maximising bandwidth gives a 35 s eastbound wave and no westbound band, and westbound trip delay rises 47%.
* **Delay and stops disagree.** The minimum-delay plan lowers delay in both directions but adds stops. An agency that weights stops (fuel, rear-end crash exposure) should use a combined objective; that is not implemented here.
* **Actuation helps.** With the same offsets, pretimed control is 2.8 s/veh worse.
* **HCM agreement.** On coordinated phases HCM and simulated delay differ by 0.1 to 5.7 s. Side-street HCM values are 4 to 7 s higher, consistent with HCM including random overflow delay.

### 4.1 Performance (Windows laptop, Python 3.12)

| Operation | Measured |
|---|---|
| Controller tick (actuated, 8 phases, pedestrians) | about 10 µs |
| Bandwidth optimisation, 4 signals, 25 starts | 2.3 s |
| SNMP GET, 3 varbinds, loopback (n = 2,000) | p50 0.61 ms, p99 1.7 ms |

---

## 5. NTCIP 1202 agent

Objects served (asc node 1.3.6.1.4.1.1206.4.2.1): `phaseWalk`, `phasePedestrianClear`, `phaseMinimumGreen`, `phasePassage`,
`phaseMaximum1`, `phaseYellowChange`, `phaseRedClear` (read-write, validated against
ring-barrier rules; an illegal value returns `badValue`), and `phaseStatusGroupReds/Yellows/Greens/DontWalks/PedClears/Walks`
(read-only bitmasks). GET, GETNEXT and SET are supported. The write community is required for SET,
and wrong-community requests are dropped, as SNMPv1 agents do.

```bash
ntcip-ctrl agent --int-id 101 --port 1161          # terminal 1
ntcip-ctrl snmp-get --port 1161 --polls 20         # terminal 2: live greens/yellows
```

Check the OID suffixes against the vendor MIB before connecting to real hardware.

---

## 6. Repository layout

```
src/ntcip_ctrl/
  timing/     models.py, utdf.py, schedule.py, hcm.py, corridor_config.py
  nema/       controller.py (dual-ring actuated-coordinated state machine)
  corridor/   bandwidth.py, delay_opt.py, meso.py
  ntcip/      ber.py, mib.py, agent.py
  vissim/     bridge.py (COM software-in-the-loop, untested)
  services/   study.py, report.py, figures.py
  api/        app.py (FastAPI)
  cli.py
assets/  configs/  examples/  results/  tests/  docker/
```

## 7. Run it locally

Python 3.11 or newer.

```bash
python -m venv .venv
.venv\Scripts\activate            # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt && pip install --no-deps -e .
pytest                            # 27 tests
ntcip-ctrl study --workers 4      # optimise offsets, simulate 4 plans x 10 seeds (a few minutes)
ntcip-ctrl figures                # rebuild assets/*.png
ntcip-ctrl parse-utdf examples/main_street_existing.utdf.csv
docker compose -f docker/docker-compose.yml up --build   # API and SNMP agents
```

## 8. Limitations

* Not validated against Synchro, Vissim, MaxTime, field counts or hardware. The UTDF reader and writer cover only the records used here.
* Vertical queues: no spillback, lane changing or turning flows feeding downstream links; right turns are dropped.
* Fixed force-offs only. No floating force-offs, walk rest, lead pedestrian interval, transition or preemption.
* One demand period and one common cycle; splits are inputs and are not optimised.
* The offset search is a coordinate descent on a 5 s grid, so it can stop at a local optimum.

## License

MIT
