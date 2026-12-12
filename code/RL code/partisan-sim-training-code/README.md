# Partisan-voter simulation: training code

Prepared 2026-12-10 from the Oscar account `jhe163`, for the project teammate.

The scripts are copies of the files in `/oscar/home/jhe163/partisan-sim/code/`. Nothing was edited for this package. The folder is kept flat, as on the cluster, because the scripts import each other by file name.

All training, evaluation and data-preparation scripts of the project folder are included. The SFT, data-preparation and news scripts were read from Oscar on 2026-12-10; the method-B and evaluation scripts are the copies checked against Oscar on 2026-11-24.

## Files

| File | What it does | Used by | In this package |
|---|---|---|---|
| `code/survey_format.py` | Prompt format: token ids for questions, answers and the identity block | every script | yes |
| `code/train_lora.py` | SFT training of one LoRA adapter per party | method 1 (SFT) | yes |
| `code/run_train.sbatch` | Slurm job script for `train_lora.py` | method 1 (SFT) | yes |
| `code/train_group.py` | Method-B training: rollouts, group score, update, checkpoints | method 2 (method B) | yes |
| `code/run_group.sbatch` | Slurm job script for `train_group.py` | method 2 (method B) | yes |
| `code/selfanswer.py` | Self-answering rollout and distribution metrics | method 2; evaluation | yes |
| `code/eval_selfanswer.py` | Self-answer evaluation on held-out ANES respondents; real-data targets | method 2 (targets, checkpoint choice); evaluation | yes |
| `code/run_selfanswer.sbatch` | Slurm job script for `eval_selfanswer.py` | evaluation | yes |
| `code/parse_codebook.py` | Parses the ANES 2020 codebook | data preparation | yes |
| `code/build_items.py` | Builds the question list `items.json` | data preparation | yes |
| `code/prep_anes.py` | Builds the respondent training and held-out files; draws the held-out questions and respondents | data preparation | yes |
| `code/train_news.py` | Continued pretraining of one LoRA adapter on one outlet's articles | method 3 (news models) | yes |
| `code/run_news.sbatch` | Slurm job script for `train_news.py` | method 3 (news models) | yes |
| `code/prep_news.py` | Draws the held-out set and article sets A and B per outlet | method 3 (news models) | yes |
| `code/news_data.py` | Loads and filters the BIGNEWS per-outlet files | method 3 (news models) | yes |
| `code/inspect_news.py` | First look at the BIGNEWS files: fields, counts, dates, token counts | method 3 (news models) | yes |
| `code/run_cpu.sbatch` | Slurm CPU job script for the news data scripts | method 3 (news models) | yes |
| `tests/test_selfanswer.py` | Logic tests for `selfanswer.py` and `eval_selfanswer.py` | local tests only | yes |
| `tests/test_train_group.py` | Logic tests for `train_group.py` | local tests only | yes |

## How the pieces fit

**Shared.** `survey_format.py` builds every prompt: `Question: <text>` on one line, `Answer on a scale from <lo> to <hi>: ` on the next, with one trailing space, then the answer as a single number token. Both training scripts and the evaluation use it, so training and testing tokenize prompts identically.

**Method 1, supervised fine-tuning (SFT).** `train_lora.py` trains one LoRA adapter per party on individual respondents' answers. `run_train.sbatch` is its Slurm job script.

