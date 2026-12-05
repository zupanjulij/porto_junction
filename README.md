# Porto junction: one-way Rua de Diogo Botelho

A SUMO 1.29 traffic study of a neighbourhood in Porto (bbox `-8.681,41.146 – -8.653,41.161`), built with the OSM Web Wizard.
Question: what happens to traffic if the stretch of **Rua de Diogo Botelho** from Praça do Império to Rua Fernão Lopes becomes one-way, eastbound?

## Scenario

| Network | Description |
|---|---|
| `base_50.net.xml` | Original network (1342 edges, 21 traffic lights) |
| `oneway_geo.net.xml` | **One-way network.** The westbound direction of Diogo Botelho is removed from Praça do Império to the east Rua Fernão Lopes node `428215781`: 13 edges, ~570 m. East of Fernão Lopes, Diogo Botelho stays two-way. |

![Overview: removed direction and main detour](docs/overview.png)

Both networks have every edge faster than 50 km/h capped at 50 km/h. Without a `maxspeed` tag, OSM primary and secondary roads defaulted to 100 km/h, which is unrealistic for central Porto. See `cap_speed.py`.

### Junction geometry in the one-way network

`oneway_geo.net.xml` is built from `oneway_50.net.xml` (the first one-way version: deletion only) by `build_oneway_geo.sh`:

- **One-way lanes centred** (`oneway_geo.edg.xml`). After the deletion, the remaining lanes still sat right of the road axis as half of a two-way road, and junction shapes followed that. They now use `spreadType="center"`.
- **Westbound stub removed between the two Fernão Lopes nodes** (`734260451#0`, 80 m). After the deletion, its only movement was a U-turn. Westbound traffic now turns right into Fernão Lopes at the east node.
- **Both Fernão Lopes lanes turn left onto Diogo Botelho** (`oneway_geo.con.xml`). In OSM the approach is `turn:lanes=left|right`, and the right turn (onto westbound Diogo Botelho) no longer exists.

The junctions at Padre Luís Cabral and Gomes Eanes de Azurara keep their original layout. Cabral only gets the centred lanes; at Azurara, Diogo Botelho is still two-way.

![Fernão Lopes junction before/after](docs/fernao_lopes_before_after.png)

### Demand

Random passenger trips over 1 hour (`randomTrips.py --validate`), generated on the one-way network so that every trip can run on both networks. Each pair of runs uses the same trips and the same SUMO seed.

## Results

### Busy demand (2×, 3,600 trips/h, 100 seeds)

| Mean per trip | base | one-way | diff (95% CI) | one-way better |
|---|---|---|---|---|
| Duration | 227.4 s | 209.3 s | **−18.0 ± 4.6 s (−7.9%)** | 83/100 |
| Waiting time | 38.5 s | 21.3 s | −17.2 ± 3.8 s (−45%) | 91/100 |
| Time loss | 79.6 s | 59.8 s | −18.8 ± 4.2 s (−24%) | 90/100 |
| Teleports | 19.1 | 7.8 | −11.4 ± 3.4 (−59%) | 74/100 |

The one-way network is faster and much more stable:

- The base network gridlocks heavily (>20 teleports) in 36/100 seeds; the one-way network in 13/100.
- Mean trip duration in the worst 10% of seeds is 266 s for base and 227 s for one-way.
- In 17 seeds the one-way network is slower, by up to 25 s (worst: seed 11).

The first one-way version (`oneway_50`, without the junction fixes) gave a similar average (−20.0 ± 5.6 s) but was better in only 78/100 seeds, with a worst case of +32 s. Those runs used a different trip set, so the two versions aren't directly paired. Results: `results_x2_seeds/` (old), `results_x2_seeds_v2/` (current).

Screenshots from sumo-gui at t = 30 min, 2× demand, seed 63 (base 280 s vs one-way 200 s per trip). Vehicles are coloured by speed: red = stopped, green = moving.

| Base | One-way |
|---|---|
| ![base at t=1800](docs/base_t1800.png) | ![one-way at t=1800](docs/oneway_t1800.png) |

In the base network queues build on the side streets south of Diogo Botelho near Padre Luís Cabral and at the east edge of the view. With the one-way scheme the area flows.

### Directional commuter demand (100 seeds per scenario)

Instead of uniform random trips, traffic flows between zones (`demand/`):

| Zone | Edges |
|---|---|
| **Porto** (east) | boundary entries/exits: Rua de Diogo Botelho, Rua das Condominhas, Rua do Ouro |
| **Matosinhos** (north-west) | Avenida do Brasil (coast road) |
| **Foz** (west) | 298 interior streets west of x = 1000 m (Passeio Alegre, Molhe, Gondarém, …) |

Trips per hour before scaling. The 40/20/40 split is peak direction / reverse / local random background.

| | Morning (westbound) | Evening (eastbound) |
|---|---|---|
| Porto → Foz | 960 | 480 |
| Porto → Matosinhos | 480 | 240 |
| Foz → Porto | 480 | 960 |
| Matosinhos → Porto | 240 | 480 |
| Local random background | 1,440 | 1,440 |

At the full 3,600 trips/h the network is overloaded (mean trip 440–630 s), because directional trips cross the whole area: 2.6 km vs 1.6 km for random trips. Results use **×0.7 = 2,520 trips/h**, the same "busy, jams starting" level as the random 2× runs.

