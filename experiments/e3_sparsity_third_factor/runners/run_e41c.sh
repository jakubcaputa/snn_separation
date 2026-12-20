#!/bin/bash
# E4.1c (prereg.md sek. 7.3): ./run_e41c.sh [proc]
mkdir -p results/logs results/e41c
for n in izh lif; do for r in rstdp delta rgate; do for s in 0 1 2 3 4 5 6 7 8 9; do for o in 0 1; do
  [ -f "results/e41c/${n}_${r}_s${s}_o${o}.json" ] || echo "$n $r $s $o"
done; done; done; done | xargs -r -P "${1:-16}" -n 4 bash -c 'python run_dose.py --timing-ctl --out-sub e41c --neuron $0 --rule $1 --seed $2 --order-seed $3 > results/logs/e41c_$0_$1_s$2_o$3.log 2>&1'
