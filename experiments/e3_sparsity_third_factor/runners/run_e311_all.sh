#!/bin/bash
# E3.11 — potwierdzenie na sieciach 5–9 (prereg.md sek. 6m): ./run_e311_all.sh <e35|e39> [procesy]
if [ "$1" = e35 ]; then
  for n in izh lif; do for r in rstdp delta rgate; do for s in 5 6 7 8 9; do for o in 0 1; do
    [ -f "results/e35_confirm/${n}_${r}_s${s}_o${o}.json" ] || echo "$n $r $s $o"
  done; done; done; done | xargs -r -P "${2:-16}" -n 4 bash -c 'python run_dose.py --neuron $0 --rule $1 --seed $2 --order-seed $3 --out-sub e35_confirm > results/logs/e311_e35_$0_$1_s$2_o$3.log 2>&1'
else
  for n in izh lif; do for s in 5 6 7 8 9; do for o in 0 1; do
    [ -f "results/e39_confirm/${n}_s${s}_o${o}.json" ] || echo "$n $s $o"
  done; done; done | xargs -r -P "${2:-16}" -n 3 bash -c 'python run_errors.py --neuron $0 --seed $1 --order-seed $2 --out-sub e39_confirm > results/logs/e311_e39_$0_s$1_o$2.log 2>&1'
fi
