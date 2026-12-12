import pandas as pd
from pathlib import Path

D = Path("analysis/exp4")
OUT = Path("analysis/results_tables/EXP4_Dem_RL.md")
OUT.parent.mkdir(parents=True, exist_ok=True)

overall = pd.read_csv(D/"overall.csv")
category = pd.read_csv(D/"by_category.csv")
question = pd.read_csv(D/"by_question.csv")
sft = pd.read_csv("analysis/exp2/by_category.csv")

parts = ["""# EXP4 — Democratic Group-Reward Training

## Configuration

- Base: OLMo 3 7B
- Adapter: grp_dem_update384
- Training: Democratic ANES response distributions
  and inter-question correlations
- Evaluation: America in One Room (2019)
- 326 partisan personas, 72 questions
- 21,520 valid matched response pairs
- Primary population: Democrats
- Decoding: T=0 and T=1
"""]

def table(title, headers, rows):
    parts.append("## "+title)
    parts.append(
        "| "+" | ".join(headers)+" |\n"+
        "| "+" | ".join(["---"]*len(headers))+" |\n"+
        "\n".join(
            "| "+" | ".join(map(str,r))+" |"
            for r in rows
        )
    )

def compare(d, metric, key, order):
    rows = []
    for name in order:
        a = d[(d[key]==name)&(d.temperature==0)].iloc[0]
        b = d[(d[key]==name)&(d.temperature==1)].iloc[0]

        assert abs(a[f"human_{metric}"] -
                   b[f"human_{metric}"]) < 1e-8

        vals = [
            a[f"human_{metric}"],
            a[f"model_{metric}_Base"],
            a[f"model_{metric}_Dem RL"],
            b[f"model_{metric}_Base"],
            b[f"model_{metric}_Dem RL"]
        ]

        fmt = "+.4f" if metric=="delta" else ".4f"
        rows.append([name]+[format(v,fmt) for v in vals])

    return rows

headers = [
    "Population","Human","Base T=0",
    "Dem RL T=0","Base T=1","Dem RL T=1"
]

for metric,title in [
    ("pre","Aggregate Static Fidelity"),
    ("delta","Aggregate Dynamic Fidelity")
]:
    table(title,headers,compare(
        overall,metric,"party",["Dem","Rep","Overall"]
    ))

cats = ["policy","factual","values","efficacy","outgroup"]

for party in ["Dem","Rep","Overall"]:
    d = category[category.party==party]

    for metric,title in [
        ("pre","Static Fidelity"),
        ("delta","Dynamic Fidelity")
    ]:
        table(
            f"{title} — {party}",
            ["Category"]+headers[1:],
            compare(d,metric,"type",cats)
        )

for party in ["Overall","Dem","Rep"]:
    d = question[
        (question.party==party)&
        (question.type=="outgroup")
    ]

    table(
        f"Outgroup Question-level Shifts — {party}",
        ["Question"]+headers[1:],
        compare(d,"delta","question",
                sorted(d.question.unique()))
    )

# SFT versus RL on the intended population
for t in [0,1]:
    rows = []

    for c in cats:
        a = category[
            (category.party=="Dem")&
            (category.type==c)&
            (category.temperature==t)
        ].iloc[0]

        b = sft[
            (sft.party=="Dem")&
            (sft.type==c)&
            (sft.temperature==t)
        ].iloc[0]

        vals = [
            a.human_delta,
            a.model_delta_Base,
            b["model_delta_Dem SFT"],
            a["model_delta_Dem RL"]
        ]

        rows.append([c]+[f"{v:+.4f}" for v in vals])

    table(
        f"Democratic SFT vs RL — Dynamic Fidelity T={t}",
        ["Category","Human","Base","Dem SFT","Dem RL"],
        rows
    )

table(
    "Comparison with EMNLP",
    ["Model","Outgroup Delta","Aggregate Behavior"],
    [
        ["A1R full cohort","-0.2122","Reference"],
        ["GPT-5.1","+0.50","Reversal"],
        ["Gemini 2.0","-1.36","Overshoot"],
        ["Claude 4.5","-1.04","Overshoot"],
        ["Llama 70B","-1.42","Overshoot"],
        ["DeepSeek V3","+0.02","Rigidity"],
        ["A1R partisan cohort","-0.1846","Reference"],
        ["OLMo Base T=0","-1.4604","Overshoot"],
        ["Dem SFT T=0","-0.0389","Dampening"],
        ["Rep SFT T=0","-3.9180","Overshoot"],
        ["Dem RL T=0","+0.2793","Reversal"],
        ["OLMo Base T=1","-0.0636","Dampening"],
        ["Dem SFT T=1","-0.2447","Approximate match"],
        ["Rep SFT T=1","-0.2242","Approximate match"],
        ["Dem RL T=1","+0.2001","Reversal"]
    ]
)

parts.append("""
## Key Findings

1. Group-reward training improves aggregate signed
   belief shifts for Democratic personas at both
   decoding temperatures.

2. Aggregate static alignment deteriorates for the
   intended population and particularly for Republican
   personas.

3. Policy shifts move closer to the human reference,
   while outgroup shifts exhibit aggregate reversal.

4. Democratic SFT and RL show different trade-offs
   between static and dynamic fidelity.

5. Distinct deliberative failure modes emerge from
   different adaptations of the same base model.

## Methodological Notes

- Static fidelity: pre-poll means.
- Dynamic fidelity: signed post-minus-pre shifts.
- Aggregation weights each valid response pair equally.
- Original response polarity retained, including Q16D.
- Aggregate improvement may conceal cancellation.
- Aggregate outgroup reversal does not necessarily
  establish increased hostility on every outgroup item.
- Training objectives and data presentation differ
  between SFT and group-reward training.
- One trained adapter per condition.
- T=1 uses one sampled realization per prompt.
- Findings are descriptive, pending statistical testing.
- Historical EMNLP comparisons use different cohorts.

## Source Files

- e/exp4/grp_dem_paired.csv
- analysis/exp4/overall.csv
- analysis/exp4/by_category.csv
- analysis/exp4/by_question.csv
- analysis/exp2/by_category.csv
""")

OUT.write_text("\n\n".join(parts)+"\n")
print("Saved:",OUT)
