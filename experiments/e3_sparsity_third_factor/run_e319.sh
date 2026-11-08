#!/bin/bash
# E3.19 (prereg.md sek. 6u): ./run_e319.sh prep | ./run_e319.sh run "<scen…>" "<D…>" [proc]
if [ "$1" = prep ]; then
  for c in "parity 1" "parity 2" "split_masked 1" "split_masked 2"; do echo $c; done | xargs -r -P 4 -n 2 bash -c 'python run_ctx.py --phase prep --scen $0 --D $1 > results/logs/e319_prep_$0_D$1.log 2>&1'
  exit
fi
for sc in $2; do for d in $3; do for s in 0 1 2 3 4; do for o in 0 1; do
  [ -f "results/e319/${sc}_D${d}_H2000_s${s}_o${o}.json" ] || echo "$sc $d $s $o"
done; done; done; done | xargs -r -P "${4:-6}" -n 4 bash -c 'python run_ctx.py --phase run --scen $0 --D $1 --seed $2 --order-seed $3 > results/logs/e319_$0_D$1_s$2_o$3.log 2>&1'
