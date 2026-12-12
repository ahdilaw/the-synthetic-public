# 党派选民模拟：微调（SFT）代码包

这个包包含把 ANES 2020 问卷数据处理成训练文档、并在 Olmo 3 7B base 上训练两个 LoRA 适配器（民主党、共和党各一个）的全部代码。打包日期 2026-12-10，代码与 2026-11-16 在布朗大学 Oscar 集群上实际跑出结果的版本一致。

不包含：ANES 原始数据和处理后的受访者数据（需要自己下载后用脚本生成，见第 4 节）、训练好的适配器、A1R 测试脚本（还没写）。

## 1. 目录

| 文件 | 作用 |
| --- | --- |
| `code/prep_anes.py` | ANES CSV → 每位受访者一条训练记录，并划分训练 / 留出 |
| `code/survey_format.py` | 提问格式和分词方式。训练和以后的测试都必须用它，保证两边一致 |
| `code/train_lora.py` | 训练一个党派的 LoRA 适配器，每轮结束在留出受访者上评估 |
| `code/run_train.sbatch` | Oscar（Slurm）上的任务脚本 |
| `code/parse_codebook.py`、`code/build_items.py` | 从 ANES 手册生成题目清单。结果已附在 `data/items_spec.json`，一般不需要重跑 |
| `data/items_spec.json` | 143 道题的清单：变量名、类别、题目文本、分制、原始取值到答案数字的对应 |
| `data/expected_stats.json`、`data/expected_md5.txt` | 第 4 节处理结果应有的人数和校验码，用来核对 |
| `tests/make_toy.py` | 生成一个很小的随机模型和假数据，用来在没有显卡的机器上检查代码能否运行 |
| `requirements.txt` | 依赖 |

## 2. 环境

- Python 3.9 以上。`prep_anes.py` 只用标准库。
- 训练需要 `torch`、`transformers`（需支持 Olmo 3，即 4.57 以上；实际使用的是 5.23.0）、`peft`。
- 实际跑通的组合：Oscar 上 torch 2.6.0+cu124、transformers 5.23.0、Python 3.11。
- 显卡：单张 48 GB（A40 / A6000 / L40S）。实测显存峰值约 18 GB。24 GB 的卡没有试过。

## 3. 快速自检（约 1 分钟，不需要显卡和 ANES 数据）

在包的根目录运行：

```bash
pip install -r requirements.txt
python tests/make_toy.py --out /tmp/toy
python code/train_lora.py --model /tmp/toy/model --party dem --data_dir /tmp/toy/data \
    --out_dir /tmp/toy/run --max_docs 32 --grad_accum 4 --max_items 12 --eval_people 4 --lr 1e-3
```

最后应输出一行 `{"event": "done", ...}`，并在 `/tmp/toy/run` 下生成 `best/`、`epoch_1/`、`log.jsonl`。假数据的答案是随机的，损失数字没有意义，这一步只检查代码能跑。

## 4. 完整流程

### 4.1 准备 ANES 数据

在 https://electionstudies.org/data-center/2020-time-series-study/ 注册后下载 2022-02-10 版的 CSV（`anes_timeseries_2020_csv_20220210.csv`，8,280 行、1,771 列）。网站会拒绝命令行下载，需要用浏览器。

### 4.2 生成训练记录

```bash
python code/prep_anes.py \
    --csv /path/to/anes_timeseries_2020_csv_20220210.csv \
    --items data/items_spec.json \
    --out data/processed
```

输出 `data/processed/` 下的 6 个文件：`items.json`（每题多一个 `heldout` 标记）、`dem_train.jsonl`、`dem_heldout.jsonl`、`rep_train.jsonl`、`rep_heldout.jsonl`、`stats.json`。

核对：

```bash
cd data/processed && md5sum -c ../expected_md5.txt
```

全部 OK 说明和已有结果用的是同一份数据。这一步在 Python 3.9 和 3.13 上都验证过逐字节一致。

处理规则：
- 党派用 7 级党派认同 `V201231x`：1–3 为民主党，5–7 为共和党（含"偏向某党"的独立人士），纯独立人士不用。
- 每个党派留出 20% 的受访者；每个议题类别内留出约 15% 的题（共 24 道），留出题不出现在任何训练文档里。随机种子 20261116。
- "不知道"和拒答的题从该受访者的记录里略去。不使用抽样权重。
- 应得人数：民主党训练 3,069、留出 767；共和党训练 2,753、留出 688。

### 4.3 训练

Oscar 上（先把 `run_train.sbatch` 里的路径改成自己的；脚本默认代码在 `~/partisan-sim/code`、数据在 `~/partisan-sim/data/processed`、输出在 scratch）：

```bash
mkdir -p /oscar/scratch/$USER/projects/partisan-sim/logs
cd ~/partisan-sim/code
TAG=r16_q48 sbatch -J lora-dem -t 47:00:00 run_train.sbatch dem --max_items 48 --epochs 4 --eval_people 100
TAG=r16_q48 sbatch -J lora-rep -t 47:00:00 run_train.sbatch rep --max_items 48 --epochs 4 --eval_people 100
```

其他机器上直接运行：

```bash
python code/train_lora.py --party dem --data_dir data/processed --out_dir runs/dem \
    --max_items 48 --epochs 4 --eval_people 100
```

第一次运行会从 Hugging Face 下载 `allenai/Olmo-3-1025-7B`（约 15 GB）。

在 A40 上的实测：约每秒 800–1,100 个 token，民主党 12.5 小时，共和党 15.5 小时。

### 4.4 输出

