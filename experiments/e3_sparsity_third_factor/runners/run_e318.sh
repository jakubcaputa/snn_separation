#!/bin/bash
# E3.18 (prereg.md sek. 6t).
#   ./run_e318.sh cifar_prep                — strojenie na sieci 99, cechy CIFAR-10
#   ./run_e318.sh confirm <zadanie> [proc]  — sieci 5–9
#   ./run_e318.sh dose [proc]               — E3.5 × kontrola oceny, sieci 0–9
C_CTX="fixed,relu,ewc,ctx_n,ctx_rand,ctx_o,xdg"; C_INV="fixed,relu,inv,matched_inv,matched_inv_evalrest"
case "$1" in
cifar_prep)
  for c in "parity 1" "parity 2" "split_ce 2"; do echo $c; done | xargs -r -P 3 -n 2 bash -c 'python run_scenarios.py --phase prep --scen $0 --D $1 --dataset cifar10f --hp-sub e317_cifar10f > results/logs/e318_prep_$0_D$1.log 2>&1' ;;
confirm)
  ds=$2; hp=e317; [ "$ds" = cifar10f ] && hp=e317_cifar10f
  for c in "parity 1 $C_CTX" "parity 2 $C_CTX" "split_ce 2 $C_INV"; do set -- $c; for s in 5 6 7 8 9; do for o in 0 1; do
    [ -f "results/e318_$ds/$1_D$2_H2000_s${s}_o${o}.json" ] || echo "$1 $2 $3 $s $o"
  done; done; done | xargs -r -P "${3:-6}" -n 5 bash -c "python run_scenarios.py --phase run --scen \$0 --D \$1 --conds \$2 --seed \$3 --order-seed \$4 --dataset $ds --hp-sub $hp --out-sub e318_$ds > results/logs/e318_${ds}_\$0_D\$1_s\$3_o\$4.log 2>&1" ;;
dose)
  for n in izh lif; do for r in rstdp delta rgate; do for s in 0 1 2 3 4 5 6 7 8 9; do for o in 0 1; do
    [ -f "results/e35_ctl/${n}_${r}_s${s}_o${o}.json" ] || echo "$n $r $s $o"
  done; done; done; done | xargs -r -P "${2:-16}" -n 4 bash -c 'python run_dose.py --eval-ctl --out-sub e35_ctl --neuron $0 --rule $1 --seed $2 --order-seed $3 > results/logs/e318_dose_$0_$1_s$2_o$3.log 2>&1' ;;
esac
