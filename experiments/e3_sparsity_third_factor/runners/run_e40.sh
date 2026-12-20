#!/bin/bash
# E4.0 (prereg.md sek. 7.0): ./run_e40.sh tune <dataset> "<T…>" [proc] | ./run_e40.sh run <dataset> "<T…>" [proc]
M="finetune masked ewc si lwf er derpp wa er_wa bic joint"
if [ "$1" = tune ]; then
  for t in $3; do for m in $M; do echo "$t $m"; done; done | xargs -r -P "${4:-12}" -n 2 bash -c "python cl_bench.py --tune --dataset $2 --tasks \$0 --method \$1 > results/logs/e40_tune_$2_T\$0_\$1.log 2>&1"
  exit
fi
for t in $3; do for m in $M; do for s in 0 1 2 3 4; do
  [ -f "results/e40/$2_T${t}_${m}_s${s}.json" ] || echo "$t $m $s"
done; done; done | xargs -r -P "${4:-12}" -n 3 bash -c "python cl_bench.py --dataset $2 --tasks \$0 --method \$1 --seed \$2 > results/logs/e40_$2_T\$0_\$1_s\$2.log 2>&1"
