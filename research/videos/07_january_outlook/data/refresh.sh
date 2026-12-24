#!/bin/bash
# Run on recording day: bash refresh.sh YYYYMMDD   (newest day whose NOAA run is complete: usually yesterday)
# Then compare with the lines marked with the timer in SCRIPT.md: sections 1 (December so far), 4 (1 of 31) and 5 (vortex: 15 of 31).
cd "$(dirname "$0")"; D=${1:?give the run date, e.g. 20261224}
python3 eccc_fetch.py --fresh | head -14
echo "--- December so far (edit the end date inside december_now.py)"; python3 december_now.py
echo "--- Prairie week 10+ below normal by 16 January"; python3 gefs_backtest.py $D 20270117
echo "--- polar vortex"; python3 gefs_vortex.py $D 48 | tail -12
