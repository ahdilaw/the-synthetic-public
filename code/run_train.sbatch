#!/bin/bash
# Usage: sbatch -J lora-dem run_train.sbatch dem [extra train_lora.py arguments]
#SBATCH -p gpu
#SBATCH --gres=gpu:1
#SBATCH --constraint=l40s|a6000|a40
#SBATCH -n 4
#SBATCH --mem=48G
#SBATCH -t 24:00:00
#SBATCH -o /oscar/scratch/%u/projects/partisan-sim/logs/%x-%j.out
set -eo pipefail
PARTY=$1; shift
TAG=${TAG:-r16}
module load miniforge3
source $(conda info --base)/etc/profile.d/conda.sh
conda activate olmo3
export HF_HOME=/oscar/scratch/$USER/hf_cache
export HF_HUB_OFFLINE=1
PROJ=$HOME/partisan-sim
RUN=/oscar/scratch/$USER/projects/partisan-sim/runs/${PARTY}_${TAG}
cd $PROJ/code
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
python train_lora.py --party $PARTY --data_dir $PROJ/data/processed --out_dir $RUN "$@"
# scratch is purged after 30 days without access: keep the result in home
mkdir -p $PROJ/adapters/${PARTY}_${TAG}
cp -r $RUN/best $RUN/log.jsonl $PROJ/adapters/${PARTY}_${TAG}/
echo "copied adapter to $PROJ/adapters/${PARTY}_${TAG}"
