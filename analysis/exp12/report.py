import pandas as pd
from pathlib import Path

D = Path("analysis/exp12")
o = pd.read_csv(D/"overall.csv")
c = pd.read_csv(D/"by_category.csv")

parts = ["""# EXP12 — Party-blind Ablation

## Configuration

- Seven model configurations
- 326 partisan respondents
- 24 fixed questions
- 7,184 valid matched pairs per model and temperature
- Demographics retained
- Explicit political identity removed
- T=0 and T=1
"""]

def table(title,d):
    d = d.round(4)
    parts.append("## "+title)
    parts.append(
        "| "+" | ".join(d.columns)+" |\n"+
        "| "+" | ".join(["---"]*len(d.columns))+" |\n"+
        "\n".join(
            "| "+" | ".join(map(str,r))+" |"
            for r in d.itertuples(index=False,name=None)
        )
    )

for t in [0,1]:
    for party in ["Overall","Dem","Rep"]:
        a = o[(o.temperature==t)&(o.party==party)]
        b = c[(c.temperature==t)&(c.party==party)]

        for metric in ["pre","delta"]:
            cols = [
                f"human_{metric}",
                f"persona_{metric}",
                f"blind_{metric}"
            ]

            table(
                f"{party} — {metric} — T={t}",
                a[["model"]+cols]
            )

            table(
                f"{party} — category {metric} — T={t}",
                b[["model","type"]+cols]
            )

    a = o[o.temperature==t]
    dem = a[a.party=="Dem"].set_index("model")
    rep = a[a.party=="Rep"].set_index("model")

    cols = ["human_pre","persona_pre","blind_pre"]
    gap = (dem[cols]-rep[cols]).reset_index()

    table(
        f"Dem minus Rep aggregate pre means T={t}",
        gap
    )

parts.append("""
## Key Findings

1. Party removal worsens aggregate dynamic alignment
   in 12 of 14 model-temperature conditions.

2. At T=1, aggregate dynamic alignment deteriorates
   for all seven models.

3. Static alignment exhibits mixed effects.

4. Aggregate partisan pre-poll differences shrink
   for all seven models at both temperatures.

5. Democratic RL exhibits a particularly pronounced
   reduction in aggregate partisan separation:
   5.3695 to 0.2008 at T=0.

6. Reducing partisan separation does not necessarily
   improve human-like belief revision.

## Limitations

- Only 24 questions; no outgroup questions.
- Aggregate score differences are not direct measures
  of ideological polarization.
- One adapter per training condition.
- T=1 uses sampled responses.
- Republican RL inference was recovered across
  two runs, with the partial question rerun.
- Findings remain descriptive.
- EXP9 must be recomputed on the same question subset
  before direct comparison with EXP12.
""")

out = Path("analysis/results_tables/EXP12_Party_Blind.md")
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text("\n\n".join(parts)+"\n")
print("Saved:",out)
