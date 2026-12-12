"""Train one LoRA adapter on ANES respondents of one party.

Loss is computed only on the answer tokens. Question order is reshuffled every time a
respondent's document is built. With probability --identity_prob the document starts with
the respondent's identity block (party, age group, gender, race/ethnicity, education).

Example:
    python train_lora.py --party dem --data_dir processed --out_dir runs/dem
"""
import argparse, json, math, os, random, time

import torch
import torch.nn.functional as F
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer

from survey_format import SurveyFormatter


def read_jsonl(path):
    return [json.loads(l) for l in open(path, encoding="utf-8")]


def answer_logits(model, backbone, head, ids, pos, device):
    """Logits at the positions right before each answer token (predicting the answer)."""
    x = torch.tensor([ids], device=device)
    h = backbone(input_ids=x).last_hidden_state[0]
    idx = torch.tensor(pos, device=device) - 1
    return head(h[idx]).float()


def eval_docs(items, people, max_items):
    for p in people:
        order = [it for it in items if it["id"] in p["answers"]]
        random.Random(f"eval-{p['id']}").shuffle(order)
        step = max_items or len(order) or 1
        for k in range(0, len(order), step):
            yield p, order[k:k + step]


@torch.no_grad()
def evaluate(model, backbone, head, fmt, items, people, device, max_tokens, with_identity, max_items=0):
    model.eval()
    tot = {"trained": [0.0, 0.0, 0.0, 0], "heldout": [0.0, 0.0, 0.0, 0]}
    for p, order in eval_docs(items, people, max_items):
        ids, pos, used = fmt.build(order, p["answers"], p["identity"] if with_identity else None, max_tokens)
        if not pos:
            continue
        with torch.autocast("cuda", dtype=torch.bfloat16, enabled=device == "cuda"):
            logits = answer_logits(model, backbone, head, ids, pos, device)
        logp = F.log_softmax(logits, dim=-1)
        for j, it in enumerate(used):
            tgt = ids[pos[j]]
            valid = torch.tensor(fmt.valid_ids(it), device=device)
            lp_valid = logp[j, valid]
            mass = lp_valid.exp().sum().item()
            nll_full = -logp[j, tgt].item()
            nll_valid = nll_full + math.log(max(mass, 1e-12))
            t = tot["heldout" if it["heldout"] else "trained"]
            t[0] += nll_full; t[1] += nll_valid; t[2] += mass; t[3] += 1
    out = {}
    for k, (a, b, c, n) in tot.items():
        if n:
            out[k] = {"nll_full": round(a / n, 4), "nll_valid": round(b / n, 4), "mass_on_valid": round(c / n, 4), "n": n}
    model.train()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="allenai/Olmo-3-1025-7B")
    ap.add_argument("--party", required=True, choices=["dem", "rep"])
    ap.add_argument("--data_dir", required=True)
    ap.add_argument("--out_dir", required=True)
    ap.add_argument("--epochs", type=float, default=3.0)
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--rank", type=int, default=16)
    ap.add_argument("--alpha", type=int, default=32)
    ap.add_argument("--dropout", type=float, default=0.05)
    ap.add_argument("--grad_accum", type=int, default=8)
    ap.add_argument("--warmup_frac", type=float, default=0.05)
    ap.add_argument("--max_tokens", type=int, default=16000)
    ap.add_argument("--max_items", type=int, default=0, help="questions per document (0 = all)")
    ap.add_argument("--identity_prob", type=float, default=0.5)
    ap.add_argument("--eval_people", type=int, default=120)
    ap.add_argument("--max_docs", type=int, default=0, help="debug: stop after this many documents")
    ap.add_argument("--seed", type=int, default=20261116)
    ap.add_argument("--no_grad_ckpt", action="store_true")
    args = ap.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    random.seed(args.seed); torch.manual_seed(args.seed)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    log_path = os.path.join(args.out_dir, "log.jsonl")

    def log(**kw):
        kw["time"] = round(time.time() - t0, 1)
        print(json.dumps(kw), flush=True)
        with open(log_path, "a") as f:
            f.write(json.dumps(kw) + "\n")

    t0 = time.time()
    items = json.load(open(os.path.join(args.data_dir, "items.json"), encoding="utf-8"))
    train_items = [it for it in items if not it["heldout"]]
    train_people = read_jsonl(os.path.join(args.data_dir, f"{args.party}_train.jsonl"))
    held_people = read_jsonl(os.path.join(args.data_dir, f"{args.party}_heldout.jsonl"))[: args.eval_people]

    tok = AutoTokenizer.from_pretrained(args.model)
    fmt = SurveyFormatter(tok)
    dtype = torch.bfloat16 if device == "cuda" else torch.float32
    base = AutoModelForCausalLM.from_pretrained(args.model, dtype=dtype).to(device)
    base.config.use_cache = False
    if not args.no_grad_ckpt:
        base.gradient_checkpointing_enable()
        base.enable_input_require_grads()
    cfg = LoraConfig(r=args.rank, lora_alpha=args.alpha, lora_dropout=args.dropout, bias="none", task_type="CAUSAL_LM",
                     target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"])
    model = get_peft_model(base, cfg)
    lm = model.get_base_model()
    backbone, head = lm.base_model, lm.get_output_embeddings()

    # check that backbone + head gives the same logits as the full model
    with torch.no_grad():
        x = torch.tensor([fmt.prefix(train_items[0])[:32]], device=device)
        a = lm(input_ids=x).logits[0, -1].float()
        b = head(backbone(input_ids=x).last_hidden_state[0, -1]).float()
        assert torch.allclose(a, b, atol=1e-2, rtol=1e-2), "backbone+head does not reproduce the model's logits"

    params = [p for p in model.parameters() if p.requires_grad]
    n_train = sum(p.numel() for p in params)
    opt = torch.optim.AdamW(params, lr=args.lr, weight_decay=0.0)
    docs_total = int(args.epochs * len(train_people)) if not args.max_docs else args.max_docs
    steps_total = max(1, docs_total // args.grad_accum)
    warm = max(1, int(args.warmup_frac * steps_total))
    sched = torch.optim.lr_scheduler.LambdaLR(
        opt, lambda s: (s + 1) / warm if s < warm else 0.5 * (1 + math.cos(math.pi * (s - warm) / max(1, steps_total - warm))))
    log(event="start", party=args.party, device=device, gpu=torch.cuda.get_device_name(0) if device == "cuda" else "cpu",
        train_people=len(train_people), eval_people=len(held_people), train_items=len(train_items), items=len(items),
        trainable_params=n_train, docs_total=docs_total, steps_total=steps_total, args=vars(args))

    def run_eval(tag):
        res = {"no_identity": evaluate(model, backbone, head, fmt, items, held_people, device, args.max_tokens, False, args.max_items),
               "with_identity": evaluate(model, backbone, head, fmt, items, held_people, device, args.max_tokens, True, args.max_items)}
        log(event="eval", tag=tag, **res)
        return res

    run_eval("before_training")  # LoRA starts as a no-op, so this is the original model

    best, done, step, tokens, loss_sum, loss_n = None, 0, 0, 0, 0.0, 0
    epoch, t_train = 0, time.time()
    model.train()
    while done < docs_total:
        order = list(range(len(train_people)))
        random.Random(args.seed + epoch).shuffle(order)
        for i in order:
            if done >= docs_total:
                break
            p = train_people[i]
            rng = random.Random(f"{args.seed}-{epoch}-{p['id']}")
            q = [it for it in train_items if it["id"] in p["answers"]]; rng.shuffle(q)
            if args.max_items:
                q = q[: args.max_items]
            ident = p["identity"] if rng.random() < args.identity_prob else None
            ids, pos, _ = fmt.build(q, p["answers"], ident, args.max_tokens)
            if not pos:
                done += 1
                continue
            with torch.autocast("cuda", dtype=torch.bfloat16, enabled=device == "cuda"):
                logits = answer_logits(model, backbone, head, ids, pos, device)
            target = torch.tensor([ids[j] for j in pos], device=device)
            loss = F.cross_entropy(logits, target)
            (loss / args.grad_accum).backward()
            loss_sum += loss.item(); loss_n += 1; tokens += len(ids); done += 1
            if done % args.grad_accum == 0:
                torch.nn.utils.clip_grad_norm_(params, 1.0)
                opt.step(); sched.step(); opt.zero_grad(set_to_none=True); step += 1
                if step % 10 == 0 or step == 1:
                    el = time.time() - t_train
                    log(event="train", step=step, docs=done, epoch=round(done / len(train_people), 3), loss=round(loss_sum / loss_n, 4),
                        lr=sched.get_last_lr()[0], tokens_per_s=round(tokens / el), docs_per_min=round(60 * done / el, 1),
                        peak_mem_gb=round(torch.cuda.max_memory_allocated() / 1e9, 1) if device == "cuda" else 0)
                    loss_sum, loss_n = 0.0, 0
        epoch += 1
        res = run_eval(f"epoch_{epoch}")
        model.save_pretrained(os.path.join(args.out_dir, f"epoch_{epoch}"))
        # model selection uses held-out ANES people only (never A1R)
        score = sum(res["no_identity"][k]["nll_valid"] * res["no_identity"][k]["n"] for k in res["no_identity"]) / \
            sum(res["no_identity"][k]["n"] for k in res["no_identity"])
        if best is None or score < best[0]:
            best = (score, epoch)
            model.save_pretrained(os.path.join(args.out_dir, "best"))
        log(event="epoch_end", epoch=epoch, score=round(score, 4), best_epoch=best[1])
    log(event="done", best_epoch=best[1] if best else None, hours=round((time.time() - t0) / 3600, 2))


if __name__ == "__main__":
    main()
