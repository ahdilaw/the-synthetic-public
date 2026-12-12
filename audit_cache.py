import sys
import time
import tempfile
import subprocess
from pathlib import Path

import pandas as pd
import numpy as np

model = sys.argv[1] if len(sys.argv) > 1 else "base"

questions = [
    "Q2A", "Q3A", "Q4A", "Q4B",
    "Q5A", "Q6A", "Q16A", "Q16B"
]

outputs = {}
times = {}

with tempfile.TemporaryDirectory(dir=".") as tmp:
    for mode, source, old_dir in [
        ("reference", "run_inference.py", "a1r_smoke"),
        ("cached", "run_cached.py", "a1r_cached")
    ]:
        s = Path(source).read_text()

        dest = f"results/a1r_audit/{mode}"
        Path(dest).mkdir(parents=True, exist_ok=True)

        s = "import hashlib\n" + s
        s = s.replace(f"results/{old_dir}", dest)

        # Record exact prompt hash and every answer probability.
        old = '"phase", "response", "valid_mass"'
        assert old in s

        s = s.replace(
            old,
            old + ', "prompt_hash", *[f"p{i}" for i in range(11)]'
        )

        old = "code, phase, answer, mass"
        assert old in s

        s = s.replace(
            old,
            old + ", hashlib.sha256(prompt.encode()).hexdigest(),"
            " *(probs / mass).tolist()"
        )

        s += '\nprint("Peak GPU GB:", torch.cuda.max_memory_allocated()/1024**3)\n'

        script = Path(tmp) / f"{mode}.py"
        script.write_text(s)

        print("\nRUNNING:", mode, flush=True)
        start = time.perf_counter()

        subprocess.run([
            sys.executable, "-u", str(script),
            "--model", model,
            "--persona", "yes",
            "--per-party", "2",
            "--questions", *questions
        ], check=True)

        times[mode] = time.perf_counter() - start

        outputs[mode] = pd.read_csv(
            f"{dest}/{model}_persona_yes.csv"
        )

# Match every individual response.
keys = ["caseid", "partyid3", "question", "phase"]

a = outputs["reference"].merge(
    outputs["cached"], on=keys,
    suffixes=("_ref", "_cache"),
    validate="one_to_one"
)

assert len(a) == 64
assert len(outputs["reference"]) == len(outputs["cached"]) == 64
assert (a.prompt_hash_ref == a.prompt_hash_cache).all()

p = a[[f"p{i}_ref" for i in range(11)]].to_numpy()
q = a[[f"p{i}_cache" for i in range(11)]].to_numpy()

a["max_prob_diff"] = np.abs(p-q).max(axis=1)
a["total_variation"] = np.abs(p-q).sum(axis=1)/2
a["mass_diff"] = abs(a.valid_mass_ref-a.valid_mass_cache)
a["same_answer"] = a.response_ref == a.response_cache
a["same_argmax"] = p.argmax(1) == q.argmax(1)

print("\n========== AUDIT RESULTS ==========")
print("Identical prompts:", len(a))
print("Identical sampled answers:", a.same_answer.sum(), "/", len(a))
print("Identical argmax:", a.same_argmax.sum(), "/", len(a))
print("Maximum probability difference:", a.max_prob_diff.max())
print("Maximum total variation:", a.total_variation.max())
print("Maximum valid mass difference:", a.mass_diff.max())
print("Uncached seconds:", round(times["reference"], 2))
print("Cached seconds:", round(times["cached"], 2))
print("Speedup:", round(times["reference"]/times["cached"], 2), "x")

a.to_csv(f"results/a1r_audit/{model}_comparison.csv", index=False)

assert a.total_variation.max() < 0.005
assert a.mass_diff.max() < 0.005

print("PASS: Cached and uncached distributions agree within tolerance.")
