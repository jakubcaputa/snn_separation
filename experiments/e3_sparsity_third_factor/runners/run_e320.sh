#!/bin/bash
# E3.19c i E3.20 (prereg.md sek. 6v): ./run_e320.sh confirm <zadanie> [proc] | ./run_e320.sh hold "<scen…>" "<D…>" [proc]
if [ "$1" = confirm ]; then
  ds=$2; hp=e317; [ "$ds" = cifar10f ] && hp=e317_cifar10f
  for tag in "f10 0.10 fixed,ewc,ctx_n,ctx_rand,ctx_o,xdg" "f25 0.25 fixed,ewc,ctx_n,ctx_rand"; do set -- $tag; for s in 15 16 17 18 19; do for o in 0 1; do
    [ -f "results/e319c_${ds}_$1/parity_D1_H2000_s${s}_o${o}.json" ] || echo "$1 $2 $3 $s $o"
  done; done; done | xargs -r -P "${3:-6}" -n 5 bash -c "python run_scenarios.py --phase run --scen parity --D 1 --frac \$1 --conds \$2 --seed \$3 --order-seed \$4 --dataset $ds --hp-sub $hp --out-sub e319c_${ds}_\$0 > results/logs/e319c_${ds}_\$0_s\$3_o\$4.log 2>&1"
  exit
fi
for sc in $2; do for d in $3; do for s in 0 1 2 3 4; do for o in 0 1; do
  [ -f "results/e320/${sc}_D${d}_H2000_s${s}_o${o}.json" ] || echo "$sc $d $s $o"
done; done; done; done | xargs -r -P "${4:-6}" -n 4 bash -c 'python run_ctx.py --phase run --e320 --out-sub e320 --scen $0 --D $1 --seed $2 --order-seed $3 > results/logs/e320_$0_D$1_s$2_o$3.log 2>&1'
