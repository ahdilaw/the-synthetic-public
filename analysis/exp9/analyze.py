import pandas as pd
from pathlib import Path

OUT = Path("analysis/exp9")

models = {
    "base": "Base",
    "sft_dem_epoch4": "Dem SFT",
    "sft_rep_epoch4": "Rep SFT",
    "grp_dem_update384": "Dem RL",
    "grp_rep_update384": "Rep RL",
    "cnn_cpt_r16": "CNN CPT",
    "fox_cpt_r16": "FOX CPT"
}

d = pd.read_csv("e/exp9/no_persona_paired.csv")
d["model"] = d.model.replace(models)
d["question"] = d.question.str.upper()

assert len(d) == 469
assert d.model.nunique() == 7
assert d.question.nunique() == 67
assert not d.duplicated(["model","question"]).any()

# Full-persona results on identical questions
f = pd.read_csv("analysis/a1r/individual_matched.csv")
f = f[f.question.isin(d.question.unique())]

f = f.groupby(
    ["model","temperature","question","type"]
)[[
    "human_pre","human_delta",
    "model_pre","model_delta"
]].mean().reset_index()

f = f.rename(columns={
    "model_pre":"persona_pre",
    "model_delta":"persona_delta"
})

rows = []

for t in [0,1]:
    w = d[["model","question",
           f"pre_T{t}",f"post_T{t}"]].copy()

    w["temperature"] = t
    w["no_persona_pre"] = w[f"pre_T{t}"]
    w["no_persona_delta"] = (
        w[f"post_T{t}"] - w[f"pre_T{t}"]
    )

    rows.append(w[[
        "model","question","temperature",
        "no_persona_pre","no_persona_delta"
    ]])

n = pd.concat(rows,ignore_index=True)

w = f.merge(
    n,on=["model","question","temperature"],
    validate="one_to_one"
)

assert len(w) == 938

cols = [
    "human_pre","persona_pre","no_persona_pre",
    "human_delta","persona_delta","no_persona_delta"
]

overall = w.groupby(
    ["model","temperature"]
)[cols].mean().reset_index()

category = w.groupby(
    ["model","temperature","type"]
)[cols].mean().reset_index()

w.to_csv(OUT/"by_question.csv",index=False)
overall.to_csv(OUT/"overall.csv",index=False)
category.to_csv(OUT/"by_category.csv",index=False)

for t in [0,1]:
    s = overall[overall.temperature==t]

    print(f"\n===== T={t} =====")

    print("\nSTATIC FIDELITY")
    print(s[["model"]+cols[:3]]
          .round(4).to_string(index=False))

    print("\nDYNAMIC FIDELITY")
    print(s[["model"]+cols[3:]]
          .round(4).to_string(index=False))

    print("\nCATEGORY-WISE DYNAMIC FIDELITY")
    print(category[category.temperature==t][
        ["model","type"]+cols[3:]
    ].round(4).to_string(index=False))

print("\nSaved:",OUT)
