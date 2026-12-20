#!/bin/bash
# E5.3 (prereg.md sek. 8.8): ./run_e53.sh tune | ./run_e53.sh run [proc]
mkdir -p results/logs results/e53
if [ "$1" = tune ]; then python run_e53.py --phase tune > results/logs/e53_tune.log 2>&1; exit; fi
for N in 2000 5000 10000; do for s in 0 1 2 3 4; do [ -f "results/e53/N${N}_s${s}.json" ] || echo "$N $s"; done; done \
  | xargs -r -P "${2:-2}" -n 2 bash -c 'python run_e53.py --phase run --N $0 --seed $1 > results/logs/e53_N$0_s$1.log 2>&1'
