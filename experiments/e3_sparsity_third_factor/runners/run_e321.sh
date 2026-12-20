#!/bin/bash
# E3.21 — replay (prereg.md sek. 6w): ./run_e321.sh <zadanie> [proc]
ds=$1; hp=e317; [ "$ds" = cifar10f ] && hp=e317_cifar10f
for tag in "f10 0.10 er200,er1000,er1000_kwta,ctx_er" "f25 0.25 ctx_er"; do set -- $tag; for s in 15 16 17 18 19; do for o in 0 1; do
  [ -f "results/e321_${ds}_$1/parity_D1_H2000_s${s}_o${o}.json" ] || echo "$1 $2 $3 $s $o"
done; done; done | xargs -r -P "${2:-6}" -n 5 bash -c "python run_scenarios.py --phase run --scen parity --D 1 --frac \$1 --conds \$2 --seed \$3 --order-seed \$4 --dataset $ds --hp-sub $hp --out-sub e321_${ds}_\$0 > results/logs/e321_${ds}_\$0_s\$3_o\$4.log 2>&1"
