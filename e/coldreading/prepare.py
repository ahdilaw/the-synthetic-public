import pandas as pd

path = "datasets/ANES/anes_timeseries_2020_csv_20220210.csv"

questions = [f"V202{i}" for i in range(561,570)]
questions += ["V201589","V201590","V201606","V202469"]

mapping = {
    "V200001": "caseid",
    "V201231x": "party_strength",
    "V201507x": "age",
    "V201600": "sex",
    "V201549x": "race",
    "V201511x": "education"
}

d = pd.read_csv(path, usecols=list(mapping)+questions)
d = d.rename(columns=mapping)
d = d.apply(pd.to_numeric, errors="coerce")

print("Total respondents:", len(d))

d = d[d.party_strength.isin([1,2,3,5,6,7])]
print("Partisan respondents:", len(d))

d = d[
    d.age.between(18,80) &
    d.sex.isin([1,2]) &
    d.race.isin(range(1,7)) &
    d.education.isin(range(1,6))
].copy()

d["age_group"] = pd.cut(
    d.age,
    bins=[18,25,35,45,55,65,75,81],
    labels=["18-24","25-34","35-44","45-54",
            "55-64","65-74","75+"],
    right=False
)

key = ["party_strength","age_group","sex","race","education"]

d["bin_id"] = d.groupby(key, observed=True).ngroup()

bins = d.groupby(
    ["bin_id"]+key, observed=True
).size().reset_index(name="n_people")

r = d.melt(
    id_vars=["caseid","bin_id"],
    value_vars=questions,
    var_name="question",
    value_name="answer"
)

r = r[r.answer.isin([1,2])].copy()
r["yes"] = (r.answer == 1).astype(int)

gt = r.groupby(["bin_id","question"]).yes.agg(
    n_yes="sum",
    n_valid="count",
    human_p_yes="mean"
).reset_index()

gt["n_no"] = gt.n_valid - gt.n_yes
gt["human_p_no"] = 1 - gt.human_p_yes

bins.to_csv("e/coldreading/bins.csv", index=False)
r.to_csv("e/coldreading/human_responses.csv", index=False)
gt.to_csv("e/coldreading/ground_truth.csv", index=False)

print("\n===== PERSONA STATISTICS =====")
print("Usable respondents:", len(d))
print("Unique bins:", len(bins))
print("Average bin size:", round(bins.n_people.mean(),2))
print("Singleton bins:", (bins.n_people==1).sum())
print("Bins with >= 5 people:", (bins.n_people>=5).sum())
print("Bins with >= 10 people:", (bins.n_people>=10).sum())

print("\n===== PARTY DISTRIBUTION =====")
print(bins.groupby("party_strength").n_people.agg(["count","sum"]))

print("\n===== EXPERIMENT SIZE =====")
print("Questions:", len(questions))
print("Human valid responses:", len(r))
print("Forward passes per model:", len(gt))
print("Total forward passes (3 models):", 3*len(gt))
print("Total answer probabilities:", 6*len(gt))

print("\n===== EXAMPLE BINS =====")
print(bins.head(10).to_string(index=False))
