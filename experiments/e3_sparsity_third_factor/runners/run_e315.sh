#!/bin/bash
# E3.15 — potwierdzenie (prereg.md sek. 6n, 6p): ./run_e315.sh <mnist|fashion|cifar10f> <kwta|recruit> "<czytniki>" "<N…>" [procesy]
for r in $3; do for n in $4; do for s in 5 6 7 8 9; do for o in 0 1; do
  [ -f "results/e315_$1/$2_${r}_N${n}_s${s}_o${o}.json" ] || echo "$r $n $s $o"
done; done; done; done | \
  xargs -r -P "${5:-16}" -n 4 bash -c "python run_knobs.py --phase run --dataset $1 --out-sub e315_$1 --knob $2 --rule \$0 --N \$1 --seed \$2 --order-seed \$3 > results/logs/e315_$1_$2_\$0_N\$1_s\$2_o\$3.log 2>&1"
