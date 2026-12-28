#!/bin/bash
# The newest NOAA forecast through every calculation of the long version, ending with the spoken sentences that are no longer true.
# refresh_long.sh YYYYMMDD cities   temperatures of the 13 cities + the check of every spoken number (about a minute)
# refresh_long.sh YYYYMMDD maps     the maps, the 78 towns and the "big H" test, in the background if possible (a few minutes)
set -e
R=$1; W=/tmp/claude-0/s/796822948610/scratchpad; WX=$W/wxnow/data; SP=$W/vid5; O=/home/user/Youtube-Channel-3/research/videos; D=$O/08_january_cold/data; B=$O/08_january_cold/video/build
I=${R:0:4}-${R:4:2}-${R:6:2}
if [ "$2" = cities ]; then
  c=$(curl -s -m 20 -o /dev/null -w '%{http_code}' -I "https://noaa-gefs-pds.s3.amazonaws.com/gefs.$R/00/atmos/pgrb2ap5/gep30.t00z.pgrb2a.0p50.f840.idx"); [ "$c" = 200 ] || { echo "the $R forecast does not reach day 35 yet ($c)"; exit 1; }
  mkdir -p $WX/full; cd $WX/full; python3 $O/07_january_outlook/data/gefs_cities.py $R 35 > $R.log; grep fields $R.log
  python3 - "$WX/full/t2m_$R.json" "$D/gefs_cities_$R.json" <<'P'
import json, sys
a = json.load(open(sys.argv[1])); json.dump({k: [round(x, 2) for x in v] for k, v in a.items() if len(v) == 31 and k.split("|")[1] <= "2027-01-31"}, open(sys.argv[2], "w")); print("cities saved")
P
  cd $D; [ -f other_places_$R.json ] || cp other_places_20261227.json other_places_$R.json      # until "maps" has run, the towns are still those of 27 December
  python3 odds_by_run.py | cut -c1-420 | tail -3; python3 cold_weeks.py gefs_cities_$R.json; echo "--- spoken sentences that are not true with this forecast (sentences about 22-27 December stay as they are):"; python3 check_script.py $R | grep "^WRONG" | cut -c1-420 || true
fi
if [ "$2" = maps ]; then
  cd $B; E=$(python3 -c "import datetime as d; a=d.date.fromisoformat('$I'); print(min(d.date(2027,1,31), a+d.timedelta(34)))"); python3 data_grid.py $R $I $E; (cd $D; RUN=$R python3 what_flips_it.py fetch HGT; RUN=$R python3 what_flips_it.py fetch PRMSL; (RUN=$R python3 what_flips_it.py test; RUN=$R python3 what_flips_it.py mild) > what_flips_it_$R.txt; rm -f other_places_$R.json; python3 other_places.py run $R > other_places_$R.txt)
  echo $R > $SP/run.txt; python3 data_anom.py $R | tail -2; python3 data_charts.py | cut -c1-300; rm -f $SP/assets/plate_month.png $SP/assets/plate_any_first24.png $SP/assets/plate_any_first26.png; python3 data_fields.py | cut -c1-300; python3 data_long.py | cut -c1-300; cd $D; python3 check_script.py $R | grep "^WRONG\|checks," | cut -c1-420
fi
