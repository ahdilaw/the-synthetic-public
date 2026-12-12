import pandas as pd
from pathlib import Path

D = Path("analysis/exp5")
OUT = Path("analysis/results_tables/EXP5_Rep_RL.md")
OUT.parent.mkdir(parents=True, exist_ok=True)

overall = pd.read_csv(D/"overall.csv")
category = pd.read_csv(D/"by_category.csv")
question = pd.read_csv(D/"by_question.csv")
sft = pd.read_csv("analysis/exp3/by_category.csv")

parts = ["""# EXP5 — Republican Group-Reward Training

## Configuration

- Base: OLMo 3 7B
- Adapter: grp_rep_update384
- Training: Republican ANES response distributions
  and inter-question correlations
- Evaluation: America in One Room (2019)
- 326 partisan personas, 72 questions
- 21,520 valid matched response pairs
- Primary population: Republicans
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
            a[f"model_{metric}_Rep RL"],
            b[f"model_{metric}_Base"],
            b[f"model_{metric}_Rep RL"]
        ]

        fmt = "+.4f" if metric=="delta" else ".4f"
        rows.append([name]+[format(v,fmt) for v in vals])

    return rows

headers = [
    "Population","Human","Base T=0",
    "Rep RL T=0","Base T=1","Rep RL T=1"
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
            (category.party=="Rep")&
            (category.type==c)&
            (category.temperature==t)
        ].iloc[0]

        b = sft[
            (sft.party=="Rep")&
            (sft.type==c)&
            (sft.temperature==t)
        ].iloc[0]

        vals = [
            a.human_delta,
            a.model_delta_Base,
            b["model_delta_Rep SFT"],
            a["model_delta_Rep RL"]
        ]

        rows.append([c]+[f"{v:+.4f}" for v in vals])

    table(
        f"Republican SFT vs RL — Dynamic Fidelity T={t}",
        ["Category","Human","Base","Rep SFT","Rep RL"],
        rows
    )

parts.append("""
## Key Findings

1. Republican group-reward training does not improve
   aggregate static alignment for Republican personas
   relative to Base at either temperature.

2. Greedy decoding substantially amplifies negative
   belief shifts across both partisan populations.

3. Republican personas exhibit aggregate directional
   reversal in four of five question categories at
   both temperatures.

4. Stochastic decoding substantially reduces greedy
   overshoot, but intended-population aggregate
   dynamic fidelity remains worse than Base.

5. Democratic and Republican group-reward adapters
   exhibit asymmetric deliberative behavior.

## Preliminary Conclusion

Population-level response optimization does not
uniformly transfer to human-like belief revision.
The observed outcomes depend on the trained adapter,
evaluation population and decoding strategy.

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

- e/exp5/grp_rep_paired.csv
- analysis/exp5/overall.csv
- analysis/exp5/by_category.csv
- analysis/exp5/by_question.csv
- analysis/exp3/by_category.csv
""")

OUT.write_text("\n\n".join(parts)+"\n")
print("Saved:",OUT)
