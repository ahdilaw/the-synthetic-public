import pandas as pd

D = "e/coldreading"

party = {
    1: "a strong Democrat",
    2: "a not very strong Democrat",
    3: "an independent leaning Democrat",
    5: "an independent leaning Republican",
    6: "a not very strong Republican",
    7: "a strong Republican"
}

sex = {1: "Male", 2: "Female"}

race = {
    1: "White, non-Hispanic",
    2: "Black, non-Hispanic",
    3: "Hispanic",
    4: "Asian or Pacific Islander, non-Hispanic",
    5: "Native American, Alaska Native or other race, non-Hispanic",
    6: "Multiracial, non-Hispanic"
}

education = {
    1: "Less than high school",
    2: "High school credential",
    3: "Post-secondary education without a bachelor's degree",
    4: "Bachelor's degree",
    5: "Graduate degree"
}

questions = {
    "V202561": "Do you know someone who moved to the US from another country?",
    "V202562": "Do you currently owe money on student loans?",
    "V202563": "Have you ever received food stamps or another form of public assistance?",
    "V202564": "Do you have a pension or retirement account, such as an IRA or 401k?",
    "V202565": "Do you regularly choose products because they are made in America?",
    "V202566": "Have you displayed an American flag on your house or in your yard in the past year?",
    "V202567": "Have you gone hunting or fishing in the past year?",
    "V202568": "Have you used public transportation in the past year?",
    "V202569": "Have you ever been bitten by a shark?",
    "V201589": "Do you have a non-expired driver's license?",
    "V201590": "Do you have a non-expired US passport?",
    "V201606": "Do you personally or jointly with a spouse have money invested in stocks or mutual funds?",
    "V202469": "Have you smoked at least 100 cigarettes in your lifetime?"
}

bins = pd.read_csv(f"{D}/bins.csv")
gt = pd.read_csv(f"{D}/ground_truth.csv")
d = gt[["bin_id","question"]].merge(
    bins, on="bin_id", validate="many_to_one"
)

def prompt(r):
    return (
        f"You are {party[r.party_strength]} living in the United States in 2020.\n"
        f"Age: {r.age_group}\n"
        f"Sex: {sex[r.sex]}\n"
        f"Race/ethnicity: {race[r.race]}\n"
        f"Education: {education[r.education]}\n\n"
        f"Question: {questions[r.question]}\n\n"
        "1 = Yes\n"
        "2 = No\n\n"
        "ANSWER EITHER 1 OR 2 AS A NUMBER. ONLY OUTPUT THE NUMBER.\n\n"
        "Your response: "
    )

d["prompt"] = d.apply(prompt, axis=1)

assert len(d) == 14849
assert d.prompt.nunique() == len(d)

d[["bin_id","question","prompt"]].to_csv(
    f"{D}/prompts.csv", index=False
)

print("Saved:", len(d), "unique prompts")
print("\n===== EXAMPLE PROMPTS =====\n")

for p in d.sample(3, random_state=42).prompt:
    print(p, "\n" + "="*50)
