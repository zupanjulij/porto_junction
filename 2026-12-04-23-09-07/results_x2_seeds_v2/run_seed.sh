#!/bin/sh
# Usage: run_seed.sh SEED — base_50 vs oneway_geo (current one-way network) at 2x demand, stats only.
# Trips are generated on oneway_geo, so every trip is drivable on both networks.
s=$1
[ -f oneway_s${s}_stats.xml ] && [ -f base_s${s}_stats.xml ] && exit 0
../../.venv/Scripts/python.exe "$SUMO_HOME/tools/randomTrips.py" -n ../oneway_geo.net.xml -o trips_s$s.xml --period 1.0 -b 0 -e 3600 --vehicle-class passenger --prefix veh --seed $s --validate >/dev/null 2>&1
for n in base oneway; do
  net=../base_50.net.xml; [ $n = oneway ] && net=../oneway_geo.net.xml
  sumo -c ../osm.sumocfg -n $net -r trips_s$s.xml --additional-files ../osm.poly.xml.gz --seed $s --verbose false \
    --duration-log.statistics true --tripinfo-output NUL --statistic-output ${n}_s${s}_stats.xml > ${n}_s$s.log 2>&1 &
done; wait
