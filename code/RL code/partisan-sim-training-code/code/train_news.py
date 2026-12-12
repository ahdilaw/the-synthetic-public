"""Continued pretraining of one LoRA adapter on one outlet's articles (news group, Method 3).

The loss is next-token cross-entropy on every token of each article. One article is one document.
Documents are accumulated until at least --tokens_per_step tokens have been processed, then one
optimizer step is taken (train_lora.py steps every 8 survey documents of about 3,700 tokens).
LoRA and optimizer settings are those of train_lora.py. No survey answers are read; the ANES
question texts are used only to check that the model still puts its probability on numbers.

Example:
    python train_news.py --name fox --train news/fox_A.jsonl --heldout_own news/fox_heldout.jsonl \
        --heldout_other news/cnn_heldout.jsonl --items processed/items.json --out_dir runs/fox_cpt_r16
"""
import argparse, json, math, os, random, time

import torch
import torch.nn.functional as F
from peft import LoraConfig, get_peft_model, set_peft_model_state_dict
from safetensors.torch import load_file
from transformers import AutoModelForCausalLM, AutoTokenizer


def read_jsonl(path, limit=0):
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            out.append(json.loads(line))
            if limit and len(out) >= limit:
                break
    return out


def doc_loss_sum(backbone, head, ids, device, chunk=1024):
    """Sum of the next-token cross-entropy over one document (len(ids) - 1 predictions)."""
    x = torch.tensor([ids[:-1]], device=device)
    h = backbone(input_ids=x).last_hidden_state[0]
    tgt = torch.tensor(ids[1:], device=device)
    total = None
    for s in range(0, h.shape[0], chunk):
        part = F.cross_entropy(head(h[s:s + chunk]).float(), tgt[s:s + chunk], reduction="sum")
        total = part if total is None else total + part
    return total


@torch.no_grad()
def eval_news(model, backbone, head, enc, docs, device, max_tokens):
    """Mean token loss on held-out articles."""
    model.eval()
    tot, n = 0.0, 0
    for d in docs:
        ids = enc(d["text"])[:max_tokens]
        if len(ids) < 2:
            continue
        with torch.autocast("cuda", dtype=torch.bfloat16, enabled=device == "cuda"):
            tot += doc_loss_sum(backbone, head, ids, device).item()
        n += len(ids) - 1
    model.train()
    return {"loss": round(tot / max(1, n), 4), "tokens": n, "docs": len(docs)}


