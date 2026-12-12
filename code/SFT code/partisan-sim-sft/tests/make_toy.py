"""Build a tiny random Olmo 3 model, a toy tokenizer and synthetic respondents, so that
train_lora.py can be tried on a CPU in about a minute, without ANES data or a GPU.

Usage (from the package root):
    python tests/make_toy.py --out /tmp/toy
    python code/train_lora.py --model /tmp/toy/model --party dem --data_dir /tmp/toy/data \
        --out_dir /tmp/toy/run --max_docs 32 --grad_accum 4 --max_items 12 --eval_people 4 --lr 1e-3
The answers are random, so the loss numbers mean nothing; the test only shows the code runs.
"""
import argparse, json, os, random

import torch
from tokenizers import Tokenizer, decoders, models, pre_tokenizers, trainers
from transformers import Olmo3Config, Olmo3ForCausalLM, PreTrainedTokenizerFast

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--items", default=os.path.join(os.path.dirname(__file__), "..", "data", "items_spec.json"))
args = ap.parse_args()
model_dir, data_dir = os.path.join(args.out, "model"), os.path.join(args.out, "data")
os.makedirs(model_dir, exist_ok=True); os.makedirs(data_dir, exist_ok=True)

rng = random.Random(0)
items = json.load(open(args.items, encoding="utf-8"))
for i, it in enumerate(items):
    it["heldout"] = i % 6 == 0
json.dump(items, open(os.path.join(data_dir, "items.json"), "w", encoding="utf-8"), ensure_ascii=False)

IDENT = {"age": ["18-29", "30-44", "45-59", "60 or older"], "gender": ["Male", "Female"],
         "race": ["White, non-Hispanic", "Black, non-Hispanic", "Hispanic", "Asian, non-Hispanic", "Other or multiple races, non-Hispanic"],
         "education": ["No high school diploma", "High school graduate", "Some college", "Bachelor's degree or higher"]}
PARTY = {"dem": ["Strong Democrat", "Not very strong Democrat", "Independent, leaning Democrat"],
         "rep": ["Strong Republican", "Not very strong Republican", "Independent, leaning Republican"]}
for group in ("dem", "rep"):
    for split, n in (("train", 40), ("heldout", 10)):
        with open(os.path.join(data_dir, f"{group}_{split}.jsonl"), "w", encoding="utf-8") as f:
            for k in range(n):
                ident = {"party": rng.choice(PARTY[group]), **{a: rng.choice(v) for a, v in IDENT.items()}}
                ans = {it["id"]: rng.randint(it["lo"], it["hi"]) for it in items if rng.random() < 0.9}
                f.write(json.dumps({"id": f"{group}-{split}-{k}", "identity": ident, "answers": ans}) + "\n")

texts = [f"Question: {it['text']}\nAnswer on a scale from {it['lo']} to {it['hi']}: " for it in items]
texts.append("Question: What is your political party affiliation? age group gender race or ethnicity "
             "the highest level of education you have completed\nAnswer: \n\n" + " ".join(sum(IDENT.values(), []) + sum(PARTY.values(), [])))
t = Tokenizer(models.BPE(unk_token="<unk>"))
t.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
t.decoder = decoders.ByteLevel()
t.train_from_iterator(texts, trainers.BpeTrainer(vocab_size=1500, special_tokens=["<unk>", "<|endoftext|>"],
                                                 initial_alphabet=pre_tokenizers.ByteLevel.alphabet()))
tok = PreTrainedTokenizerFast(tokenizer_object=t, eos_token="<|endoftext|>", unk_token="<unk>")
tok.add_tokens([str(n) for n in range(10, 101)])
tok.save_pretrained(model_dir)
cfg = Olmo3Config(vocab_size=len(tok), hidden_size=48, intermediate_size=96, num_hidden_layers=2, num_attention_heads=4,
                  num_key_value_heads=4, max_position_embeddings=8192, eos_token_id=1, bos_token_id=1, pad_token_id=1)
torch.manual_seed(0)
Olmo3ForCausalLM(cfg).save_pretrained(model_dir)
print("toy model:", model_dir, "| toy data:", data_dir)
