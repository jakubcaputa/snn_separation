#!/bin/bash
# E3.10 — WA vs sterowanie rzadkością (prereg.md sek. 6l): 2 neurony × sieci 0–4 × kolejności 0, 1.
for n in izh lif; do for s in 0 1 2 3 4; do for o in 0 1; do
  [ -f "results/e310/${n}_s${s}_o${o}.json" ] || echo "$n $s $o"
done; done; done | xargs -r -P "${1:-16}" -n 3 bash -c 'python run_wa.py --neuron $0 --seed $1 --order-seed $2 > results/logs/e310_$0_s$1_o$2.log 2>&1'