| One-way minus base, per trip | Morning (Porto → Foz/Matosinhos) | Evening (back to Porto) |
|---|---|---|
| Duration, mean (95% CI) | −2.2 ± 6.4 s (−0.7%) | −2.6 ± 3.8 s (−0.9%) |
| Duration, median | **+4.9 s** | +0.1 s |
| One-way faster | **31/100** seeds | 49/100 seeds |
| Waiting time | −4.9 ± 5.1 s (−12%), median +1.0 s | **−4.1 ± 3.0 s (−12%)**, better in 76/100 |
| Route length | +31 m (+1.2%) | +24 m (+0.9%) |
| Seeds with >20 teleports | base 4, one-way 1 | base 1, one-way 1 |

With commuter-direction traffic the one-way scheme's advantage mostly disappears:

- **Morning:** the scheme removes exactly the westbound direction most people need. A typical morning is ~5 s (1.7%) slower, and one-way loses 69/100 seeds. It only protects against rare severe base jams (worst seed 470 s vs 371 s).
- **Evening:** the peak matches the one-way direction. Waiting drops 12% (better in 76/100 seeds), but the detour cancels it out, so trip times are unchanged.

With random traffic the gain (−8%) came largely from removing cross-traffic conflicts on Diogo Botelho. When traffic mainly flows one way, those matter less and the lost direction costs more.

Avenida da Boavista is cut off at the north edge of this network, so westbound commuters can only use Diogo Botelho, Condominhas or the riverside. In reality much of this traffic would use Boavista, so the morning cost is probably overstated.

### Normal and overloaded demand (first one-way version, 1 seed each)

These runs used `oneway_50` (before the junction fixes) and haven't been repeated.

- **1× (1,800 trips/h):** one-way is slightly slower: 190.3 s vs 187.1 s per trip (+1.7%). 21% of trips are rerouted, driving 114 m further on average. Most diverted traffic moves to Rua de Bartolomeu Velho.
- **3× (5,374 trips/h):** both networks gridlock (600–700 teleports, mean trips of 900–1,050 s). The network's capacity is somewhere between 2× and 3×.

### Conclusion

With random traffic, the one-way scheme **costs ~2% at normal traffic but saves ~8% at busy traffic**, mainly by preventing gridlock: waiting time roughly halves. It doesn't eliminate jams: in 17/100 seeds the one-way network is slower.

With directional commuter traffic the benefit mostly disappears. Mornings toward Foz/Matosinhos are typically ~2% slower; evenings back to Porto have 12% less waiting but the same trip times. Whether the scheme pays off depends on how much of the real traffic is commuter flow versus local cross traffic.

## Caveats

- Trips are generated on the one-way network, so no trip starts or ends on the removed direction. This slightly understates the cost of the scheme.
- Random or assumed zone-to-zone demand, not real counts. Speeds are capped at 50 km/h.
- Avenida da Boavista, the main Porto–Foz–Matosinhos road, is outside this network.
- 1× and 3× results are from a single seed and the first one-way version.

## Layout

```
2026-12-04-21-50-33/        first wizard run (small bbox, original network)
2026-12-04-23-09-07/        main study
  base.net.xml, oneway.net.xml        hand-edited networks (OSM default speeds)
  base_50.net.xml, oneway_50.net.xml  speed-capped networks
  oneway_geo.net.xml                  current one-way network (oneway_50 + junction fixes)
  build_oneway_geo.sh                 rebuilds it from oneway_geo.edg.xml / oneway_geo.con.xml
  cap_speed.py                        writes the speed-cap edge patch
  oneway.trips.xml / _x2 / _x3        1x / 2x / 3x demand (first one-way version)
  results/  results_x2/  results_x3/  stats per run (tripinfos/edgeData are gitignored)
  results_x2_seeds/                   100 seeds, base vs oneway_50
  results_x2_seeds_v2/                100 seeds, base vs oneway_geo (current)
  demand/                             zones (make_taz.py -> taz.xml), OD matrices od_am/od_pm.xml, run_seed.sh
  results_od/am_x0.7/, pm_x0.7/       100 seeds each, directional demand at x0.7
docs/                       README images; plot_overview.py redraws overview.png
```

## Reproduce

Requires SUMO 1.29 (`SUMO_HOME` set) and Python. From `2026-12-04-23-09-07/`:

```sh
# speed-capped networks
python cap_speed.py base.net.xml base_cap.edg.xml
netconvert -s base.net.xml -e base_cap.edg.xml -o base_50.net.xml --no-turnarounds true --offset.disable-normalization true --output.street-names true
# (same for oneway)

# current one-way network
sh build_oneway_geo.sh

# 100 seeds (from results_x2_seeds_v2/, 4 seeds in parallel); per-seed trips are regenerated from the seed
seq 1 100 | xargs -P 4 -I{} sh run_seed.sh {}

# directional demand (from demand/): zones, then 100 seeds per scenario at x0.7
python make_taz.py
for sc in am pm; do for s in $(seq 1 100); do echo "$sc $s 0.7"; done; done | xargs -P 4 -L 1 sh run_seed.sh
```
