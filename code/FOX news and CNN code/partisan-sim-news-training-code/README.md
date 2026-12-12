# Training code for the news models (Fox News and CNN)

Prepared on 2026-12-10. This folder holds the code that cleaned and split the BIGNEWS articles and trained the two news adapters, `fox_cpt_r16` and `cnn_cpt_r16`, on `allenai/Olmo-3-1025-7B`. It holds code only: no articles, no adapters and no survey data.

Why the method is what it is: see `partisan-sim-news-conversation-edited.pdf`. Method, data and results as a reference sheet: see `README_news_models.md`.

## What is in here

| File | Lines | What it does |
| --- | --- | --- |
| `code/news_data.py` | 93 | The cleaning rules, used by the two scripts below. Loads a per-outlet file, builds the document text, applies the four filters. |
| `code/inspect_news.py` | 139 | First look at the raw files: fields, counts, dates, what each filter removes, token counts. Writes `inspect_stats.json`. Changes nothing. |
| `code/prep_news.py` | 230 | Draws the article sets: held-out, training set A, reserve set B, per outlet. Writes six `.jsonl` files and `prep_stats.json`. |
| `code/train_news.py` | 237 | Continued pretraining of one LoRA adapter on one outlet's set A, with the two checks built in. |
| `code/run_news.sbatch` | 37 | Slurm job for `train_news.py` (one GPU). |
| `code/run_cpu.sbatch` | 17 | Slurm job for the two CPU scripts. |
| `ops/peek_sections.py` | 33 | Read-only helper: size of a sampled set by URL section, and a few article openings per section. |
| `ops/check_url_dates.py` | 44 | Read-only helper: compares the `date` field with the date inside the article URL. |
| `SHA256SUMS.txt` | | Checksums of the eight files above. |

## Order of use

Paths are relative to the project folder `~/partisan-sim/` on Oscar; the scripts live in its `code/` folder.

```bash
# 1. look at the raw files (optional, changes nothing)
sbatch -J inspect run_cpu.sbatch inspect_news.py --raw_dir $HOME/partisan-sim/data/raw/bignews --out_dir $HOME/partisan-sim/data/news

# 2. clean and split (also run as a CPU job): writes data/news/{cnn,fox}_{heldout,A,B}.jsonl and prep_stats.json
sbatch -J prep run_cpu.sbatch prep_news.py --raw_dir $HOME/partisan-sim/data/raw/bignews --out_dir $HOME/partisan-sim/data/news --steps 768 --cutoff 2019-08-31

# 3. train, one job per outlet (first argument: outlet to train on; second: the other outlet, used only for a held-out loss)
sbatch -J cpt-fox -t 12:00:00 run_news.sbatch fox cnn
sbatch -J cpt-cnn -t 12:00:00 run_news.sbatch cnn fox
```

Steps 2 and 3 carry the arguments that produced the reported models; the job names are free. Each training job took a little over 3 hours on one L40S GPU with 18.4 GB of GPU memory at peak.

## What to check in each script

### `news_data.py`: cleaning

- `document_of`: one training document is the title, a blank line, and the body; the body is the record's paragraphs joined by blank lines. The text is otherwise left as distributed.
- `filter_outlets` applies, in this order: drop articles under 100 words (`MIN_WORDS`); drop wire copy, meaning "(AP)" or "(Reuters)" in the first 200 characters of the body (`WIRE_MARKS`, `WIRE_WINDOW`); within an outlet keep the first article per identical opening, where the opening is the first 300 characters, lower-cased, with whitespace collapsed (`OPENING_CHARS`); then drop from every outlet any article whose opening also occurs in another outlet.
- The date cut-off is not here. It is applied in `prep_news.py` through `--cutoff`.

### `prep_news.py`: split

- Token counts use the Olmo tokenizer without special tokens and are capped at `--max_tokens` (3,700) per article, the same cut the training applies.
- `take_steps` walks a shuffled list and returns exactly the articles that `--steps` optimizer steps consume, where a step ends as soon as at least `--tokens_per_step` (29,600) tokens are processed. This is the same rule as in the training loop, so set A is used up exactly at step 768.
- The anchor outlet (CNN, the smaller one) is shuffled with a seeded generator and cut in this order: 500 held-out articles, set A, set B.
- The other outlet (Fox News) is matched to the anchor by calendar year. Held-out: the same number of articles per year. Sets A and B: for each year, articles are drawn until their tokens reach the anchor's tokens of that year plus a 5% margin (`--margin`); the drawn articles are shuffled and `take_steps` keeps exactly as many steps as the anchor's set has. The match by year is therefore close, not exact; the realized counts per year are in `prep_stats.json`.
- `take_nearest` fills a year the other outlet lacks from the nearest years and records each such case under `notes` in `prep_stats.json`. In the real run it was needed for the year 2000, which Fox News lacks.
- An assertion stops the script if any two sets of an outlet overlap.
- Random seeds are derived from `--seed` (20261209) and the outlet, year and set names, so the split is reproducible from the two raw files.

