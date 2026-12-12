#!/bin/bash
# CPU job for the news group (Method 3).
# Usage: sbatch -J <name> run_cpu.sbatch <script.py> [arguments]
#SBATCH -p batch
#SBATCH -n 8
#SBATCH --mem=48G
#SBATCH -t 01:00:00
#SBATCH -o /oscar/scratch/%u/projects/partisan-sim/logs/%x-%j.out
set -eo pipefail
module load miniforge3
source $(conda info --base)/etc/profile.d/conda.sh
conda activate olmo3
export HF_HOME=/oscar/scratch/$USER/hf_cache
export HF_HUB_OFFLINE=1
export TOKENIZERS_PARALLELISM=true
cd $HOME/partisan-sim/code
python "$@"
