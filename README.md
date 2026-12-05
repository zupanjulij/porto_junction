# Porto junction: one-way Rua de Diogo Botelho

A SUMO 1.29 traffic study of a neighbourhood in Porto (bbox `-8.681,41.146 – -8.653,41.161`), built with the OSM Web Wizard.
Question: what happens to traffic if a ~530 m stretch of **Rua de Diogo Botelho** becomes one-way?

## Scenario

| Network | Description |
|---|---|
| `base_50.net.xml` | Original network (1342 edges, 21 traffic lights) |
| `oneway_50.net.xml` | Same, with the forward direction of Rua de Diogo Botelho removed between nodes `428215793` and `90379618`: 12 edges, 43 connections. The reverse direction stays. |

![Overview: removed direction and main detour](docs/overview.png)

Both networks have every edge faster than 50 km/h capped at 50 km/h (275 edges in the base network, 263 in the one-way one). Without a `maxspeed` tag, OSM primary and secondary roads defaulted to 100 km/h, which is unrealistic for central Porto. See `cap_speed.py`.

Demand: random passenger trips over 1 hour (`randomTrips.py --validate`), generated on the one-way network so that every trip can run on both networks. Each pair of runs uses the same trips and the same SUMO seed.

## Results

### Normal demand (1×, 1,800 trips/h, 1 seed)

| Mean per trip | base | one-way | diff |
|---|---|---|---|
| Duration | 187.1 s | 190.3 s | +3.2 s (+1.7%) |
| Route length | 1,621 m | 1,645 m | +24 m |
| Waiting time | 7.1 s | 7.2 s | +0.1 s |

21% of trips are rerouted. On average they drive 114 m further and take 12 s longer. Most diverted traffic moves to Rua de Bartolomeu Velho. At this demand the one-way scheme only adds detour distance.

### Busy demand (2×, 3,600 trips/h, 100 seeds)

| Mean per trip | base | one-way | diff (95% CI) | one-way better |
|---|---|---|---|---|
| Duration | 228.6 s | 208.6 s | **−20.0 ± 5.6 s (−8.7%)** | 78/100 |
| Waiting time | 39.4 s | 20.8 s | −18.6 ± 4.6 s (−47%) | 86/100 |
| Time loss | 79.6 s | 59.2 s | −20.4 ± 5.1 s (−26%) | 85/100 |
| Teleports | 20.0 | 7.2 | −12.9 ± 4.4 (−64%) | 73/100 |

The one-way network is faster and much more stable. The base network gridlocks heavily (>20 teleports) in 33/100 seeds; the one-way network in 11/100. Mean trip duration in the worst 10% of seeds is 274 s for base and 228 s for one-way. In 22 seeds the one-way network is slower, by up to 32 s (worst: seed 1).

Screenshots from sumo-gui at t = 30 min, 2× demand, seed 10 (one of the seeds where base jams). Vehicles are coloured by speed: red = stopped, green = moving.

| Base | One-way |
|---|---|
| ![base at t=1800](docs/base_t1800.png) | ![one-way at t=1800](docs/oneway_t1800.png) |

In the base network a queue builds along Rua de Diogo Botelho and backs up into the side street to the south. With the one-way scheme the same corridor flows.

### Overloaded (3×, 5,374 trips/h, 1 seed)

Both networks gridlock (base: 722 teleports, mean trip 1,056 s; one-way: 610 teleports, 917 s). This isn't a meaningful comparison. It only shows the network's capacity is somewhere between 2× and 3×.

### Conclusion

The one-way scheme **costs ~2% at normal traffic but saves ~9% at busy traffic**, mainly by preventing gridlock. It doesn't eliminate jams: some traffic patterns create a new bottleneck in the one-way network.

## Caveats

- Trips are generated on the one-way network, so no trip starts or ends on the removed direction. This slightly understates the cost of the scheme.
- Random demand, not real counts. Speeds are capped at 50 km/h.
- 1× and 3× results are from a single seed.

## Layout

```
2026-12-04-21-50-33/        first wizard run (small bbox, original network)
2026-12-04-23-09-07/        main study
  base.net.xml, oneway.net.xml        hand-edited networks (OSM default speeds)
  base_50.net.xml, oneway_50.net.xml  speed-capped networks used for results
  cap_speed.py                        writes the speed-cap edge patch
  oneway.trips.xml / _x2 / _x3        1x / 2x / 3x demand
  results/  results_x2/  results_x3/  stats per run (tripinfos/edgeData are gitignored)
  results_x2_seeds/                   100-seed runs, run_seed.sh, summary_100.csv
docs/                       README images; plot_overview.py redraws overview.png
```

## Reproduce

Requires SUMO 1.29 (`SUMO_HOME` set) and Python. From `2026-12-04-23-09-07/`:

```sh
# speed-capped networks
python cap_speed.py base.net.xml base_cap.edg.xml
netconvert -s base.net.xml -e base_cap.edg.xml -o base_50.net.xml --no-turnarounds true --offset.disable-normalization true --output.street-names true
# (same for oneway)

# one run
sumo -c osm.sumocfg -n base_50.net.xml -r oneway_x2.trips.xml --additional-files osm.poly.xml.gz \
     --tripinfo-output results_x2/base_tripinfos.xml --statistic-output results_x2/base_stats.xml

# 100 seeds (from results_x2_seeds/, 4 seeds in parallel)
seq 1 100 | xargs -P 4 -I{} sh run_seed.sh {}
```
