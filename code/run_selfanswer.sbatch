#!/bin/bash
# Self-answer evaluation on ANES (reads no A1R data).
# Usage: sbatch -J selfans-dem run_selfanswer.sbatch dem [extra eval_selfanswer.py arguments]
#SBATCH -p gpu
#SBATCH --gres=gpu:1
#SBATCH --constraint=l40s|a6000|a40
#SBATCH -n 4
#SBATCH --mem=48G
#SBATCH -t 02:00:00
#SBATCH -o /oscar/scratch/%u/projects/partisan-sim/logs/%x-%j.out
set -eo pipefail
PARTY=$1; shift
module load miniforge3
source $(conda info --base)/etc/profile.d/conda.sh
conda activate olmo3
export HF_HOME=/oscar/scratch/$USER/hf_cache
export HF_HUB_OFFLINE=1
PROJ=$HOME/partisan-sim
cd $PROJ/code
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
python eval_selfanswer.py --party $PARTY --data_dir $PROJ/data/processed --out_dir $PROJ/results/selfanswer \
  --adapter sft=$PROJ/adapters/${PARTY}_r16_q48/best \
  --variant base:none --variant base:party --variant base:full --variant sft:none --variant sft:full "$@"
