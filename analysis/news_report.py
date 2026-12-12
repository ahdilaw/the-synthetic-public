import sys
import pandas as pd
from pathlib import Path

exp = int(sys.argv[1])
assert exp in [6,7]

outlet = {6:"CNN",7:"FOX"}[exp]
model = f"{outlet} CPT"
D = Path(f"analysis/exp{exp}")

overall = pd.read_csv(D/"overall.csv")
category = pd.read_csv(D/"by_category.csv")
question = pd.read_csv(D/"by_question.csv")

parts = [f"""# EXP{exp} — {outlet} Continued Pretraining

## Configuration

- Base: OLMo 3 7B
- Training: Continued pretraining on {outlet} news
- Evaluation: America in One Room (2019)
- 326 partisan personas, 72 questions
- 21,520 valid matched human response pairs
- Decoding: T=0 and T=1
- No explicit survey-response supervision
"""]

def table(title, d, metric, key, order):
    headers = [
        key.capitalize(), "Human",
        "Base T=0", f"{outlet} T=0",
        "Base T=1", f"{outlet} T=1"
    ]

    rows = []

    for name in order:
        a = d[(d[key]==name)&(d.temperature==0)].iloc[0]
        b = d[(d[key]==name)&(d.temperature==1)].iloc[0]

        vals = [
            a[f"human_{metric}"],
            a[f"model_{metric}_Base"],
            a[f"model_{metric}_{model}"],
            b[f"model_{metric}_Base"],
            b[f"model_{metric}_{model}"]
        ]

        fmt = "+.4f" if metric=="delta" else ".4f"
        rows.append([name]+[format(v,fmt) for v in vals])

    parts.append("## "+title)

    parts.append(
        "| "+" | ".join(headers)+" |\n"+
        "| "+" | ".join(["---"]*len(headers))+" |\n"+
        "\n".join(
            "| "+" | ".join(r)+" |" for r in rows
        )
    )

for metric,title in [
    ("pre","Static Fidelity"),
    ("delta","Dynamic Fidelity")
]:
    table("Aggregate "+title,overall,metric,
          "party",["Dem","Rep","Overall"])

    for party in ["Overall","Dem","Rep"]:
        table(
            title+" — "+party,
            category[category.party==party],
            metric,"type",
            ["policy","factual","values","efficacy","outgroup"]
        )

for party in ["Overall","Dem","Rep"]:
    d = question[
        (question.party==party)&
        (question.type=="outgroup")
    ]

    table(
        "Outgroup Question-level Shifts — "+party,
        d,"delta","question",
        sorted(d.question.unique())
    )

table(
    "Outgroup Shifts by Population",
    category[category.type=="outgroup"],
    "delta","party",["Dem","Rep","Overall"]
)

if exp == 6:
    parts.append("""
## Key Findings

1. CNN continued pretraining induces aggregate
   outgroup reversal at both decoding temperatures.

2. The reversal is present in both partisan
   populations under stochastic decoding.

3. Democratic policy pre-poll means exhibit close
   alignment (6.6053 vs human 6.6092), while belief
   shifts remain exaggerated (-1.0591 vs -0.1710).

4. Overall aggregate dynamic alignment deteriorates
   relative to Base at both temperatures.

5. Explicit survey-response supervision is not
   necessary to modify deliberative behavior.
""")

parts.append("""
## Methodological Notes

- Static fidelity: pre-poll means.
- Dynamic fidelity: signed post-minus-pre shifts.
- Aggregation weights each valid response pair equally.
- Original question polarity retained.
- Aggregate reversal does not establish hostility.
- News outlet exposure is not equivalent to party identity.
- No neutral-news CPT control.
- Training corpora may differ in topic and writing style.
- One trained adapter per outlet.
- Findings are descriptive, pending statistical testing.
- T=1 uses one sampled realization per prompt.
""")

out = Path(
    f"analysis/results_tables/EXP{exp}_{outlet}_CPT.md"
)
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text("\n\n".join(parts)+"\n")

print("Saved:",out)
