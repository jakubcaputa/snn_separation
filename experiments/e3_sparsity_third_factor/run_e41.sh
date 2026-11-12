#!/bin/bash
# E4.1 (prereg.md sek. 7.1): ./run_e41.sh tune [proc] | ./run_e41.sh run "<T…>" "<rodziny>" [proc]
mkdir -p results/logs results/e41
if [ "$1" = tune ]; then
  printf "local rgate\nlocal delta\ndeep masked\ndeep seen\n" | xargs -r -P "${2:-4}" -n 2 bash -c "python run_e41.py --phase tune --family \$0 --rule \$1 > results/logs/e41_tune_\$0_\$1.log 2>&1"
  exit
fi
for t in $2; do for fam in $3; do
  [ "$fam" = local ] && R="rgate delta" || R="masked seen"
  for r in $R; do for s in 0 1 2 3 4 5 6 7 8 9; do for o in 0 1; do
    [ -f "results/e41/${fam}_${r}_T${t}_s${s}_o${o}.json" ] || echo "$fam $r $t $s $o"
  done; done; done
done; done | xargs -r -P "${4:-12}" -n 5 bash -c "python run_e41.py --phase run --family \$0 --rule \$1 --tasks \$2 --seed \$3 --order \$4 > results/logs/e41_\$0_\$1_T\$2_s\$3_o\$4.log 2>&1"
