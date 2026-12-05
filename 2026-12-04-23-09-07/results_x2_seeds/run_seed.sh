#!/bin/sh
# Usage: run_seed.sh SEED — 2x demand trips with this seed, run on both networks (stats only).
s=$1
[ -f oneway_s${s}_stats.xml ] && [ -f base_s${s}_stats.xml ] && exit 0
../../.venv/Scripts/python.exe "$SUMO_HOME/tools/randomTrips.py" -n ../oneway_50.net.xml -o trips_s$s.xml --period 1.0 -b 0 -e 3600 --vehicle-class passenger --prefix veh --seed $s --validate >/dev/null 2>&1
for n in base oneway; do
  sumo -c ../osm.sumocfg -n ../${n}_50.net.xml -r trips_s$s.xml --additional-files ../osm.poly.xml.gz --seed $s --verbose false \
    --duration-log.statistics true --tripinfo-output NUL --statistic-output ${n}_s${s}_stats.xml > ${n}_s$s.log 2>&1 &
done; wait
