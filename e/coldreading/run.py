import argparse
import csv
import torch
import pandas as pd

from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel

p = argparse.ArgumentParser()
p.add_argument("--model", required=True)
p.add_argument("--exp", type=int, required=True)
p.add_argument("--batch-size", type=int, default=16)
p.add_argument("--dual", action="store_true")
a = p.parse_args()

BASE = "allenai/Olmo-3-1025-7B"

tok = AutoTokenizer.from_pretrained(
    BASE, local_files_only=True
)
tok.padding_side = "left"
if tok.pad_token is None:
    tok.pad_token = tok.eos_token

kwargs = {
    "dtype": torch.float16,
    "local_files_only": True,
    "device_map": "balanced" if a.dual else {"": 0}
}

if a.dual:
    kwargs["max_memory"] = {0: "12GiB", 1: "12GiB"}

model = AutoModelForCausalLM.from_pretrained(
    BASE, **kwargs
).eval()

if a.model != "base":
    model = PeftModel.from_pretrained(
        model, f"adapters/{a.model}"
    ).eval()

device = model.get_input_embeddings().weight.device

ids = [
    tok.encode(str(i), add_special_tokens=False)
    for i in [1, 2]
]
assert all(len(x) == 1 for x in ids)
ids = [x[0] for x in ids]

d = pd.read_csv("e/coldreading/prompts.csv")
assert len(d) == 14849
assert d.prompt.str.endswith("Your response: ").all()

@torch.inference_mode()
def infer(prompts):
    x = tok(
        prompts,
        padding=True,
        return_tensors="pt",
        add_special_tokens=False
    ).to(device)

    pos = x.attention_mask.long().cumsum(-1) - 1
    pos.masked_fill_(x.attention_mask == 0, 0)

    logits = model(
        **x,
        position_ids=pos,
        use_cache=False,
        logits_to_keep=1
    ).logits[:, -1].float()

    valid = logits[:, ids]
    probs = valid.softmax(-1)
    mass = (
        valid.logsumexp(-1) -
        logits.logsumexp(-1)
    ).exp()

    assert torch.isfinite(probs).all()
    return probs.cpu(), mass.cpu()

# Check batched inference against individual inference
test = d.prompt.iloc[:4].tolist()
bp, bm = infer(test)

for i, prompt in enumerate(test):
    sp, sm = infer([prompt])
    assert (bp[i] - sp[0]).abs().max() < 0.02
    assert abs(bm[i] - sm[0]) < 0.02

print("Batch audit passed", flush=True)

out = f"e/exp{a.exp}/{a.model}_coldreading.csv"

with open(out, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow([
        "bin_id", "question", "p_yes", "p_no",
        "valid_mass", "greedy_response"
    ])

    for start in range(0, len(d), a.batch_size):
        batch = d.iloc[start:start+a.batch_size]
        probs, mass = infer(batch.prompt.tolist())

        for j, r in enumerate(batch.itertuples()):
            py, pn = probs[j].tolist()
            w.writerow([
                r.bin_id, r.question, py, pn,
                mass[j].item(),
                1 if py >= pn else 2
            ])

        f.flush()

        if start % 256 == 0:
            print(a.model, start+len(batch), "/", len(d),
                  flush=True)

print("Saved:", out)