`--out_dir` 下：
- `epoch_1/` … `epoch_4/`：每轮结束时的适配器（各约 160 MB）。
- `best/`：按留出受访者上的损失选出的最好一轮。
- `log.jsonl`：每 10 步一条训练记录，每轮一条评估记录。

`run_train.sbatch` 结束时会把 `best/` 和 `log.jsonl` 复制到 `~/partisan-sim/adapters/`，因为 Oscar 的 scratch 会清理 30 天未读取的文件。

## 5. 训练设置

| 设置 | 取值 | 对应参数 |
| --- | --- | --- |
| 基础模型 | `allenai/Olmo-3-1025-7B`，纯续写，不用聊天模板 | `--model` |
| 损失 | 只在答案 token 上算交叉熵；题目文字和身份块不计损失 | |
| 每篇文档的题数 | 48（从该受访者答过的训练题里随机抽并打乱，每次重抽） | `--max_items` |
| 身份块 | 50% 的概率放在文档开头 | `--identity_prob` |
| LoRA | 秩 16，alpha 32，dropout 0.05，加在每层的 `q_proj`、`k_proj`、`v_proj`、`o_proj`、`gate_proj`、`up_proj`、`down_proj` | `--rank` `--alpha` `--dropout` |
| 优化 | AdamW，学习率 1e-4，5% 预热后余弦衰减，梯度裁剪 1.0 | `--lr` `--warmup_frac` |
| 批大小 | 每次 1 篇文档，累积 8 篇更新一次 | `--grad_accum` |
| 轮数 | 4 | `--epochs` |
| 精度与显存 | bf16，开启梯度检查点 | `--no_grad_ckpt` 可关闭 |
| 评估人数 | 每党 100 名留出受访者 | `--eval_people` |
| 随机种子 | 20261116 | `--seed` |

超参数是常用的起点值，没有调过；每个党派只跑了一次。

## 6. 文档格式

一道题（第二行末尾有一个空格，答案紧跟其后，且答案正好是一个 token）：

```
Question: Do you think the number of immigrants from foreign countries who are permitted to come to the United States to live should be increased a lot, increased a little, left the same as it is now, decreased a little, or decreased a lot? (1 = Increased a lot, 2 = Increased a little, 3 = Left the same as it is now, 4 = Decreased a little, 5 = Decreased a lot)
Answer on a scale from 1 to 5: 3
```

题目之间空一行。身份块在文档开头，格式如下，缺失的项会略去：

```
Question: What is your political party affiliation?
Answer: Strong Democrat

Question: What is your age group?
Answer: 45-59

Question: What is your gender?
Answer: Male

Question: What is your race or ethnicity?
Answer: Black, non-Hispanic

Question: What is the highest level of education you have completed?
Answer: Some college
```

三个容易出错的地方：
- 提示末尾的空格不能省。不带空格时原版模型只有约 40% 的概率去填数字，带空格后在 98% 以上。
- 文档是各部分分别分词后拼接的（见 `SurveyFormatter.build`），不是整段文字一次分词。写测试脚本时要调用同一个模块，不要自己拼字符串。
- `train_lora.py` 启动时会检查数字 0–100 是否都是单个 token、提示是否以单独的空格 token 结尾。换模型时如果这里报错，说明该分词器不满足这个格式的前提。

## 7. 已有结果（供核对）

每党 100 名留出受访者，不给身份。指标是真实答案的平均负对数似然（在该题有效分值上归一化，自然对数），越低越好。`log.jsonl` 里对应 `no_identity` 下的 `nll_valid`。

| 阶段 | 民主党：训练题 | 民主党：留出题 | 共和党：训练题 | 共和党：留出题 |
| --- | --- | --- | --- | --- |
| 训练前（原版模型） | 1.82 | 1.85 | 1.90 | 1.95 |
| 第 1 轮后 | 1.35 | 1.45 | 1.44 | 1.62 |
| 第 4 轮后（选中） | 1.31 | 1.46 | 1.40 | 1.59 |

参照：按本党训练集的答题比例来猜是 1.50 / 1.45（民主党）和 1.55 / 1.57（共和党）；均匀乱猜约 2.32。

## 8. 注意事项

- **不开梯度检查点会显存不足。** 在 46 GB 的 A40 上，每篇 60 题、关掉梯度检查点时第一步就报错。
- **每篇文档放全部题目太慢。** 约 9,000 token 一篇，A40 上 3 轮要 45 小时左右，所以改成了每篇 48 题。
- **约 50 道题的问句经过补全或统一**（0–100 好感度题、歧视程度题、`V202255x`、`V202252x`、`V201366`–`V201369`），与受访者实际看到的措辞不完全一致。其中 `V202252x` 的引导语是按 ANES 的惯用措辞写的，还没有对照问卷核实。具体改动都在 `build_items.py` 末尾的"manual corrections"一段。
- **重跑 `build_items.py` 时会打印 1 条 PROBLEM**（`V202252x`），这是在人工修正之前报的，修正后的文本是完整的，可以忽略。
- **`parse_codebook.py` 依赖 `pdftotext -layout` 的输出排版**，不同版本的 poppler 可能排得不一样。除非要改选题，否则直接用附带的 `data/items_spec.json`。
- **选哪一轮的规则**是"全部题合并"的损失（代码里的 `score`）。按这个规则两党都选中第 4 轮；如果只看留出题，民主党会是第 1 轮，差 0.01。
- **留出的数据只用于检查和选轮次，A1R 不参与任何选择。**
- `train_lora.py` 不支持断点续训；中断后只能从头跑，已保存的 `epoch_k/` 可以直接拿来用。
