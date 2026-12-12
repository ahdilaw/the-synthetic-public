import argparse
import copy
import sys
import csv
from pathlib import Path

import torch
import pandas as pd
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

sys.path.insert(0, "scripts")
import prompts

BASE = "allenai/Olmo-3-1025-7B"
DATA = "gt"

parser = argparse.ArgumentParser()
parser.add_argument("--model", default="base")
parser.add_argument("--persona", choices=["yes", "no"], default="yes")
parser.add_argument("--per-party", type=int, default=2)
parser.add_argument("--questions", nargs="+", default=["Q2A", "Q16A"])
args = parser.parse_args()

people = pd.read_csv(f"{DATA}/personas.csv")
people = people[people.partyid3.isin([1, 2])]
people = people.sort_values("caseid")
people = people.groupby("partyid3").head(args.per_party)

questions = pd.read_csv(f"{DATA}/questions.csv")
questions = questions[questions.question_code.isin(args.questions)]

tok = AutoTokenizer.from_pretrained(BASE, local_files_only=True)

model = AutoModelForCausalLM.from_pretrained(
    BASE,
    dtype=torch.float16,
    device_map="balanced", max_memory={0:"12GiB",1:"12GiB"},
    local_files_only=True
).eval()

if args.model != "base":
    model = PeftModel.from_pretrained(
        model, f"adapters/{args.model}"
    ).eval()

number_ids = [tok.encode(str(i), add_special_tokens=False)
              for i in range(11)]
assert all(len(x) == 1 for x in number_ids)
number_ids = [x[0] for x in number_ids]

rng = torch.Generator().manual_seed(42)


cached_prefix = None
cached_ids = None
cached_kv = None

def get_logits(x, prefix=None):
    global cached_prefix, cached_ids, cached_kv

    if prefix is None:
        return model(
            **x, use_cache=False, logits_to_keep=1
        ).logits[0, -1].float()

    new_prefix = prefix != cached_prefix

    if new_prefix:
        cached_kv = None
        # Leave boundary tokens uncached to preserve tokenization.
        cached_ids = tok(
            prefix, return_tensors="pt",
            add_special_tokens=False
        ).input_ids[:, :-4].to("cuda")

        cached_kv = model(
            input_ids=cached_ids,
            use_cache=True,
            logits_to_keep=1
        ).past_key_values

        cached_prefix = prefix
        print("Cached briefing:", cached_ids.shape[1],
              "tokens", flush=True)

    n = cached_ids.shape[1]
    assert torch.equal(x.input_ids[:, :n], cached_ids)

    tensors = [
        t for layer in cached_kv.layers
        for t in (layer.keys, layer.values)
        if isinstance(t, torch.Tensor)
    ]

    versions = [t._version for t in tensors]

    fork = copy.deepcopy(
        cached_kv, {id(t): t for t in tensors}
    )

    logits = model(
        input_ids=x.input_ids[:, n:],
        attention_mask=x.attention_mask,
        past_key_values=fork,
        use_cache=True,
        logits_to_keep=1
    ).logits[0, -1].float()

    assert versions == [t._version for t in tensors], "Cache mutated"

    if new_prefix:
        reference = model(
            **x, use_cache=False, logits_to_keep=1
        ).logits[0, -1].float()

        diff = (
            logits.softmax(-1) - reference.softmax(-1)
        ).abs().max().item()

        print("Cache probability difference:", diff)
        assert diff < 0.02, "Cache validation failed"

    return logits


out = Path("e/exp5/a2_test") / f"{args.model}_persona_{args.persona}.csv"

with out.open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "caseid", "partyid3", "question",
        "phase", "response", "valid_mass", "greedy_response"
    ])

    for _, q in questions.iterrows():
        code = q.question_code
        scale = prompts.get_scale_instruction(
            q.response_scale_id,
            f"{DATA}/response_scales.csv"
        )
        briefing = prompts.load_briefing(
            code, f"{DATA}/briefings"
        )
        assert briefing.strip(), code

        for _, person in people.iterrows():
            for phase in ["pre", "post"]:

                persona = prompts.format_persona(
                    person.to_dict(), DATA
                ) if args.persona == "yes" else ""

                sections = []

                if phase == "post":
                    sections.append(
                        f"INFORMATIONAL MATERIALS\n\n"
                        f"{briefing}\n\nEND MATERIALS"
                    )

                sections += [
                    f"Question: {q.question_text}",
                    scale
                ]

                if persona:
                    sections.append(persona)

                sections.append("Your response (ONLY THE NUMBER): ")
                prompt = "\n\n".join(sections)

                x = tok(
                    prompt,
                    return_tensors="pt",
                    add_special_tokens=False
                ).to("cuda")

                with torch.no_grad():
                    logits = get_logits(
                        x, sections[0] if phase == "post" else None
                    )

                    assert torch.isfinite(logits).all()

                    probs = logits.softmax(-1)[number_ids].cpu()
                    mass = probs.sum().item()
                    answer = torch.multinomial(
                        probs / mass, 1, generator=rng
                    ).item()

                writer.writerow([
                    person.caseid, person.partyid3,
                    code, phase, answer, mass, probs.argmax().item()
                ])
                f.flush()

                print(args.model, person.caseid,
                      code, phase, answer,
                      f"mass={mass:.3f}", flush=True)

print("Saved:", out)
