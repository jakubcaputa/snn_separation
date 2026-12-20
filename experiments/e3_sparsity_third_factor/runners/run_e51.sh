#!/bin/bash
# E5.0 + E5.1 (prereg.md sek. 8.0, 8.1): ./run_e51.sh tune | ./run_e51.sh e50 | ./run_e51.sh run "<T…>" [proc]
mkdir -p results/logs results/e51 results/e50
case "$1" in
tune) python run_e51.py --phase tune --tasks 10 > results/logs/e51_tune_T10.log 2>&1 ;;
tune_ext) python run_e51.py --phase tune_ext --tasks 10 > results/logs/e51_tune_ext_T10.log 2>&1 ;;
e50)  python run_e50.py > results/logs/e50.log 2>&1 ;;
run)
  for t in $2; do for s in 0 1 2 3 4 5 6 7 8 9; do for o in 0 1; do
    [ -f "results/e51/T${t}_s${s}_o${o}.json" ] || echo "$t $s $o"
  done; done; done | xargs -r -P "${3:-8}" -n 3 bash -c 'python run_e51.py --phase run --tasks $0 --seed $1 --order $2 > results/logs/e51_T$0_s$1_o$2.log 2>&1' ;;
esac
