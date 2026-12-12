"""Group-reward training (method B): reinforcement learning whose score is defined on a whole batch of
simulated respondents, not on single answers. One LoRA adapter per party.

Each update
  1. draws a form: --form_items training questions in random order;
  2. lets the current model answer it on its own for --group simulated respondents (every sampled answer is
     written back into the context; selfanswer.rollout, no gradients);
  3. scores the group against the real TRAINING respondents of the party:
       marginal term  per question, the squared distance between the cumulative answer distributions
                      of the group and of the real respondents (Cramer distance, divided by the scale range);
       pair term      per pair of questions (earlier, later), the squared difference between the group's
                      covariance and the real correlation, both in units of the real standard deviations;
     both terms are computed as products of two independent half-groups, so that sampling noise does not bias them;
  4. for every answer position and EVERY possible answer computes how the score changes when the probability of
     that answer goes up (the exact expectation of the usual "credit for the sampled answer"), and moves the
     model in that direction: one optimizer step per group.
A format term acts only if the probability mass on the valid numbers falls below about 0.99.

Data use: only ANES training respondents and training questions enter the score. Held-out respondents are used
only to choose among saved checkpoints (self-answer distribution distance, eval_selfanswer.evaluate).
A1R is never read.

Example
    python train_group.py --party dem --data_dir ../data/processed --out_dir runs/dem_grp
"""
import argparse, json, math, os, random, shutil, time

import numpy as np
import torch

import eval_selfanswer as ev
import selfanswer as sa
from survey_format import SurveyFormatter


class Targets:
    """Answer distributions and correlations of the real training respondents."""

    def __init__(self, items, people, min_pair=100):
        A = ev.answer_matrix(people, items)
        self.idx = {it["id"]: j for j, it in enumerate(items)}
        self.marg = ev.marginals(A, items)
        mom = [sa.moments(m, it["lo"]) for m, it in zip(self.marg, items)]
        self.mu, self.sd = np.array([m for m, _ in mom]), np.array([s for _, s in mom])
        corr, n = sa.pairwise_corr(A)
        corr[n < min_pair] = np.nan
        self.corr = corr


def group_loss(P, X, form, tgt, lam):
    """P: list of K tensors [N, C_k], probabilities over the valid answers of each question (may require grad).
    X: tensor [N, K] of the sampled answers (numbers). Rows are independent simulated respondents.
    Returns the loss to minimise and a dict of plain (not cross-fitted) diagnostics."""
    N, K = X.shape
    h = N // 2
    dev, dt = P[0].device, P[0].dtype
    cols = [tgt.idx[it["id"]] for it in form]
    marg = torch.zeros((), device=dev, dtype=dt)
    w1 = cram = ent = 0.0
    E = []
    for k, it in enumerate(form):
        T = torch.tensor(np.cumsum(tgt.marg[cols[k]])[:-1], device=dev, dtype=dt)
        Fk = torch.cumsum(P[k], dim=1)[:, :-1]
        dA, dB = Fk[:h].mean(0) - T, Fk[h:].mean(0) - T
        marg = marg + (dA * dB).sum() / Fk.shape[1]
        with torch.no_grad():
            d = Fk.mean(0) - T
            w1 += float(d.abs().sum() / Fk.shape[1])
            cram += float((d * d).sum() / Fk.shape[1])
            q = P[k].clamp_min(1e-12)
            ent += float(-(q * q.log()).sum(1).mean() / math.log(P[k].shape[1]))
        E.append(P[k] @ torch.arange(it["lo"], it["hi"] + 1, device=dev, dtype=dt))
    marg = marg / K
    E = torch.stack(E, dim=1)
    sd = torch.tensor(tgt.sd[cols], device=dev, dtype=dt)
    R = torch.tensor(tgt.corr[np.ix_(cols, cols)], device=dev, dtype=dt)
    mask = torch.triu(torch.ones(K, K, dtype=torch.bool, device=dev), 1) & torch.isfinite(R) & (sd[:, None] > 0) & (sd[None, :] > 0)
    Rz = torch.nan_to_num(R)
    sdz = torch.where(sd > 0, sd, torch.ones_like(sd))
    Xf = X.to(dt)

    def cov(a, b):
        # entry [j, k]: covariance between the SAMPLED answer to j and the EXPECTED answer to k given the context;
        # for j asked before k this equals the covariance of the two answers
        x, e = Xf[a:b], E[a:b]
        return ((x - x.mean(0)) / sdz).T @ ((e - e.mean(0)) / sdz) / (b - a - 1)

    pair = ((cov(0, h) - Rz) * (cov(h, N) - Rz))[mask].mean() if mask.any() else torch.zeros((), device=dev, dtype=dt)
    with torch.no_grad():
        pair_plain = float(((cov(0, N) - Rz) ** 2)[mask].mean()) if mask.any() else 0.0
    parts = {"marg": float(marg), "pair": float(pair), "w1": w1 / K, "cramer": cram / K, "pair_sq": pair_plain, "entropy": ent / K}
    return marg + lam * pair, parts


