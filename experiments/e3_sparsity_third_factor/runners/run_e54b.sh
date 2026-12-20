#!/bin/bash
# E5.4b (prereg.md sek. 8.4): ./run_e54b.sh tune | ./run_e54b.sh run [proc]
mkdir -p results/logs results/e54b
if [ "$1" = tune ]; then python run_e54.py --phase tune_b > results/logs/e54b_tune.log 2>&1; exit; fi
for N in 2000 5000 10000; do for s in 0 1 2 3 4; do [ -f "results/e54b/N${N}_s${s}.json" ] || echo "$N $s"; done; done \
  | xargs -r -P "${2:-2}" -n 2 bash -c 'python run_e54.py --phase run_b --N $0 --seed $1 > results/logs/e54b_N$0_s$1.log 2>&1'
