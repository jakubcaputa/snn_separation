#!/bin/bash
# E3.22 (prereg.md sek. 6x): ./run_e322.sh cifar_prep | ./run_e322.sh run <zadanie> [proc]
if [ "$1" = cifar_prep ]; then
  for d in 1 2; do echo $d; done | xargs -r -P 2 -n 1 bash -c 'python run_scenarios.py --phase prep --scen split_masked --D $0 --dataset cifar10f --hp-sub e317_cifar10f > results/logs/e322_prep_D$0.log 2>&1 && python run_ctx.py --phase prep --scen split_masked --D $0 --dataset cifar10f --hp-sub e317_cifar10f --out-sub e322_theta_cifar >> results/logs/e322_prep_D$0.log 2>&1'
  exit
fi
ds=$2; hp=e317; th=e319; [ "$ds" = cifar10f ] && { hp=e317_cifar10f; th=e322_theta_cifar; }
for d in 1 2; do for s in 15 16 17 18 19; do for o in 0 1; do
  [ -f "results/e322_$ds/split_masked_D${d}_H2000_s${s}_o${o}.json" ] || echo "$d $s $o"
done; done; done | xargs -r -P "${3:-6}" -n 3 bash -c "python run_ctx.py --phase run --e322 --scen split_masked --D \$0 --seed \$1 --order-seed \$2 --dataset $ds --hp-sub $hp --theta-sub $th --out-sub e322_$ds > results/logs/e322_${ds}_D\$0_s\$1_o\$2.log 2>&1"
