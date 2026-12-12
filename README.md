# The Synthetic Public

## Can Language Models Learn to Be Partisans?

Ahmed Wali, Jinting He, George Konidaris
Brown University

We investigate what language models learn about human
populations through survey supervision, group distribution
matching and continued pretraining on news articles.

### Repository

- `code/` - Model training and data preparation
- `scripts/` - Prompt construction and evaluation
- `e/` - Experiment-specific inference scripts
- `analysis/` - Statistical analysis
- `analysis/results_tables/` - Results from all 12 experiments

### Data

- ANES 2020
- America in One Room (2019)
- BIGNEWS

Original datasets must be obtained from their respective
providers.

Base model: allenai/Olmo-3-1025-7B

## Paper

[The Synthetic Public: Can Language Models Learn to Be Partisans?](https://drive.google.com/file/d/1oDy9NuzzE2VIel93X6pz9LSuGzlu7vvQ/view)

## Model Checkpoints

| Model | Hugging Face |
|---|---|
| Democratic SFT | [Download](https://huggingface.co//synthetic-public-sft-dem) |
| Republican SFT | [Download](https://huggingface.co//synthetic-public-sft-rep) |
| Democratic GDM | [Download](https://huggingface.co//synthetic-public-gdm-dem) |
| Republican GDM | [Download](https://huggingface.co//synthetic-public-gdm-rep) |
| CNN CPT | [Download](https://huggingface.co//synthetic-public-cpt-cnn) |
| Fox News CPT | [Download](https://huggingface.co//synthetic-public-cpt-fox) |

Base model: https://huggingface.co/allenai/Olmo-3-1025-7B

## Datasets

| Dataset | Purpose | Source |
|---|---|---|
| ANES 2020 | Survey training and behavioral evaluation | [ANES](https://electionstudies.org/data-center/2020-time-series-study/) |
| America in One Room | Opinion and deliberation evaluation | [Harvard Dataverse](https://doi.org/10.7910/DVN/KJ8IH2) |
| BIGNEWS | CNN and Fox continued pretraining | [Dataset access](https://huggingface.co/launch/POLITICS) |

Aggregate experimental results are provided in the analysis directory.
Original datasets remain subject to their respective usage terms.
