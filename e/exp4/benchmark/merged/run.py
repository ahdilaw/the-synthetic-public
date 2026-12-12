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
parser.add_argument("--batch-size", type=int, default=4)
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
    device_map={"": 0},
    local_files_only=True
).eval()

if args.model != "base":
    model = PeftModel.from_pretrained(
        model, f"adapters/{args.model}"
    ).eval()
    model = model.merge_and_unload().eval()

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

    lengths = x.attention_mask.sum(1)
    batch = x.input_ids.shape[0]
    n = 0
    new_prefix = False
    kwargs = {}

    if prefix is not None:
        new_prefix = prefix != cached_prefix

        if new_prefix:
            cached_kv = None
            cached_ids = tok(
                prefix, return_tensors="pt",
                add_special_tokens=False
            ).input_ids[:, :-4].cuda()

            cached_kv = model(
                input_ids=cached_ids,
                use_cache=True,
                logits_to_keep=1
            ).past_key_values

            cached_prefix = prefix

        n = cached_ids.shape[1]

        assert torch.equal(
            x.input_ids[:, :n],
            cached_ids.expand(batch, -1)
        )

        kv = copy.deepcopy(cached_kv)
        kv.batch_repeat_interleave(batch)

        kwargs["past_key_values"] = kv

    output = model(
        input_ids=x.input_ids[:, n:],
        attention_mask=x.attention_mask,
        use_cache=prefix is not None,
        logits_to_keep=0,
        **kwargs
    )

    logits = output.logits[
        torch.arange(batch, device="cuda"),
        lengths - n - 1
    ].float()

    if new_prefix:
        reference = model(
            input_ids=x.input_ids[:1, :lengths[0]],
            use_cache=False,
            logits_to_keep=1
        ).logits[0, -1].float()

        diff = (
            logits[0].softmax(-1) - reference.softmax(-1)
        ).abs().max().item()

        print("Cache validation:", diff)
        assert diff < 0.02

    return logits


out = Path("e/exp4/benchmark/merged") / f"{args.model}_persona_{args.persona}.csv"

with out.open("w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "caseid", "partyid3", "question",
        "phase", "response", "valid_mass", "greedy_response", *[f"p{i}" for i in range(11)]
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


        tok.padding_side = "right"
        if tok.pad_token is None:
            tok.pad_token = tok.eos_token

        for offset in range(0, len(people), args.batch_size):
            batch = people.iloc[offset:offset + args.batch_size]
            results = {}

            for phase in ["pre", "post"]:
                texts = []
                prefix = None

                for _, person in batch.iterrows():
                    persona = (
                        prompts.format_persona(person.to_dict(), DATA)
                        if args.persona == "yes" else ""
                    )

                    sections = []

                    if phase == "post":
                        prefix = (
                            f"INFORMATIONAL MATERIALS\n\n"
                            f"{briefing}\n\nEND MATERIALS"
                        )
                        sections.append(prefix)

                    sections += [f"Question: {q.question_text}", scale]

                    if persona:
                        sections.append(persona)

                    sections.append("Your response (ONLY THE NUMBER): ")
                    texts.append("\n\n".join(sections))

                x = tok(
                    texts, padding=True,
                    return_tensors="pt",
                    add_special_tokens=False
                ).to("cuda")

                with torch.inference_mode():
                    logits = get_logits(x, prefix)
                    assert torch.isfinite(logits).all()
                    results[phase] = logits.softmax(-1)[:, number_ids].cpu()

            for i, (_, person) in enumerate(batch.iterrows()):
                for phase in ["pre", "post"]:
                    probs = results[phase][i]
                    mass = probs.sum().item()
                    answer = torch.multinomial(
                        probs / mass, 1, generator=rng
                    ).item()

                    writer.writerow([
                        person.caseid, person.partyid3,
                        code, phase, answer, mass, probs.argmax().item(), *(probs / mass).tolist()
                    ])

            f.flush()
            print(args.model, code, offset + len(batch),
                  "/", len(people), flush=True)

print("Saved:", out)

print("Peak VRAM GiB:", torch.cuda.max_memory_allocated()/1024**3)
