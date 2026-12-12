import sys
import pandas as pd
from pathlib import Path

exp = int(sys.argv[1])
model = {8:"Base",10:"CNN_CPT",11:"FOX_CPT"}[exp]

D = Path(f"analysis/exp{exp}")
parts = [f"""# EXP{exp} — Cold-reading ({model})

## Configuration

- Dataset: ANES 2020
- Respondents: 6,894
- Unique demographic bins: 1,206
- Questions: 13
- Valid human answers: 81,445
- Model distributions: 14,849
- Six party-strength categories
- Probabilities renormalized over Yes/No tokens
- Respondent-count weighted aggregation
"""]

def table(title, filename, cols):
    d = pd.read_csv(D/filename)[cols].round(4)

    parts.append("## "+title)
    parts.append(
        "| "+" | ".join(cols)+" |\n"+
        "| "+" | ".join(["---"]*len(cols))+" |\n"+
        "\n".join(
            "| "+" | ".join(map(str,r))+" |"
            for r in d.itertuples(index=False,name=None)
        )
    )

table(
    "Overall Behavioral Prevalence",
    "overall.csv",
    ["question","question_text","n",
     "human_yes_pct","model_yes_pct"]
)

table(
    "Partisan Behavioral Prevalence",
    "partisan_associations.csv",
    ["question","question_text",
     "human_Dem","human_Rep","model_Dem","model_Rep"]
)

table(
    "Partisan Associations (Rep minus Dem, pp)",
    "partisan_associations.csv",
    ["question","question_text","human_gap","model_gap"]
)

table(
    "Six Party-strength Categories",
    "by_party_strength.csv",
    ["question","party_strength","n",
     "human_yes_pct","model_yes_pct"]
)

if exp == 8:
    parts.append("""
## Key Findings

- Directional agreement on 12 of 13 partisan gaps.
- Common behaviors are frequently underestimated.
- Large partisan associations are substantially dampened.
- American flag: human gap 33.41 pp, model gap 6.30 pp.
- Hunting/fishing: human gap 19.19 pp, model gap 4.32 pp.
- Shark bite: human prevalence 0.52%, model 18.47%.
- Passport ownership exhibits directional reversal.
""")

parts.append("""
## Limitations

- Unweighted ANES sample estimates.
- Model probabilities are constrained token probabilities,
  not necessarily calibrated event probabilities.
- Partisan gaps are marginal, not demographic-controlled.
- Small human gaps may reflect sampling noise.
- Question prompts paraphrase the original questionnaire.
- Findings are descriptive, pending uncertainty analysis.
""")

out = Path(
    f"analysis/results_tables/EXP{exp}_{model}_Coldreading.md"
)
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text("\n\n".join(parts)+"\n")
print("Saved:",out)