def roll_group(backbone, head, fmt, form, n, batch, device, gen):
    vals, probs, mass = [], [[] for _ in form], []
    for s in range(0, n, batch):
        r = sa.rollout(backbone, head, fmt, form, [[]] * min(batch, n - s), device, gen)
        vals.append(r["values"])
        mass.append(r["mass"])
        for k in range(len(form)):
            probs[k].append(r["probs"][k])
    return np.concatenate(vals), [np.concatenate(p) for p in probs], float(np.concatenate(mass).mean())


def build_docs(fmt, form, values):
    """Token ids of the finished documents (same layout as SurveyFormatter.build) and, for every question,
    the position whose output predicts its answer."""
    ids, pos = [[] for _ in values], []
    for k, it in enumerate(form):
        pre = fmt.prefix(it)
        for b in range(len(values)):
            ids[b] += pre
        pos.append(len(ids[0]) - 1)
        for b in range(len(values)):
            ids[b] += [fmt.num[int(values[b][k])]] + fmt.sep
    return ids, pos


def group_update(model, backbone, head, fmt, form, tgt, args, device, gen):
    """One group: rollouts, group score, and gradients accumulated in the trainable parameters (no optimizer step)."""
    model.eval()
    values, probs, mass = roll_group(backbone, head, fmt, form, args.group, args.roll_batch, device, gen)
    P = [torch.tensor(p, dtype=torch.float32, device=device, requires_grad=True) for p in probs]
    X = torch.tensor(values, device=device)
    loss, parts = group_loss(P, X, form, tgt, args.lam)
    loss.backward()
    G = [p.grad for p in P]  # dLoss / dProbability of every possible answer, for every respondent and question
    model.train()
    valid = [torch.tensor(fmt.valid_ids(it), device=device) for it in form]
    fmt_loss, tokens = 0.0, 0
    for s in range(0, args.group, args.grad_batch):
        ids, pos = build_docs(fmt, form, values[s:s + args.grad_batch])
        x = torch.tensor(ids, device=device)
        with torch.autocast("cuda", dtype=torch.bfloat16, enabled=device == "cuda"):
            hdn = backbone(input_ids=x, use_cache=False).last_hidden_state
            logits = head(hdn[:, torch.tensor(pos, device=device)]).float()  # [rows, K, vocabulary]
        log_all = torch.logsumexp(logits, dim=-1)
        sur = logits.new_zeros(())
        for k in range(len(form)):
            lv = logits[:, k, valid[k]]
            # format term: -log(probability mass on the valid answers), counted only beyond --fmt_slack (default: mass below 0.99)
            off_valid = torch.relu(log_all[:, k] - torch.logsumexp(lv, dim=-1) - args.fmt_slack).sum()
            sur = sur + (G[k][s:s + args.grad_batch] * torch.softmax(lv, dim=-1)).sum() + args.fmt_weight * off_valid / (args.group * len(form))
            fmt_loss += float(off_valid) / (args.group * len(form))
        sur.backward()
        tokens += x.numel()
    parts.update(loss=float(loss), mass_rollout=mass, fmt=fmt_loss, tokens=tokens)
    return parts


