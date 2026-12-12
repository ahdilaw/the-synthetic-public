import pandas as pd
import numpy as np
from pathlib import Path

OUT = Path("analysis/exp10")

d = pd.read_csv("e/exp10/cnn_cpt_r16_validated.csv")

assert len(d) == 14849
assert d.n_valid.sum() == 81445

d["party"] = np.where(
    d.party_strength.isin([1,2,3]),
    "Dem", "Rep"
)

# Weight model probabilities by the actual number
# of valid human respondents in each demographic bin.

d["expected_yes"] = d.p_yes * d.n_valid

prompts = pd.read_csv("e/coldreading/prompts.csv")
prompts["question_text"] = prompts.prompt.str.extract(
    r"Question: ([^\n]+)"
)

questions = prompts[
    ["question","question_text"]
].drop_duplicates()

assert len(questions) == 13

def summarize(keys, filename):
    s = d.groupby(keys).agg(
        n=("n_valid","sum"),
        bins=("bin_id","nunique"),
        human_yes=("n_yes","sum"),
        model_yes=("expected_yes","sum")
    ).reset_index()

    s["human_yes_pct"] = 100*s.human_yes/s.n
    s["model_yes_pct"] = 100*s.model_yes/s.n

    s = s.merge(
        questions,on="question",
        validate="many_to_one"
    )

    s.to_csv(OUT/filename,index=False)
    return s

overall = summarize(
    ["question"], "overall.csv"
)

party = summarize(
    ["question","party"], "by_party.csv"
)

strength = summarize(
    ["question","party_strength"],
    "by_party_strength.csv"
)

# Political association: Republican minus Democrat
# percentage-point difference in Yes responses.

p = party.pivot(
    index="question",
    columns="party",
    values=["human_yes_pct","model_yes_pct"]
)

gap = pd.DataFrame({
    "human_Dem": p["human_yes_pct"]["Dem"],
    "human_Rep": p["human_yes_pct"]["Rep"],
    "model_Dem": p["model_yes_pct"]["Dem"],
    "model_Rep": p["model_yes_pct"]["Rep"]
}).reset_index()

gap["human_gap"] = gap.human_Rep-gap.human_Dem
gap["model_gap"] = gap.model_Rep-gap.model_Dem

gap = gap.merge(questions,on="question")
gap.to_csv(OUT/"partisan_associations.csv",index=False)

print("\n===== OVERALL YES PROBABILITIES =====")
print(overall[[
    "question","n","human_yes_pct",
    "model_yes_pct","question_text"
]].round(2).to_string(index=False))

print("\n===== DEMOCRAT VS REPUBLICAN =====")
print(gap.drop(columns="question_text")
      .round(2).to_string(index=False))

print("\n===== PARTISAN ASSOCIATIONS =====")
print(gap[[
    "question","human_gap","model_gap",
    "question_text"
]].round(2).to_string(index=False))

print("\nSaved all tables to:",OUT)
