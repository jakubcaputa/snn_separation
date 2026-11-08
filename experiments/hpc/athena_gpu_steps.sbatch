#!/bin/bash -l
## Dowolny ciąg kroków na plgrid-gpu-a100 (16 CPU, 1 GPU, do 6 h; zadania równolegle,
## niezależnie od łańcucha plgrid-now). Kroki w STEPS rozdzielone ';', katalog roboczy w WORKDIR
## (względem experiments/, domyślnie e3_sparsity_third_factor):
##   sbatch --export=ALL,WORKDIR=e1_regime_map,STEPS="python run_matched_slice.py --seeds 0" athena_gpu_steps.sbatch

#SBATCH --job-name=dg-gpu
#SBATCH --account=plgdyplomanci8-gpu-a100
#SBATCH --partition=plgrid-gpu-a100
#SBATCH --gpus=1
#SBATCH --time=06:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=64GB
#SBATCH --output=/net/tscratch/people/plgjakubcaputa/snn_separation/experiments/hpc/logs/gpu_%j.out
#SBATCH --error=/net/tscratch/people/plgjakubcaputa/snn_separation/experiments/hpc/logs/gpu_%j.err

set -euo pipefail
REPO=/net/tscratch/people/plgjakubcaputa/snn_separation
VENV=/net/tscratch/people/plgjakubcaputa/venvs/snn_sep_venv
export PATH="${VENV}/bin:${PATH}"
export PYTHONIOENCODING=utf-8
export OMP_NUM_THREADS=1
export CYTHON_CACHE_DIR="${TMPDIR:-/tmp}/cython_${SLURM_JOB_ID}"
cd "${REPO}/experiments/${WORKDIR:-e3_sparsity_third_factor}"
echo "=== gpu steps | job ${SLURM_JOB_ID} | $(date) | $(pwd) ==="
IFS=';' read -ra ARR <<< "${STEPS}"
for s in "${ARR[@]}"; do
  echo ">>> ${s}  ($(date +%T))"
  eval "${s}"
done
echo "=== done: $(date) ==="