@torch.no_grad()
def probe(model, backbone, head, fmt, form, tgt, args, device, seed):
    """Fixed form, fixed seed: the same measurement before, during and after training."""
    model.eval()
    gen = torch.Generator(device=device)
    gen.manual_seed(seed)
    values, probs, mass = roll_group(backbone, head, fmt, form, args.probe_group, args.roll_batch, device, gen)
    _, parts = group_loss([torch.tensor(p, dtype=torch.float32, device=device) for p in probs], torch.tensor(values, device=device), form, tgt, args.lam)
    parts["mass_rollout"] = mass
    return parts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="allenai/Olmo-3-1025-7B")
    ap.add_argument("--party", required=True, choices=["dem", "rep"])
    ap.add_argument("--data_dir", required=True)
    ap.add_argument("--out_dir", required=True)
    ap.add_argument("--init_adapter", default="", help="start from this adapter instead of the original model")
    ap.add_argument("--updates", type=int, default=384)
    ap.add_argument("--group", type=int, default=32, help="simulated respondents per update (two half-groups)")
    ap.add_argument("--form_items", type=int, default=48)
    ap.add_argument("--lam", type=float, default=1.0, help="weight of the pair term")
    ap.add_argument("--fmt_weight", type=float, default=1.0)
    ap.add_argument("--fmt_slack", type=float, default=0.01, help="no format penalty while -log(mass on valid answers) is below this")
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--warmup_frac", type=float, default=0.05)
    ap.add_argument("--constant_lr", action="store_true", help="smoke test: no warm-up, no decay")
    ap.add_argument("--rank", type=int, default=16)
    ap.add_argument("--alpha", type=int, default=32)
    ap.add_argument("--dropout", type=float, default=0.05)
    ap.add_argument("--roll_batch", type=int, default=8)
    ap.add_argument("--grad_batch", type=int, default=4)
    ap.add_argument("--ckpt_every", type=int, default=96, help="save, probe and evaluate every this many updates (0 = never)")
    ap.add_argument("--probe_group", type=int, default=32)
    ap.add_argument("--eval_perms", type=int, default=10, help="held-out self-answer evaluation at checkpoints (0 = skip)")
    ap.add_argument("--eval_rows", type=int, default=16)
    ap.add_argument("--eval_seed", type=int, default=20261122, help="same forms and paired respondents as the earlier measurement of the other models")
    ap.add_argument("--min_pair", type=int, default=100)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--stop_after", type=int, default=0, help="debug: stop after this many updates of this run (simulates an interrupted job)")
    ap.add_argument("--seed", type=int, default=20261122)
    ap.add_argument("--no_grad_ckpt", action="store_true")
    args = ap.parse_args()
    assert args.group % 2 == 0 and args.group >= 4

    from peft import LoraConfig, PeftModel, get_peft_model
    from transformers import AutoModelForCausalLM, AutoTokenizer

    os.makedirs(args.out_dir, exist_ok=True)
    random.seed(args.seed)
    torch.manual_seed(args.seed)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    log_path = os.path.join(args.out_dir, "log.jsonl")
    state_path = os.path.join(args.out_dir, "trainer_state.pt")
    t0 = time.time()

    def log(**kw):
        kw["time"] = round(time.time() - t0, 1)
        print(json.dumps(kw), flush=True)
        with open(log_path, "a") as f:
            f.write(json.dumps(kw) + "\n")

    items = json.load(open(os.path.join(args.data_dir, "items.json"), encoding="utf-8"))
    train_items = [it for it in items if not it["heldout"]]
    tgt = Targets(items, ev.read_jsonl(os.path.join(args.data_dir, f"{args.party}_train.jsonl")), args.min_pair)
    held = ev.read_jsonl(os.path.join(args.data_dir, f"{args.party}_heldout.jsonl"))
    other = ev.read_jsonl(os.path.join(args.data_dir, f"{'rep' if args.party == 'dem' else 'dem'}_heldout.jsonl"))
    A_held, A_other = ev.answer_matrix(held, items), ev.answer_matrix(other, items)

    state = torch.load(state_path, map_location="cpu", weights_only=False) if args.resume and os.path.exists(state_path) else None
    tok = AutoTokenizer.from_pretrained(args.model)
    fmt = SurveyFormatter(tok)
    dtype = torch.bfloat16 if device == "cuda" else torch.float32
    base = AutoModelForCausalLM.from_pretrained(args.model, dtype=dtype).to(device)
    base.config.use_cache = False
    if not args.no_grad_ckpt:
        base.gradient_checkpointing_enable()
        base.enable_input_require_grads()
    start_from = os.path.join(args.out_dir, "last") if state else args.init_adapter
    if start_from:
        model = PeftModel.from_pretrained(base, start_from, is_trainable=True)
    else:
        cfg = LoraConfig(r=args.rank, lora_alpha=args.alpha, lora_dropout=args.dropout, bias="none", task_type="CAUSAL_LM",
                         target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"])
        model = get_peft_model(base, cfg)
    lm = model.get_base_model()
    backbone, head = ev.model_parts(lm)
    model.eval()
    ev.check_parts(lm, backbone, head, fmt, items, device)

    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=args.lr, weight_decay=0.0)
    warm = max(1, int(args.warmup_frac * args.updates))
    sched = torch.optim.lr_scheduler.LambdaLR(opt, (lambda s: 1.0) if args.constant_lr else
                                              (lambda s: (s + 1) / warm if s < warm else 0.5 * (1 + math.cos(math.pi * (s - warm) / max(1, args.updates - warm)))))
    start, best = 0, None
    if state:
        opt.load_state_dict(state["opt"])
        sched.load_state_dict(state["sched"])
        start, best = state["update"], state["best"]
    probe_form = random.Random(f"{args.seed}-probe").sample(train_items, args.form_items)
    eval_forms = ev.make_forms(items, "mixed", args.eval_perms, args.form_items, args.eval_seed) if args.eval_perms else []
    log(event="resume" if state else "start", party=args.party, device=device, gpu=torch.cuda.get_device_name(0) if device == "cuda" else "cpu",
        train_items=len(train_items), start_update=start, start_from=start_from or "original model",
        trainable_params=sum(p.numel() for p in params), questionnaires_total=args.updates * args.group, args=vars(args))

    def checkpoint(u):
        nonlocal best
        name = f"ckpt_{u:04d}"
        model.save_pretrained(os.path.join(args.out_dir, name))
        pr = probe(model, backbone, head, fmt, probe_form, tgt, args, device, args.seed + 7)
        log(event="probe", update=u, **pr)
        if eval_forms:
            model.eval()
            summary, per_item, _, _ = ev.evaluate(backbone, head, fmt, items, A_held, [[] for _ in held], eval_forms, args.eval_rows,
                                                 args.roll_batch, device, seed=args.eval_seed + 1000, do_tf=True, verify=1, A_other=A_other,
                                                 log=lambda m: print(m, flush=True))
            json.dump({"update": u, "summary": summary, "items": per_item}, open(os.path.join(args.out_dir, f"eval_{name}.json"), "w"), indent=1)
            score = summary["all"]["w1_self"]  # model selection: self-answer distribution distance on held-out respondents, all questions
            if best is None or score < best[0]:
                best = (score, u)
                shutil.rmtree(os.path.join(args.out_dir, "best"), ignore_errors=True)
                shutil.copytree(os.path.join(args.out_dir, name), os.path.join(args.out_dir, "best"))
            log(event="eval", update=u, score=round(score, 4), best_update=best[1],
                **{g: {k: (round(v, 4) if isinstance(v, float) else v) for k, v in summary[g].items()} for g in ("all", "train_items", "heldout_items")},
                corr_self=summary["corr_self"], axes=summary["axes"], by_position=summary["by_position"], verify_max_diff=summary["verify_max_diff"])
        model.save_pretrained(os.path.join(args.out_dir, "last"))
        torch.save({"opt": opt.state_dict(), "sched": sched.state_dict(), "update": u, "best": best}, state_path)

    if start == 0:
        log(event="probe", update=0, **probe(model, backbone, head, fmt, probe_form, tgt, args, device, args.seed + 7))
    gen = torch.Generator(device=device)
    t_train, done = time.time(), 0
    for u in range(start, args.updates):
        form = random.Random(f"{args.seed}-form-{u}").sample(train_items, args.form_items)
        gen.manual_seed(args.seed * 1009 + u)
        parts = group_update(model, backbone, head, fmt, form, tgt, args, device, gen)
        gnorm = float(torch.nn.utils.clip_grad_norm_(params, 1.0))
        opt.step()
        sched.step()
        opt.zero_grad(set_to_none=True)
        done += 1
        el = time.time() - t_train
        log(event="train", update=u + 1, **{k: (round(v, 5) if isinstance(v, float) else v) for k, v in parts.items()}, grad_norm=round(gnorm, 4),
            lr=sched.get_last_lr()[0], min_per_update=round(el / done / 60, 2),
            peak_mem_gb=round(torch.cuda.max_memory_allocated() / 1e9, 1) if device == "cuda" else 0)
        if args.ckpt_every and (u + 1) % args.ckpt_every == 0:
            checkpoint(u + 1)
        if args.stop_after and done >= args.stop_after:
            log(event="stopped", update=u + 1)
            return
    if not args.ckpt_every or args.updates % args.ckpt_every:
        log(event="probe", update=args.updates, **probe(model, backbone, head, fmt, probe_form, tgt, args, device, args.seed + 7))
        model.save_pretrained(os.path.join(args.out_dir, "last"))
    log(event="done", best_update=best[1] if best else None, best_score=round(best[0], 4) if best else None, hours=round((time.time() - t0) / 3600, 2))


if __name__ == "__main__":
    main()
