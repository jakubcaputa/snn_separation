#!/bin/bash
# E3.17 (prereg.md sek. 6s).
#   ./run_e317.sh prep "<scen…>" [proc]          — strojenie, sieć 99
#   ./run_e317.sh run "<scen…>" "<D…>" [proc]    — sieci 0–4 × kolejności 0, 1
#   ./run_e317.sh evalctl <mnist|fashion|cifar10f> [proc] — kontrola poziomu oceny dla CE maskowanej, sieci 10–14
#   ./run_e317.sh dgctl [proc]                   — kontrola poziomu oceny dla E3.6x
case "$1" in
prep)
  for s in $2; do for d in 1 2 3; do echo "$s $d"; done; done | \
    xargs -r -P "${3:-6}" -n 2 bash -c 'python run_scenarios.py --phase prep --scen $0 --D $1 > results/logs/e317_prep_$0_D$1.log 2>&1' ;;
run)
  for sc in $2; do for d in $3; do for s in 0 1 2 3 4; do for o in 0 1; do
    [ -f "results/e317/${sc}_D${d}_H2000_s${s}_o${o}.json" ] || echo "$sc $d $s $o"
  done; done; done; done | xargs -r -P "${4:-6}" -n 4 bash -c 'python run_scenarios.py --phase run --scen $0 --D $1 --seed $2 --order-seed $3 > results/logs/e317_$0_D$1_s$2_o$3.log 2>&1' ;;
evalctl)
  ds=$2; hp=e314; [ "$ds" = cifar10f ] && hp=e314_cifar10f
  for h in 2000 5000; do for s in 10 11 12 13 14; do for o in 0 1; do
    [ -f "results/e317_evalctl_$ds/split_masked_D1_H${h}_s${s}_o${o}.json" ] || echo "$h $s $o"
  done; done; done | xargs -r -P "${3:-6}" -n 3 bash -c "python run_scenarios.py --phase run --scen split_masked --D 1 --H \$0 --seed \$1 --order-seed \$2 --dataset $ds --hp-sub $hp --hp-key masked_D1_H\$0 --out-sub e317_evalctl_$ds --conds mod,matched_mod,matched_mod_evalrest,inv,matched_inv,matched_inv_evalrest > results/logs/e317_ctl_${ds}_H\$0_s\$1_o\$2.log 2>&1" ;;
dgctl)
  for r in 0.5 0.75 0.9; do for rule in rstdp delta rgate; do for s in 0 1 2; do for o in 0 1; do
    t=$(python -c "print(f'rin{float(\"$r\"):.2f}_s$s')"); [ -f "results/e36x/ctl/learn_${t}_o${o}_${rule}.json" ] || echo "$r $rule $s $o"
  done; done; done; done | xargs -r -P "${2:-16}" -n 4 bash -c 'python run_dgtask.py --phase learn --regime exvivo --eval-ctl --r-in $0 --rule $1 --seed $2 --order-seed $3 > results/logs/e317_dg_$0_$1_s$2_o$3.log 2>&1' ;;
esac
