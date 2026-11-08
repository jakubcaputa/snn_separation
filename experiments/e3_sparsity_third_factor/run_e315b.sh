#!/bin/bash
# Poprawka E3.15 i potwierdzenie E3.14 (prereg.md sek. 6q).
#   ./run_e315b.sh cifar_prep             — η i regulator na sieci 99, cechy CIFAR-10
#   ./run_e315b.sh cifar_run              — sieci 5–9, cechy CIFAR-10, nowe η
#   ./run_e315b.sh deep_prep              — lr, a, b, λ na sieci 99, cechy CIFAR-10
#   ./run_e315b.sh deep_run <mnist|fashion|cifar10f> [procesy]
CELLS="1 2000|1 5000|2 2000"
case "$1" in
cifar_prep)
  for rn in "rstdp 2000" "rstdp 5000" "rstdp 10000" "rgate 1000" "rgate 2000" "rgate 5000"; do echo $rn; done | \
    xargs -r -P 6 -n 2 bash -c 'H="--dataset cifar10f --hp-sub e312_cifar10f --rule $0 --N $1"; python run_knobs.py --phase tune $H > results/logs/e315b_tune_$0_N$1.log 2>&1 && python run_knobs.py --phase pilot $H > results/logs/e315b_pilot_$0_N$1.log 2>&1' ;;
cifar_run)
  for rn in "rstdp 2000" "rstdp 5000" "rstdp 10000" "rgate 1000" "rgate 2000" "rgate 5000"; do for s in 5 6 7 8 9; do for o in 0 1; do
    set -- $rn; [ -f "results/e315_cifar10f_retuned/kwta_$1_N$2_s${s}_o${o}.json" ] || echo "$1 $2 $s $o"
  done; done; done | xargs -r -P 16 -n 4 bash -c 'python run_knobs.py --phase run --dataset cifar10f --hp-sub e312_cifar10f --out-sub e315_cifar10f_retuned --knob kwta --rule $0 --N $1 --seed $2 --order-seed $3 > results/logs/e315b_$0_N$1_s$2_o$3.log 2>&1' ;;
deep_prep)
  for c in "1 2000" "1 5000" "2 2000"; do echo $c; done | \
    xargs -r -P 3 -n 2 bash -c 'python run_deep.py --phase prep --loss masked --D $0 --H $1 --dataset cifar10f --hp-sub e314_cifar10f > results/logs/e315b_dprep_D$0_H$1.log 2>&1' ;;
deep_run)
  ds=$2; hp=e314; [ "$ds" = cifar10f ] && hp=e314_cifar10f
  for c in "1 2000" "1 5000" "2 2000"; do for s in 5 6 7 8 9; do for o in 0 1; do
    set -- $c; [ -f "results/e315d_$ds/masked_D$1_H$2_s${s}_o${o}.json" ] || echo "$1 $2 $s $o"
  done; done; done | xargs -r -P "${3:-6}" -n 4 bash -c "python run_deep.py --phase run --loss masked --D \$0 --H \$1 --seed \$2 --order-seed \$3 --dataset $ds --hp-sub $hp --out-sub e315d_$ds > results/logs/e315b_d${ds}_D\$0_H\$1_s\$2_o\$3.log 2>&1" ;;
esac
