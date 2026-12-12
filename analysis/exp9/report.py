import pandas as pd
from pathlib import Path

D = Path("analysis/exp9")
overall = pd.read_csv(D/"overall.csv")
category = pd.read_csv(D/"by_category.csv")
question = pd.read_csv(D/"by_question.csv")

parts = ["""# EXP9 — No-Persona Ablation

## Configuration

- All seven model configurations
- 67 A1R questions (outgroup excluded)
- No demographic or partisan conditioning
- T=0 and T=1
- Equal-question aggregation
- Identical question subset for all comparisons
"""]

def table(title, d, cols):
    d = d[cols].round(4)
    parts.append("## "+title)
    parts.append(
        "| "+" | ".join(cols)+" |\n"+
        "| "+" | ".join(["---"]*len(cols))+" |\n"+
        "\n".join(
            "| "+" | ".join(map(str,r))+" |"
            for r in d.itertuples(index=False,name=None)
        )
    )

for t in [0,1]:
    o = overall[overall.temperature==t]
    c = category[category.temperature==t]

    for metric,title in [
        ("pre","Static Fidelity"),
        ("delta","Dynamic Fidelity")
    ]:
        cols = [
            f"human_{metric}",
            f"persona_{metric}",
            f"no_persona_{metric}"
        ]

        table(
            f"Aggregate {title} T={t}",
            o, ["model"]+cols
        )

        table(
            f"Category-wise {title} T={t}",
            c, ["model","type"]+cols
        )

parts.append("""
## Key Findings

1. Persona removal worsens aggregate dynamic alignment
   in 13 of 14 model-temperature combinations.

2. Under greedy decoding, persona removal increases
   the initial aggregate response mean for all models.

3. News-trained models exhibit particularly large
   negative shifts without persona conditioning.

4. Democratic and Republican adapters retain distinct
   response tendencies without explicit party labels.

5. Removing persona information does not resolve the
   static-dynamic fidelity disconnect.

## Limitations

- No-persona inference represents one default prompt
  per model, question and phase, not a population.
- Full-persona responses are averages across respondents.
- T=1 uses a single sampled response per prompt.
- Removing demographics and party simultaneously
  prevents isolating their individual contributions.
- Aggregate scores do not establish political ideology.
- Findings are descriptive, pending statistical testing.

## Source Files

- e/exp9/no_persona_paired.csv
- e/exp9/all_distributions.csv
- analysis/exp9/overall.csv
- analysis/exp9/by_category.csv
- analysis/exp9/by_question.csv
""")

out = Path("analysis/results_tables/EXP9_No_Persona.md")
out.parent.mkdir(parents=True,exist_ok=True)
out.write_text("\n\n".join(parts)+"\n")

print("Saved:",out)
