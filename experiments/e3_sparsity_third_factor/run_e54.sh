#!/bin/bash
# E5.4 (prereg.md sek. 8.3): ./run_e54.sh tune | ./run_e54.sh run [proc]
mkdir -p results/logs results/e54
if [ "$1" = tune ]; then python run_e54.py --phase tune > results/logs/e54_tune.log 2>&1; exit; fi
{ for N in 0 2000; do for s in 0 1 2 3 4 5 6 7 8 9; do echo "$N $s"; done; done; for s in 0 1 2; do echo "10000 $s"; done; } | while read N s; do
  [ -f "results/e54/N${N}_s${s}.json" ] || echo "$N $s"
done | xargs -r -P "${2:-2}" -n 2 bash -c 'python run_e54.py --phase run --N $0 --seed $1 > results/logs/e54_N$0_s$1.log 2>&1'
