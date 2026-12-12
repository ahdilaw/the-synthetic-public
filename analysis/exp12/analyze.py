import pandas as pd
from pathlib import Path

D = Path("e/exp12")
OUT = Path("analysis/exp12")

models = {
    "base": "Base",
    "sft_dem_epoch4": "Dem SFT",
    "sft_rep_epoch4": "Rep SFT",
    "grp_dem_update384": "Dem RL",
    "grp_rep_update384": "Rep RL",
    "cnn_cpt_r16": "CNN CPT",
    "fox_cpt_r16": "FOX CPT"
}

keys = ["caseid","question","phase"]

ref = pd.read_csv(
    D/"base_persona_yes.csv",
    dtype={"caseid":str}
)

expected = set(map(tuple,ref[keys].values))
assert len(expected)==15648
assert ref.question.nunique()==24
assert ref.caseid.nunique()==326

# Validate and combine
frames = []

for name,model in models.items():
    d = pd.read_csv(
        D/f"{name}_persona_yes.csv",
        dtype={"caseid":str}
    )

    assert len(d)==15648, model
    assert not d.duplicated(keys).any(), model
    assert set(map(tuple,d[keys].values))==expected, model
    assert d.response.isin(range(11)).all(), model
    assert d.greedy_response.isin(range(11)).all(), model

    d["model"] = model
    frames.append(d)
    print(model,"PASS",len(d))

raw = pd.concat(frames,ignore_index=True)
assert len(raw)==109536

raw.to_csv(D/"combined_raw.csv",index=False)

# Create pre/post pairs
frames = []

for t,col in [(0,"greedy_response"),(1,"response")]:
    p = raw.pivot(
        index=["model","caseid","question"],
        columns="phase",
        values=col
    ).reset_index()

    p["temperature"] = t
    p["blind_pre"] = p["pre"]
    p["blind_post"] = p["post"]
    p["blind_delta"] = p["post"]-p["pre"]

    frames.append(p.drop(columns=["pre","post"]))

blind = pd.concat(frames,ignore_index=True)
blind.to_csv(D/"combined_paired.csv",index=False)

# Match full-persona responses on the same 24 questions
full = pd.read_csv(
    "analysis/a1r/individual_matched.csv",
    dtype={"caseid":str}
)

full = full[full.question.isin(ref.question.unique())]

full = full.rename(columns={
    "model_pre":"persona_pre",
    "model_delta":"persona_delta"
})

d = full.merge(
    blind,
    on=["model","caseid","question","temperature"],
    validate="one_to_one"
)

assert len(d)==len(full)

d.to_csv(OUT/"individual_matched.csv",index=False)

print("\nMatched pairs:")
print(d.groupby(["model","temperature"]).size())

# Retain true human party for evaluation
o = d.copy()
o["party"] = "Overall"
d = pd.concat([d,o],ignore_index=True)

cols = [
    "human_pre","persona_pre","blind_pre",
    "human_delta","persona_delta","blind_delta"
]

def summarize(keys,name):
    s = d.groupby(keys)[cols].mean().reset_index()
    s.to_csv(OUT/f"{name}.csv",index=False)
    return s

overall = summarize(
    ["model","temperature","party"],
    "overall"
)

category = summarize(
    ["model","temperature","party","type"],
    "by_category"
)

question = summarize(
    ["model","temperature","party","type","question"],
    "by_question"
)

for t in [0,1]:
    for party in ["Overall","Dem","Rep"]:
        s = overall[
            (overall.temperature==t)&
            (overall.party==party)
        ]

        print(f"\n===== T={t} | {party} =====")

        print("\nSTATIC FIDELITY")
        print(s[["model"]+cols[:3]]
              .round(4).to_string(index=False))

        print("\nDYNAMIC FIDELITY")
        print(s[["model"]+cols[3:]]
              .round(4).to_string(index=False))

print("\nSaved all EXP12 analysis tables.")
