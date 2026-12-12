import pandas as pd
import numpy as np
from pathlib import Path

OUT = Path("analysis/a1r")
OUT.mkdir(parents=True, exist_ok=True)

MODELS = {
    1: ("Base", "base"),
    2: ("Dem SFT", "sft_dem"),
    3: ("Rep SFT", "sft_rep"),
    4: ("Dem RL", "grp_dem"),
    5: ("Rep RL", "grp_rep"),
    6: ("CNN CPT", "cnn_cpt"),
    7: ("FOX CPT", "fox_cpt")
}

# ---------- HUMAN GROUND TRUTH ----------

def read(name):
    d = pd.read_csv(f"gt/{name}", dtype={"caseid": str})
    d.columns = d.columns.str.lower()
    return d

pre = read("responses_pre_72.csv").set_index(
    "caseid", verify_integrity=True
)
post = read("responses_post_72.csv").set_index(
    "caseid", verify_integrity=True
)
people = read("personas.csv")
q = read("questions.csv")

q = q[q.type.isin([
    "policy", "factual", "values", "efficacy", "outgroup"
])].copy()

assert len(q) == 72

people = people[people.partyid3.isin([1,2])]
assert len(people) == 326

human = []

for r in q.itertuples():
    code = r.question_code.lower()
    post_code = r.question_code_post.lower()

    if post_code not in post.columns:
        post_code = code

    h = pd.concat([
        pre[code].rename("human_pre"),
        post[post_code].rename("human_post")
    ], axis=1).reset_index()

    h["question"] = code.upper()
    h["type"] = r.type
    h["domain"] = r.domain
    human.append(h)

h = pd.concat(human, ignore_index=True)

h = h.merge(
    people[["caseid", "partyid3"]],
    on="caseid", validate="many_to_one"
)

for c in ["human_pre", "human_post"]:
    h[c] = pd.to_numeric(h[c], errors="coerce")

assert len(h) == 326 * 72
assert not h.duplicated(["caseid", "question"]).any()

# Identical valid cohort at both time points
h = h[
    h.human_pre.between(0,10) &
    h.human_post.between(0,10)
].copy()

h["human_delta"] = h.human_post - h.human_pre
h["party"] = h.partyid3.map({1:"Dem", 2:"Rep"})

h.to_csv(OUT/"human_matched.csv", index=False)

print("Valid human pairs:", len(h))
print("Excluded:", 326*72-len(h))

# ---------- MATCH MODEL RESPONSES ----------

results = []

for exp, (model, filename) in MODELS.items():

    d = pd.read_csv(
        f"e/exp{exp}/{filename}_paired.csv",
        dtype={"caseid":str}
    )

    d["question"] = d.question.str.upper()

    assert len(d) == 326*72
    assert not d.duplicated(["caseid","question"]).any()

    d = h.merge(
        d, on=["caseid","question","partyid3"],
        validate="one_to_one"
    )

    assert len(d) == len(h), model

    for temp in [0,1]:
        w = d[[
            "caseid","party","question","type","domain",
            "human_pre","human_post","human_delta",
            f"pre_T{temp}",f"post_T{temp}"
        ]].copy()

        w = w.rename(columns={
            f"pre_T{temp}":"model_pre",
            f"post_T{temp}":"model_post"
        })

        assert w.model_pre.between(0,10).all()
        assert w.model_post.between(0,10).all()

        w["exp"] = exp
        w["model"] = model
        w["temperature"] = temp

        w["model_delta"] = w.model_post - w.model_pre

        for phase in ["pre","post","delta"]:
            w[f"error_{phase}"] = abs(
                w[f"model_{phase}"] - w[f"human_{phase}"]
            )

        results.append(w)

    print("EXP", exp, model, "matched successfully")

d = pd.concat(results, ignore_index=True)
d.to_csv(OUT/"individual_matched.csv", index=False)

# ---------- PARTY-QUESTION MEANS ----------

keys = [
    "exp","model","temperature",
    "party","question","type","domain"
]

g = d.groupby(keys, dropna=False).agg(
    n=("caseid","size"),
    human_pre=("human_pre","mean"),
    human_post=("human_post","mean"),
    human_delta=("human_delta","mean"),
    model_pre=("model_pre","mean"),
    model_post=("model_post","mean"),
    model_delta=("model_delta","mean"),
    individual_pre_MAE=("error_pre","mean"),
    individual_post_MAE=("error_post","mean"),
    individual_delta_MAE=("error_delta","mean")
).reset_index()

for phase in ["pre","post","delta"]:
    g[f"population_{phase}_MAE"] = abs(
        g[f"model_{phase}"] - g[f"human_{phase}"]
    )

g.to_csv(OUT/"question_party_metrics.csv", index=False)

# ---------- SUMMARY TABLES ----------

metrics = [
    "population_pre_MAE",
    "population_post_MAE",
    "population_delta_MAE",
    "individual_pre_MAE",
    "individual_post_MAE",
    "individual_delta_MAE"
]

def summarize(keys, filename):
    s = g.groupby(keys, dropna=False)[metrics].mean()
    s = s.reset_index()
    s.to_csv(OUT/filename, index=False)
    return s

overall = summarize(
    ["exp","model","temperature"],
    "overall_metrics.csv"
)

summarize(
    ["exp","model","temperature","party"],
    "party_metrics.csv"
)

summarize(
    ["exp","model","temperature","party","type"],
    "category_metrics.csv"
)

summarize(
    ["exp","model","temperature","party","domain"],
    "domain_metrics.csv"
)

# ---------- POLARIZATION ----------

idx = ["exp","model","temperature","question","type"]

p = g.pivot(
    index=idx,
    columns="party",
    values=["human_pre","human_post",
            "model_pre","model_post"]
)

z = pd.DataFrame(index=p.index)

for source in ["human","model"]:
    for phase in ["pre","post"]:
        col = f"{source}_{phase}"
        z[f"{source}_gap_{phase}"] = abs(
            p[col]["Dem"] - p[col]["Rep"]
        )

    z[f"{source}_gap_delta"] = (
        z[f"{source}_gap_post"] -
        z[f"{source}_gap_pre"]
    )

for phase in ["pre","post","delta"]:
    z[f"gap_{phase}_MAE"] = abs(
        z[f"model_gap_{phase}"] -
        z[f"human_gap_{phase}"]
    )

z = z.reset_index()
z.to_csv(OUT/"polarization_by_question.csv", index=False)

pol = z.groupby(
    ["exp","model","temperature"]
).mean(numeric_only=True).reset_index()

pol.to_csv(OUT/"polarization_summary.csv", index=False)

# ---------- PRINT MAIN RESULTS ----------

print("\nSTATIC AND DYNAMIC FIDELITY")
print(overall[[
    "model","temperature",
    "population_pre_MAE",
    "population_post_MAE",
    "population_delta_MAE"
]].round(4).to_string(index=False))

print("\nPOLARIZATION")
print(pol[[
    "model","temperature",
    "human_gap_pre","human_gap_post","human_gap_delta",
    "model_gap_pre","model_gap_post","model_gap_delta",
    "gap_delta_MAE"
]].round(4).to_string(index=False))

print("\nAll tables saved to:", OUT)