### `train_news.py`: training

- **Loss.** `doc_loss_sum` returns the sum of the next-token cross-entropy over one document. No start or end token is added (`add_special_tokens=False`), and a document is cut at 3,700 tokens.
- **Step.** Documents are processed one at a time. Each document's summed loss is divided by the fixed number 29,600 and back-propagated, and gradients accumulate. As soon as at least 29,600 tokens have been processed, one optimizer step is taken. A step that ran a little over 29,600 tokens therefore weighs proportionally more, by a factor between 1.00 and about 1.12.
- **Optimizer.** AdamW, learning rate 1e-4, weight decay 0, gradient clipping at 1.0 before each step. Schedule: linear warm-up over `int(0.05 * 768) = 38` steps, then cosine decay to zero.
- **Adapter.** LoRA rank 16, alpha 32, dropout 0.05, no bias terms, on `q_proj`, `k_proj`, `v_proj`, `o_proj`, `gate_proj`, `up_proj`, `down_proj`. bfloat16 autocast and gradient checkpointing.
- **Sanity check at start.** The script asserts that the backbone followed by the output head reproduces the full model's logits, because the loss is computed that way to save memory.
- **Check 1** is `eval_news`: mean loss per token on held-out articles of the own and the other outlet. It runs before training on 500 articles per outlet, which scores the base model because a new LoRA adapter changes nothing; at each checkpoint on the first 200; and after the last step on the same 500.
- **Check 2** is `eval_format`: for each ANES question asked alone, the probability on the valid answer numbers and the normalized entropy over them. It needs `survey_format.py` and `data/processed/items.json` from the main project code; only question texts are read, never answers. Without `--items` the check is skipped and training is unchanged.
- **Checkpoints.** Every 192 steps to `ckpt_XXXX/` and `last/`. After the last step the adapter is also saved as `best/`; that name only marks the reported model, which is the last step. Nothing is selected.
- **Resume.** `--resume` restores adapter, optimizer, schedule, counters and random state from `last/` and `trainer_state.pt`. In a local test a resumed run reproduced an uninterrupted one exactly; it was not needed on the cluster.
- **Log.** `log.jsonl` in the run folder: one `start` line with all arguments, `eval` lines tagged `before_training`, `ckpt_XXXX` and `final`, a `train` line at steps 1 to 5 and every 10 steps (loss, learning rate, tokens per second, GPU memory), and a `done` line.

### `run_news.sbatch`

- Requests one GPU of type L40S, A6000 or A40, 4 cores, 48 GB of memory.
- Trains from `data/news/<outlet>_A.jsonl`, writes the run to scratch, and copies `best/`, the checkpoints and `log.jsonl` to `adapters/<outlet>_cpt_r16/` in the project folder.
- It assumes the conda environment `olmo3`, an offline Hugging Face cache on scratch, and the project layout of the account it was written for. For another account, change `PROJ` and the scratch paths.

## How the code was tested

- `prep_news.py` and `train_news.py` were run end to end on a made-up corpus with a tiny random model before going to the cluster, including a corpus in which one outlet lacks a year, and a stopped and resumed run.
- Two short jobs on the cluster (12 steps and 4 steps) checked speed, memory and the two checks before the real runs.
- The six files in `code/` are byte-identical to the ones on Oscar that produced the models; this was compared with `sha256sum` on the cluster on 2026-12-09. The two files in `ops/` were compared when they were uploaded.

## What is not in here

- **Articles and adapters.** BIGNEWS is licensed CC BY-NC-SA 4.0 and was obtained from its authors on request. The article files stay on Oscar, and the adapters are not to be published.
- **The download helper** for the raw files, because it contains the authors' private share links.
- **`survey_format.py` and `items.json`**, which Check 2 uses. They belong to the main project code; `survey_format.py` is in the `code/` folder of the handoff of 2026-11-24.
- **The training code of the other groups**: `train_lora.py` (SFT) and `train_group.py` (method B, with the reward) are in that same handoff folder. By the project record, the method-B and evaluation scripts were also bundled on 2026-12-10 as `partisan-sim-training-code.zip`; that bundle does not hold `train_lora.py`.
- **Evaluation code.** No ANES or A1R evaluation of the news models has been run.

## Loading a trained adapter

The adapters are ordinary PEFT LoRA adapters and load like the SFT ones:

```python
from transformers import AutoModelForCausalLM
from peft import PeftModel
base = AutoModelForCausalLM.from_pretrained("allenai/Olmo-3-1025-7B")
model = PeftModel.from_pretrained(base, "adapters/fox_cpt_r16/best")
```
