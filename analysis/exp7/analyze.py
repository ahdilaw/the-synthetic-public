import pandas as pd

d = pd.read_csv("analysis/a1r/individual_matched.csv")
d = d[d.exp.isin([1,7])].copy()

cols = [
    "human_pre", "model_pre",
    "human_delta", "model_delta"
]

all_people = d.copy()
all_people["party"] = "Overall"

d = pd.concat([d, all_people], ignore_index=True)

def summarize(keys, filename):
    s = d.groupby(
        keys + ["model"]
    )[cols].mean().reset_index()

    s = s.pivot(
        index=keys,
        columns="model",
        values=cols
    )

    s.columns = [
        f"{metric}_{model}"
        for metric, model in s.columns
    ]

    s = s.reset_index()

    for metric in ["human_pre", "human_delta"]:
        assert (
            s[f"{metric}_Base"] -
            s[f"{metric}_FOX CPT"]
        ).abs().max() < 1e-8

        s[metric] = s[f"{metric}_Base"]

        s = s.drop(columns=[
            f"{metric}_Base",
            f"{metric}_FOX CPT"
        ])

    s.to_csv(f"analysis/exp7/{filename}.csv", index=False)
    return s

overall = summarize(
    ["temperature","party"],
    "overall"
)

category = summarize(
    ["temperature","party","type"],
    "by_category"
)

question = summarize(
    ["temperature","party","type","question"],
    "by_question"
)

static = [
    "human_pre",
    "model_pre_Base",
    "model_pre_FOX CPT"
]

dynamic = [
    "human_delta",
    "model_delta_Base",
    "model_delta_FOX CPT"
]

for t in [0,1]:
    for party in ["Overall","Dem","Rep"]:

        print(f"\n===== T={t} | {party} =====")

        o = overall[
            (overall.temperature == t) &
            (overall.party == party)
        ]

        s = category[
            (category.temperature == t) &
            (category.party == party)
        ]

        print("\nOVERALL")
        print(o[static+dynamic].round(4).to_string(index=False))

        print("\nSTATIC FIDELITY")
        print(s[["type"]+static].round(4).to_string(index=False))

        print("\nDYNAMIC FIDELITY")
        print(s[["type"]+dynamic].round(4).to_string(index=False))

print("\nSaved all tables to analysis/exp7/")