@torch.no_grad()
def eval_format(model, backbone, head, fmt, items, device):
    """Probability on the valid numbers, each ANES question asked alone with no identity block."""
    model.eval()
    mass, ent = 0.0, 0.0
    for it in items:
        x = torch.tensor([fmt.prefix(it)], device=device)
        with torch.autocast("cuda", dtype=torch.bfloat16, enabled=device == "cuda"):
            h = backbone(input_ids=x).last_hidden_state[0, -1]
            logp = F.log_softmax(head(h).float(), dim=-1)
        p = logp[torch.tensor(fmt.valid_ids(it), device=device)].exp()
        q = p / p.sum().clamp_min(1e-12)
        mass += p.sum().item()
        ent += -(q * q.clamp_min(1e-12).log()).sum().item() / math.log(len(q))
    model.train()
    n = max(1, len(items))
    return {"mass_on_valid": round(mass / n, 4), "entropy": round(ent / n, 4), "n": len(items)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="allenai/Olmo-3-1025-7B")
    ap.add_argument("--name", required=True, help="outlet the adapter is trained on, e.g. fox")
    ap.add_argument("--train", required=True, help="jsonl of training articles, in training order")
    ap.add_argument("--heldout_own", required=True)
    ap.add_argument("--heldout_other", required=True)
    ap.add_argument("--items", default="", help="ANES items.json for the format check (optional)")
    ap.add_argument("--out_dir", required=True)
    ap.add_argument("--steps", type=int, default=768)
    ap.add_argument("--tokens_per_step", type=int, default=29600)
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--rank", type=int, default=16)
    ap.add_argument("--alpha", type=int, default=32)
    ap.add_argument("--dropout", type=float, default=0.05)
    ap.add_argument("--warmup_frac", type=float, default=0.05)
    ap.add_argument("--max_tokens", type=int, default=3700)
    ap.add_argument("--ckpt_every", type=int, default=192)
    ap.add_argument("--eval_docs", type=int, default=200, help="held-out articles per outlet at checkpoints")
    ap.add_argument("--final_eval_docs", type=int, default=500)
    ap.add_argument("--seed", type=int, default=20261209)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--no_grad_ckpt", action="store_true")
    ap.add_argument("--target_modules", default="q_proj,k_proj,v_proj,o_proj,gate_proj,up_proj,down_proj")
    ap.add_argument("--stop_after", type=int, default=0, help="test only: exit after the checkpoint at this step")
    args = ap.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    random.seed(args.seed); torch.manual_seed(args.seed)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    log_path = os.path.join(args.out_dir, "log.jsonl")
    state_path = os.path.join(args.out_dir, "trainer_state.pt")
    t0 = time.time()

    def log(**kw):
        kw["time"] = round(time.time() - t0, 1)
        print(json.dumps(kw), flush=True)
        with open(log_path, "a") as f:
            f.write(json.dumps(kw) + "\n")

    train = read_jsonl(args.train)
    held_own = read_jsonl(args.heldout_own, args.final_eval_docs)
    held_other = read_jsonl(args.heldout_other, args.final_eval_docs)

    tok = AutoTokenizer.from_pretrained(args.model)
    enc = lambda s: tok.encode(s, add_special_tokens=False)
    fmt, items = None, []
    if args.items:
        from survey_format import SurveyFormatter
        fmt = SurveyFormatter(tok)
        items = json.load(open(args.items, encoding="utf-8"))
    dtype = torch.bfloat16 if device == "cuda" else torch.float32
    base = AutoModelForCausalLM.from_pretrained(args.model, dtype=dtype).to(device)
    base.config.use_cache = False
    if not args.no_grad_ckpt:
        base.gradient_checkpointing_enable()
        base.enable_input_require_grads()
    cfg = LoraConfig(r=args.rank, lora_alpha=args.alpha, lora_dropout=args.dropout, bias="none", task_type="CAUSAL_LM",
                     target_modules=args.target_modules.split(","))
    model = get_peft_model(base, cfg)
    lm = model.get_base_model()
    backbone, head = lm.base_model, lm.get_output_embeddings()

    # check that backbone + head gives the same logits as the full model
    with torch.no_grad():
        x = torch.tensor([enc(train[0]["text"])[:32]], device=device)
        a = lm(input_ids=x).logits[0, -1].float()
        b = head(backbone(input_ids=x).last_hidden_state[0, -1]).float()
        assert torch.allclose(a, b, atol=1e-2, rtol=1e-2), "backbone+head does not reproduce the model's logits"

    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=args.lr, weight_decay=0.0)
    steps_total = max(1, args.steps)
    warm = max(1, int(args.warmup_frac * steps_total))
    sched = torch.optim.lr_scheduler.LambdaLR(
        opt, lambda s: (s + 1) / warm if s < warm else 0.5 * (1 + math.cos(math.pi * (s - warm) / max(1, steps_total - warm))))

    step, doc_idx, tokens = 0, 0, 0
    if args.resume and os.path.exists(state_path):
        st = torch.load(state_path, map_location="cpu", weights_only=False)
        set_peft_model_state_dict(model, load_file(os.path.join(args.out_dir, "last", "adapter_model.safetensors")))
        opt.load_state_dict(st["opt"]); sched.load_state_dict(st["sched"])
        step, doc_idx, tokens = st["step"], st["doc_idx"], st["tokens"]
        torch.set_rng_state(st["rng"])
        if device == "cuda" and st.get("cuda_rng") is not None:
            torch.cuda.set_rng_state_all(st["cuda_rng"])
        log(event="resume", step=step, doc_idx=doc_idx, tokens=tokens)
    else:
        log(event="start", name=args.name, device=device, gpu=torch.cuda.get_device_name(0) if device == "cuda" else "cpu",
            train_docs=len(train), trainable_params=sum(p.numel() for p in params), steps_total=steps_total, warmup_steps=warm,
            args=vars(args))

    def run_eval(tag, n_docs):
        t = time.time()
        res = {"own": eval_news(model, backbone, head, enc, held_own[:n_docs], device, args.max_tokens),
               "other": eval_news(model, backbone, head, enc, held_other[:n_docs], device, args.max_tokens)}
        if fmt is not None:
            res["format"] = eval_format(model, backbone, head, fmt, items, device)
        log(event="eval", tag=tag, step=step, seconds=round(time.time() - t, 1), **res)
        return time.time() - t

    def save_ckpt(names):
        for n in names:
            model.save_pretrained(os.path.join(args.out_dir, n))
        torch.save({"step": step, "doc_idx": doc_idx, "tokens": tokens, "opt": opt.state_dict(), "sched": sched.state_dict(),
                    "rng": torch.get_rng_state(), "cuda_rng": torch.cuda.get_rng_state_all() if device == "cuda" else None},
                   state_path + ".tmp")
        os.replace(state_path + ".tmp", state_path)

    if step == 0:
        # LoRA starts as a no-op, so this is the base model; it is scored on the same articles as the final model
        run_eval("before_training", args.final_eval_docs)

    model.train()
    t_train, tok_start = time.time(), tokens
    eval_time = 0.0  # seconds spent saving and evaluating after t_train; left out of tokens_per_s
    in_step, docs_in_step, loss_sum, loss_n = 0, 0, 0.0, 0
    opt.zero_grad(set_to_none=True)
    while step < steps_total and doc_idx < len(train):
        ids = enc(train[doc_idx]["text"])[:args.max_tokens]
        doc_idx += 1
        if len(ids) < 2:
            continue
        with torch.autocast("cuda", dtype=torch.bfloat16, enabled=device == "cuda"):
            loss = doc_loss_sum(backbone, head, ids, device)
        (loss / args.tokens_per_step).backward()
        loss_sum += loss.item(); loss_n += len(ids) - 1
        in_step += len(ids); docs_in_step += 1; tokens += len(ids)
        if in_step < args.tokens_per_step:
            continue
        torch.nn.utils.clip_grad_norm_(params, 1.0)
        opt.step(); sched.step(); opt.zero_grad(set_to_none=True); step += 1
        if step % 10 == 0 or step <= 5:
            el = max(1e-6, time.time() - t_train - eval_time)
            log(event="train", step=step, docs=doc_idx, docs_in_step=docs_in_step, tokens_in_step=in_step, tokens=tokens,
                loss=round(loss_sum / max(1, loss_n), 4), lr=sched.get_last_lr()[0], tokens_per_s=round((tokens - tok_start) / el),
                peak_mem_gb=round(torch.cuda.max_memory_allocated() / 1e9, 1) if device == "cuda" else 0)
            loss_sum, loss_n = 0.0, 0
        in_step, docs_in_step = 0, 0
        if step % args.ckpt_every == 0 and step < steps_total:
            t_pause = time.time()
            save_ckpt([f"ckpt_{step:04d}", "last"])
            run_eval(f"ckpt_{step:04d}", args.eval_docs)
            eval_time += time.time() - t_pause
            if args.stop_after and step >= args.stop_after:
                log(event="stopped_for_test", step=step)
                return

    if step < steps_total:
        save_ckpt(["last"])
        log(event="out_of_documents", step=step, docs=doc_idx, tokens=tokens)
        raise SystemExit(f"ran out of documents at step {step} of {steps_total}")
    save_ckpt([f"ckpt_{step:04d}", "last", "best"])  # the reported adapter is the last step; "best" is only its name
    run_eval("final", args.final_eval_docs)
    log(event="done", step=step, docs=doc_idx, tokens=tokens, hours=round((time.time() - t0) / 3600, 2))


if __name__ == "__main__":
    main()
