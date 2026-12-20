#!/bin/bash
# E4.1b (prereg.md sek. 7.2): ./run_e41b.sh "<T…>" [proc]
mkdir -p results/logs results/e41b
for t in $1; do for fam in local deep; do
  [ "$fam" = local ] && R="rgate delta" || R="masked seen"
  for r in $R; do for s in 0 1 2 3 4 5 6 7 8 9; do for o in 0 1; do
    [ -f "results/e41b/${fam}_${r}_T${t}_s${s}_o${o}.json" ] || echo "$fam $r $t $s $o"
  done; done; done
done; done | xargs -r -P "${2:-16}" -n 5 bash -c "python run_e41.py --phase timing --family \$0 --rule \$1 --tasks \$2 --seed \$3 --order \$4 > results/logs/e41b_\$0_\$1_T\$2_s\$3_o\$4.log 2>&1"
