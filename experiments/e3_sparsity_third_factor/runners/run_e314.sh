#!/bin/bash
# E3.14 — sieci głębokie (prereg.md sek. 6o): ./run_e314.sh prep | ./run_e314.sh run "<D…>" "<H…>" [procesy]
LOSSES="ce masked"
if [ "$1" = prep ]; then
  for l in $LOSSES; do for d in 1 2 3; do for h in 500 2000 5000; do echo "$l $d $h"; done; done; done | \
    xargs -r -P "${2:-6}" -n 3 bash -c 'python run_deep.py --phase prep --loss $0 --D $1 --H $2 > results/logs/e314_prep_$0_D$1_H$2.log 2>&1'
  exit
fi
for l in $LOSSES; do for d in $2; do for h in $3; do for s in 0 1 2 3 4; do for o in 0 1; do
  [ -f "results/e314/${l}_D${d}_H${h}_s${s}_o${o}.json" ] || echo "$l $d $h $s $o"
done; done; done; done; done | \
  xargs -r -P "${4:-6}" -n 5 bash -c 'python run_deep.py --phase run --loss $0 --D $1 --H $2 --seed $3 --order-seed $4 > results/logs/e314_$0_D$1_H$2_s$3_o$4.log 2>&1'
