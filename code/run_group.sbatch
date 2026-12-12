#!/bin/bash
# Group-reward training (method B). Reads only ANES data.
# Usage: sbatch -J grp-dem run_group.sbatch dem [extra train_group.py arguments]
#        TAG names the run directory; KEEP=0 skips the copy to home (smoke tests).
#SBATCH -p gpu
#SBATCH --gres=gpu:1
#SBATCH --constraint=l40s|a6000|a40
#SBATCH -n 4
#SBATCH --mem=48G
#SBATCH -t 30:00:00
#SBATCH -o /oscar/scratch/%u/projects/partisan-sim/logs/%x-%j.out
set -eo pipefail
PARTY=$1; shift
TAG=${TAG:-grp_r16_q48}
module load miniforge3
source $(conda info --base)/etc/profile.d/conda.sh
conda activate olmo3
export HF_HOME=/oscar/scratch/$USER/hf_cache
export HF_HUB_OFFLINE=1
PROJ=$HOME/partisan-sim
RUN=/oscar/scratch/$USER/projects/partisan-sim/runs/${PARTY}_${TAG}
cd $PROJ/code
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
python train_group.py --party $PARTY --data_dir $PROJ/data/processed --out_dir $RUN "$@"
if [ "${KEEP:-1}" = 1 ]; then
  # scratch is purged after 30 days without access: keep adapters, log and evaluations in home
  DEST=$PROJ/adapters/${PARTY}_${TAG}
  mkdir -p $DEST
  for d in $RUN/best $RUN/ckpt_* $RUN/last; do
    if [ -d "$d" ]; then cp -r "$d" $DEST/; fi
  done
  cp $RUN/log.jsonl $DEST/
  for f in $RUN/eval_ckpt_*.json; do
    if [ -f "$f" ]; then cp "$f" $DEST/; fi
  done
  echo "copied results to $DEST"
fi