**Method 2, group-score training (method B, the project's RL arm).** `train_group.py` trains one LoRA adapter per party from a score defined on a whole group of self-answered questionnaires. It imports:

- `selfanswer.py` for the self-answering rollout (`rollout`) and the distribution metrics;
- `eval_selfanswer.py` for the real-data targets (`answer_matrix`, `marginals`) and for the checkpoint evaluation (`evaluate`, `make_forms`);
- `survey_format.py` for the prompt format.

`run_group.sbatch` is its job script. `run_selfanswer.sbatch` runs the stand-alone evaluation of the base model and the SFT adapters.

**Data preparation.** `parse_codebook.py`, `build_items.py` and `prep_anes.py` turn the ANES 2020 files into `items.json` and the four respondent files. They define the data cleaning. `build_items.py` holds the list of the 143 ANES variables by topic, the two re-ordered answer codings (`V202325`, `V202337`) and the dropped "other" code of `V201336`. `prep_anes.py` holds the party coding from `V201231x`, the identity categories, the draw of held-out questions (about 15% inside every topic) and of held-out respondents (20% per party), both with seed 20261116, and the rule that only valid answer codes are kept, which is how "don't know" and refusals drop out.

**Method 3, the news models.** `train_news.py` continues pretraining on one outlet's articles (Fox News or CNN) with the LoRA and optimizer settings of `train_lora.py`; it reads no survey answers. `prep_news.py` draws the article sets, `news_data.py` loads and filters the BIGNEWS files, `inspect_news.py` gives a first look at them, and `run_news.sbatch` and `run_cpu.sbatch` are the job scripts. These six files were written on 9 and 10 December in a separate conversation. They are listed here from their own docstrings and were not reviewed for this package. Their settings, cleaning rules and submission commands are in `README_news_models.md` and in the "Method 3" section of the project's hand-off document.

**Local tests.** `tests/` holds two test files that build a tiny random model and a toy tokenizer. They check program logic only (token layout, cached versus full computation, sampling, metrics, gradients, checkpoint and resume). They were never uploaded to the cluster. Both printed `ALL TESTS PASSED` on 2026-12-08 on CPU.

## How the runs were launched

All commands were given in `~/partisan-sim/code` on Oscar.

**SFT, 2026-11-16.** Jobs 9207956 (Democrat) and 9207957 (Republican), one A40 each, 12.5 and 15.5 hours. Epoch 4 was selected for both.

```
TAG=r16_q48 sbatch -J lora-dem -t 47:00:00 run_train.sbatch dem --max_items 48 --epochs 4 --eval_people 100
TAG=r16_q48 sbatch -J lora-rep -t 47:00:00 run_train.sbatch rep --max_items 48 --epochs 4 --eval_people 100
```

**Self-answer evaluation of the base model and the SFT adapters, 2026-11-22.** Jobs 9500920 and 9500921.

```
sbatch -J selfans-dem run_selfanswer.sbatch dem
sbatch -J selfans-rep run_selfanswer.sbatch rep
```

**Method B smoke tests, 2026-11-22.** Jobs 9508465 and 9508811. `KEEP=0` skips the copy of results to home.

```
TAG=grp_smoke  KEEP=0 sbatch -p gpu-debug -t 00:30:00 -J grp-smoke  run_group.sbatch dem --updates 6 --constant_lr --ckpt_every 0 --eval_perms 0
TAG=grp_smoke2 KEEP=0 sbatch -p gpu-debug -t 00:40:00 -J grp-smoke2 run_group.sbatch dem --updates 2 --constant_lr --ckpt_every 1 --eval_perms 1 --eval_rows 4
```

**Method B training, 2026-11-22.** Jobs 9509267 (Democrat) and 9509268 (Republican), one L40S each, 11.06 and 11.15 hours. Every setting is the default in `train_group.py`. Update 384 was selected for both.

```
sbatch --constraint=l40s -t 20:00:00 -J grp-dem run_group.sbatch dem
sbatch --constraint=l40s -t 20:00:00 -J grp-rep run_group.sbatch rep
```

## Settings at a glance

| | SFT (`train_lora.py`) | Method B (`train_group.py`) |
|---|---|---|
| Learns from | each real respondent's answers | group statistics of real respondents only |
| Context during training | the real person's earlier answers | the model's own sampled answers |
| One training unit | one document: 48 of a respondent's answered training questions, shuffled | one group: 32 simulated respondents answering one form of 48 training questions |
| Amount | 4 epochs: 12,276 documents (Dem), 11,012 (Rep) | 384 updates: 12,288 questionnaires per party |
| Objective | cross-entropy on the answer tokens | cross-fitted Cramer distance on answer distributions + cross-fitted pair term on covariances; format hinge |
| Identity block | at the start of a document with probability 0.5 | never |
| Optimizer | AdamW, lr 1e-4, 5% warm-up, cosine decay, clip 1.0, one step per 8 documents | AdamW, lr 1e-4, 5% warm-up, cosine decay, clip 1.0, one step per group |
| LoRA | rank 16, alpha 32, dropout 0.05, on q/k/v/o/gate/up/down_proj | the same |
| Seed | 20261116 | 20261122 |
| Checkpoint choice | lowest teacher-forced NLL on 100 held-out respondents, all questions | smallest self-answer distribution distance on held-out respondents, mixed forms, all questions |
| Selected | epoch 4, both parties | update 384, both parties |

Both columns were checked against `train_lora.py` and `train_group.py` on 2026-12-10. The table covers methods 1 and 2 only.

The exact reward function of method B, with formulas, is in section 7 of the conversation PDF that comes with this package and in the docstring and `group_loss` of `train_group.py`.

## Data the scripts expect (not included)

- `items.json`: the list of 143 questions. The code uses the fields `id`, `text`, `lo`, `hi` and `heldout`.
- `dem_train.jsonl`, `dem_heldout.jsonl`, `rep_train.jsonl`, `rep_heldout.jsonl`: one respondent per line, written by `prep_anes.py` as `{"id", "party7", "identity", "answers"}`. The code uses `answers` (question id to number) and `identity` (party, age, gender, race, education).
- The news scripts read the BIGNEWS per-outlet files, which are not included either.

These files hold ANES respondent-level data and are not in this package. ANES 2020 is obtained from electionstudies.org under its terms of use.

## Environment

Python 3.11, torch 2.6.0+cu124, transformers 5.23.0, peft 0.21.3. Base model `allenai/Olmo-3-1025-7B`. One 48 GB GPU is enough; method-B training peaked at about 32 GB. The `.sbatch` files assume Oscar: the project in `$HOME/partisan-sim`, runs in `/oscar/scratch/$USER/projects/partisan-sim`, a conda environment `olmo3`, and the model cache in scratch with `HF_HUB_OFFLINE=1`.

## Before reusing the code

- **Keep the folder flat.** `train_group.py` imports `selfanswer`, `eval_selfanswer` and `survey_format` from its own folder.
- **The prompt format is part of the model.** Build prompts with `survey_format.py`. Without the trailing space the base model puts only about 40% of its probability on a number.
- **Same forms and pairing as the SFT measurement.** The checkpoint evaluation in `train_group.py` calls `evaluate` with seed `eval_seed + 1000`, which reproduces the forms and the paired real respondents of the SFT row `sft:none` on mixed forms.
- **Evaluating a method-B adapter on its own.** In `eval_selfanswer.py` the seed depends on the position of the adapter and of the scope in the command. To get the same pairing as the SFT rows, pass exactly one adapter and keep the default scopes, and write to a new output folder so that the earlier summary file is not overwritten. This command was derived from the code and has not been run:

```
python eval_selfanswer.py --party dem --data_dir $HOME/partisan-sim/data/processed \
  --out_dir $HOME/partisan-sim/results/selfanswer_grp \
  --adapter grp=$HOME/partisan-sim/adapters/dem_grp_r16_q48/best --variant grp:none
```

- **A1R is never read** by any script here.
- **Resume.** `train_group.py --resume` continues from the last checkpoint. It reproduced an uninterrupted run in the local test; it was not tried on the cluster.

## Checksums

`SHA256SUMS.txt` lists every file. Check with `sha256sum -c SHA256SUMS.txt` (Linux) or `shasum -a 256 -c SHA256SUMS.txt` (macOS).

The SHA-256 values of `survey_format.py`, `selfanswer.py`, `eval_selfanswer.py`, `train_group.py` equal those recorded for the cluster copies on 2026-11-24. `train_lora.py` has the SHA-256 listed in `SHA256SUMS.txt` of the handoff folder. The MD5 values of `build_items.py`, `parse_codebook.py`, `prep_anes.py`, `run_train.sbatch`, `survey_format.py` equal those in `MD5SUMS.txt` on Oscar, which dates from the first upload in mid-November 2026. `run_group.sbatch` and `run_selfanswer.sbatch` were uploaded from these copies on 2026-11-22 and have the same sizes as the files on Oscar. The news scripts were transferred on 2026-12-10 with a SHA-256 check of the transfer; no earlier record of them exists here.
