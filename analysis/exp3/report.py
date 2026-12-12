import pandas as pd
from pathlib import Path

D = Path("analysis/exp3")
OUT = Path("analysis/results_tables/EXP3_Rep_SFT.md")

overall = pd.read_csv(D/"overall.csv")
category = pd.read_csv(D/"by_category.csv")
question = pd.read_csv(D/"by_question.csv")

dem = pd.read_csv("analysis/exp2/by_category.csv")

parts = ["# EXP3 — Republican Supervised Fine-Tuning"]

def table(title, headers, rows):
    parts.append("## " + title)
    parts.append(
        "| " + " | ".join(headers) + " |\n"
        + "| " + " | ".join(["---"]*len(headers)) + " |\n"
        + "\n".join(
            "| " + " | ".join(map(str,r)) + " |"
            for r in rows
        )
    )

parts.append("""
## Configuration

- Base: OLMo 3 7B
- Adapter: sft_rep_epoch4
- Training: Republican ANES survey responses
- Evaluation: America in One Room (2019)
- 72 questions, 326 partisan personas
- 21,520 valid matched human response pairs
- Primary population: Republicans
- Secondary population: Democrats
- Decoding: T=0 and T=1
""")

def compare(d, metric, key, order):
    rows = []

    for name in order:
        a = d[(d[key]==name)&(d.temperature==0)].iloc[0]
        b = d[(d[key]==name)&(d.temperature==1)].iloc[0]

        assert abs(a[f"human_{metric}"] -
                   b[f"human_{metric}"]) < 1e-8

        values = [
            a[f"human_{metric}"],
            a[f"model_{metric}_Base"],
            a[f"model_{metric}_Rep SFT"],
            b[f"model_{metric}_Base"],
            b[f"model_{metric}_Rep SFT"]
        ]

        fmt = "+.4f" if metric=="delta" else ".4f"
        rows.append([name]+[format(v,fmt) for v in values])

    return rows

headers = [
    "Population", "Human", "Base T=0",
    "Rep SFT T=0", "Base T=1", "Rep SFT T=1"
]

for metric, title in [
    ("pre","Aggregate Static Fidelity"),
    ("delta","Aggregate Dynamic Fidelity")
]:
    table(title,headers,compare(
        overall,metric,"party",["Dem","Rep","Overall"]
    ))

cats = ["policy","factual","values","efficacy","outgroup"]

for party in ["Rep","Dem","Overall"]:
    s = category[category.party==party]

    for metric,title in [
        ("pre","Static Fidelity"),
        ("delta","Dynamic Fidelity")
    ]:
        table(
            f"{title} — {party}",
            ["Category"]+headers[1:],
            compare(s,metric,"type",cats)
        )

# Question-level outgroup results
for party in ["Overall","Rep","Dem"]:
    s = question[
        (question.party==party)&
        (question.type=="outgroup")
    ]

    table(
        f"Outgroup Question-level Shifts — {party}",
        ["Question"]+headers[1:],
        compare(s,"delta","question",
                sorted(s.question.unique()))
    )

# Direct SFT comparison
for t in [0,1]:
    rows = []

    for party in ["Dem","Rep","Overall"]:
        a = category[
            (category.party==party)&
            (category.type=="outgroup")&
            (category.temperature==t)
        ].iloc[0]

        b = dem[
            (dem.party==party)&
            (dem.type=="outgroup")&
            (dem.temperature==t)
        ].iloc[0]

        vals = [
            a.human_delta,
            a.model_delta_Base,
            b["model_delta_Dem SFT"],
            a["model_delta_Rep SFT"]
        ]

        rows.append([party]+[f"{v:+.4f}" for v in vals])

    table(
        f"SFT Asymmetry — Outgroup T={t}",
        ["Population","Human","Base","Dem SFT","Rep SFT"],
        rows
    )

table(
    "Comparison with EMNLP",
    ["Model","Outgroup Delta"],
    [
        ["A1R full cohort","-0.2122"],
        ["GPT-5.1","+0.50"],
        ["Gemini 2.0 Flash","-1.36"],
        ["Claude 4.5","-1.04"],
        ["Llama 3.3 70B","-1.42"],
        ["DeepSeek V3","+0.02"],
        ["A1R partisan cohort","-0.1846"],
        ["OLMo Base T=0","-1.4604"],
        ["Dem SFT T=0","-0.0389"],
        ["Rep SFT T=0","-3.9180"],
        ["OLMo Base T=1","-0.0636"],
        ["Dem SFT T=1","-0.2447"],
        ["Rep SFT T=1","-0.2242"]
    ]
)

parts.append("""
## Key Findings

1. Republican SFT does not improve the overall initial
   opinion mean for Republican personas at either temperature.

2. The static-dynamic fidelity disconnect persists.
   Republican aggregate dynamic fidelity deteriorates
   relative to Base at both temperatures.

3. Greedy outgroup overshoot is amplified by Republican
   SFT, whereas Democratic SFT suppresses it.

4. Under stochastic decoding, both SFT adapters produce
   substantially closer aggregate outgroup shifts.

5. The effects of partisan SFT are asymmetric,
   category-dependent and decoding-dependent.

## Methodological Notes

- Static fidelity: pre-poll means only.
- Dynamic fidelity: signed post-minus-pre shifts.
- Identical matched human response pairs across models.
- Aggregation weights each valid response pair equally.
- Original response polarity retained, including Q16D.
- Aggregate shifts do not establish question-level fidelity.
- Historical EMNLP results use different cohort sizes.
- T=1 represents one sampled realization per prompt.
- Findings remain descriptive, pending statistical testing.
- One adapter per party; training-seed variability is unknown.

## Source Files

- analysis/exp3/overall.csv
- analysis/exp3/by_category.csv
- analysis/exp3/by_question.csv
- analysis/exp2/by_category.csv
- e/exp3/sft_rep_paired.csv
""")

OUT.write_text("\n\n".join(parts)+"\n")
print("Saved:",OUT)
