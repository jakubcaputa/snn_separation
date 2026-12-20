#!/bin/bash
# E5.2e (prereg.md sek. 8.9): ./run_e52e.sh tune "<zbiory>" | ./run_e52e.sh run "<zbiory>" [proc]
mkdir -p results/logs results/e52e
if [ "$1" = tune ]; then
  for d in $2; do echo $d; done | xargs -r -P 2 -n 1 bash -c 'python run_e52e.py --phase tune --dataset $0 > results/logs/e52e_tune_$0.log 2>&1'; exit
fi
for d in $2; do for s in 0 1 2 3 4 5 6 7 8 9; do for o in 0 1; do
  [ -f "results/e52e/${d}_s${s}_o${o}.json" ] || echo "$d $s $o"
done; done; done | xargs -r -P "${3:-3}" -n 3 bash -c 'python run_e52e.py --phase run --dataset $0 --seed $1 --order $2 > results/logs/e52e_$0_s$1_o$2.log 2>&1'
