#!/bin/bash
# E3.12/E3.13 — mapa warunków (prereg.md sek. 6n).
#   ./run_e312.sh prep                    — strojenie η i pilotaż regulatora (sieć 99) dla wszystkich czytnik × N
#   ./run_e312.sh run <kwta|recruit> "<N…>" — przebiegi: sieci 0–4 × kolejności 0, 1 (brak pliku → licz)
RULES="rgate fly rstdp delta"
if [ "$1" = prep ]; then
  for r in $RULES; do for n in 1000 2000 5000 10000 20000; do echo "$r $n"; done; done | \
    xargs -r -P 16 -n 2 bash -c 'python run_knobs.py --phase tune --rule $0 --N $1 > results/logs/e312_tune_$0_N$1.log 2>&1 && python run_knobs.py --phase pilot --rule $0 --N $1 > results/logs/e312_pilot_$0_N$1.log 2>&1'
  exit
fi
for r in $RULES; do for n in $3; do for s in 0 1 2 3 4; do for o in 0 1; do
  [ -f "results/e312/$2_${r}_N${n}_s${s}_o${o}.json" ] || echo "$r $n $s $o"
done; done; done; done | \
  xargs -r -P "${4:-16}" -n 4 bash -c "python run_knobs.py --phase run --knob $2 --rule \$0 --N \$1 --seed \$2 --order-seed \$3 > results/logs/e312_$2_\$0_N\$1_s\$2_o\$3.log 2>&1"
