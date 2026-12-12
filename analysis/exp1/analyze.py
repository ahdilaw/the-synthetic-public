import pandas as pd

d = pd.read_csv("analysis/a1r/individual_matched.csv")
d = d[d.exp == 1].copy()

cols = [
    "human_pre", "model_pre",
    "human_delta", "model_delta"
]

d = d.rename(columns={"model":"model_name"})

def summarize(keys, filename):
    s = d.groupby(keys)[cols].mean().reset_index()
    s.to_csv(f"analysis/exp1/{filename}.csv", index=False)
    return s

# Overall results
overall = summarize(
    ["temperature"],
    "overall"
)

# Results by question category
category = summarize(
    ["temperature", "type"],
    "by_category"
)

# Results for every question
question = summarize(
    ["temperature", "type", "question"],
    "by_question"
)

# Democrat and Republican results
party = summarize(
    ["temperature", "party", "type"],
    "by_party_category"
)

party_question = summarize(
    ["temperature", "party", "type", "question"],
    "by_party_question"
)

for t in [0, 1]:
    print(f"\n========== TEMPERATURE {t} ==========")

    print("\nSTATIC FIDELITY")
    print(category[category.temperature == t][[
        "type", "human_pre", "model_pre"
    ]].round(4).to_string(index=False))

    print("\nDYNAMIC FIDELITY")
    print(category[category.temperature == t][[
        "type", "human_delta", "model_delta"
    ]].round(4).to_string(index=False))

    print("\nOUTGROUP QUESTIONS")
    print(question[
        (question.temperature == t) &
        (question.type == "outgroup")
    ].round(4).to_string(index=False))

print("\nSaved all tables to analysis/exp1/")
