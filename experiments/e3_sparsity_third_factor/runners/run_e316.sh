#!/bin/bash
# E3.16 — korekta wyjść a sterowanie rzadkością, CE maskowana (prereg.md sek. 6r): ./run_e316.sh <mnist|fashion|cifar10f> [procesy]
ds=$1; hp=e314; [ "$ds" = cifar10f ] && hp=e314_cifar10f
for h in 2000 5000; do for s in 10 11 12 13 14; do for o in 0 1; do
  [ -f "results/e316_$ds/masked_D1_H${h}_s${s}_o${o}.json" ] || echo "$h $s $o"
done; done; done | xargs -r -P "${2:-6}" -n 3 bash -c "python run_deep.py --phase wa --loss masked --D 1 --H \$0 --seed \$1 --order-seed \$2 --dataset $ds --hp-sub $hp --out-sub e316_$ds > results/logs/e316_${ds}_H\$0_s\$1_o\$2.log 2>&1"
