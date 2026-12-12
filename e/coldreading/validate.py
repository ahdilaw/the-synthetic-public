import pandas as pd
import numpy as np
from pathlib import Path

D = Path("e/coldreading")
gt = pd.read_csv(D/"ground_truth.csv")
bins = pd.read_csv(D/"bins.csv")

keys = ["bin_id", "question"]
assert len(gt) == 14849
assert not gt.duplicated(keys).any()

models = {
    8: "base",
    10: "cnn_cpt_r16",
    11: "fox_cpt_r16"
}

completed = []

for exp, model in models.items():
    folder = Path(f"e/exp{exp}")
    path = folder/f"{model}_coldreading.csv"

    if not path.exists():
        continue

    d = pd.read_csv(path)

    if len(d) < 14849:
        print(f"EXP{exp}: RUNNING ({len(d)}/14849)")
        continue

    assert len(d) == 14849
    assert not d.duplicated(keys).any()

    p = d[["p_yes","p_no"]].to_numpy()
    assert np.isfinite(p).all()
    assert ((p >= 0) & (p <= 1)).all()
    assert np.allclose(p.sum(1), 1, atol=1e-5)
    assert d.valid_mass.between(0, 1.00001).all()
    assert np.array_equal(
        d.greedy_response,
        p.argmax(axis=1)+1
    )

    w = gt.merge(d, on=keys, validate="one_to_one")
    assert len(w) == 14849

    w = w.merge(bins, on="bin_id", validate="many_to_one")
    w["model"] = model
    w["error_yes"] = w.p_yes - w.human_p_yes

    w.to_csv(folder/f"{model}_validated.csv", index=False)
    completed.append(w)

    print(f"\nEXP{exp}: VALIDATION PASSED")
    print("Rows:", len(w))
    print("Human answers:", w.n_valid.sum())
    print("Mean valid mass:", w.valid_mass.mean())
    print("Minimum valid mass:", w.valid_mass.min())

if completed:
    combined = pd.concat(completed, ignore_index=True)
    combined.to_csv(D/"combined_validated.csv", index=False)
    print("\nCombined rows:", len(combined))

if len(completed) == 3:
    print("ALL THREE EXPERIMENTS VALIDATED")
