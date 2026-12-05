#!/bin/sh
# Usage: run_seed.sh SCENARIO SEED [SCALE]   (run from demand/; SCENARIO = am | pm; SCALE default 1 = 3600 trips/h)
# Directional demand: od_SCENARIO.xml via od2trips + local random background (1440/h at scale 1, generated on oneway_geo).
# Runs base_50 and oneway_geo with identical trips; writes results_od/SCENARIO_xSCALE/{base,oneway}_sSEED_stats.xml
sc=$1; s=$2; k=${3:-1}; out=../results_od/${sc}_x$k; mkdir -p $out
[ -f $out/base_s${s}_stats.xml ] && [ -f $out/oneway_s${s}_stats.xml ] && exit 0
period=$(../../.venv/Scripts/python.exe -c "print(2.5/$k)")
od2trips -n taz.xml -z od_$sc.xml --scale $k --seed $s --prefix od --different-source-sink --departlane best --departspeed max -o $out/od_s$s.xml >/dev/null 2>&1
../../.venv/Scripts/python.exe "$SUMO_HOME/tools/randomTrips.py" -n ../oneway_geo.net.xml -o $out/bg_s$s.xml --period $period -b 0 -e 3600 --vehicle-class passenger --prefix bg --seed $s --validate >/dev/null 2>&1
for n in base oneway; do
  net=../base_50.net.xml; [ $n = oneway ] && net=../oneway_geo.net.xml
  sumo -c ../osm.sumocfg -n $net -r $out/od_s$s.xml,$out/bg_s$s.xml --additional-files ../osm.poly.xml.gz --seed $s --verbose false \
    --duration-log.statistics true --tripinfo-output NUL --statistic-output $out/${n}_s${s}_stats.xml > $out/${n}_s$s.log 2>&1 &
done; wait
