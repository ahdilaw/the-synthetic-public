#!/bin/bash
# Continued pretraining on one outlet's articles (news group, Method 3). Reads no survey answers.
# Usage: sbatch -J cpt-fox run_news.sbatch fox cnn [extra train_news.py arguments]
#        first argument: the outlet to train on; second: the other outlet (only for a held-out loss)
#        TAG names the run directory; KEEP=0 skips the copy to home (test runs).
#SBATCH -p gpu
#SBATCH --gres=gpu:1
#SBATCH --constraint=l40s|a6000|a40
#SBATCH -n 4
#SBATCH --mem=48G
#SBATCH -t 24:00:00
#SBATCH -o /oscar/scratch/%u/projects/partisan-sim/logs/%x-%j.out
set -eo pipefail
NAME=$1; OTHER=$2; shift 2
TAG=${TAG:-cpt_r16}
module load miniforge3
source $(conda info --base)/etc/profile.d/conda.sh
conda activate olmo3
export HF_HOME=/oscar/scratch/$USER/hf_cache
export HF_HUB_OFFLINE=1
PROJ=$HOME/partisan-sim
NEWS=${NEWS:-$PROJ/data/news}
RUN=/oscar/scratch/$USER/projects/partisan-sim/runs/${NAME}_${TAG}
cd $PROJ/code
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
python train_news.py --name $NAME --train $NEWS/${NAME}_A.jsonl --heldout_own $NEWS/${NAME}_heldout.jsonl \
  --heldout_other $NEWS/${OTHER}_heldout.jsonl --items $PROJ/data/processed/items.json --out_dir $RUN "$@"
if [ "${KEEP:-1}" = 1 ]; then
  # scratch is purged after 30 days without access: keep adapters and log in home
  DEST=$PROJ/adapters/${NAME}_${TAG}
  mkdir -p $DEST
  for d in $RUN/best $RUN/ckpt_*; do
    if [ -d "$d" ]; then cp -r "$d" $DEST/; fi
  done
  cp $RUN/log.jsonl $DEST/
  echo "copied results to $DEST"
fi
