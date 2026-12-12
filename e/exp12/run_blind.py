import sys
import runpy
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path.cwd()))
from scripts import prompts

original = prompts.format_persona

def blind(row, data_dir="data"):
    full = original(row, data_dir)
    party, sep, remaining = full.partition(". ")
    assert sep and party.startswith("You are ")
    assert remaining.startswith("You are a ")
    return remaining

people = pd.read_csv("gt/personas.csv")
people = people[people.partyid3.isin([1,2])]
assert len(people) == 326

for _, r in people.iterrows():
    full = original(r.to_dict(), "gt")
    reduced = blind(r.to_dict(), "gt")
    assert full.split(". ", 1)[1] == reduced

print("Persona audit passed: 326/326")
print("BEFORE:", full)
print("AFTER:", reduced)

prompts.format_persona = blind
sys.modules["prompts"] = prompts

script = sys.argv[1]
assert script in ["run_batched.py", "run_single.py"]
sys.argv = sys.argv[1:]

runpy.run_path(f"e/exp12/{script}", run_name="__main__")
