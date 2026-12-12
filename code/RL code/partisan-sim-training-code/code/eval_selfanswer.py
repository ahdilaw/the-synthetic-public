"""Self-answer evaluation on ANES: when simulated respondents answer a questionnaire on their own
(each sampled answer is written back into the context), do they look like real respondents as a group?

For every form (an ordered set of questions) the script
  1. picks real respondents of the target split who answered every question of the form,
  2. simulates one respondent per picked person, with the same identity block if one is used  -> "self",
  3. predicts the picked people's real answers with their real answers in the context          -> "tf"
     (teacher-forced; this is the condition of the evaluation inside train_lora.py),
and compares the answer distributions with ALL respondents of the target split.
The picked real people themselves give the noise floor of the sample-based numbers ("real_sample").

Only ANES data are read. Nothing here touches A1R.

Example
    python eval_selfanswer.py --party dem --data_dir ../data/processed --out_dir ../results/selfanswer \
        --adapter sft=../adapters/dem_r16_q48/best \
        --variant base:party --variant base:full --variant sft:none --variant sft:full --scopes mixed,heldout
"""
import argparse, json, math, os, random, time

import numpy as np
import torch

import selfanswer as sa
from survey_format import SurveyFormatter

FIELDS = {"none": [], "party": ["party"], "full": ["party", "age", "gender", "race", "education"]}


def read_jsonl(path):
    return [json.loads(l) for l in open(path, encoding="utf-8")]


def answer_matrix(people, items):
    idx = {it["id"]: j for j, it in enumerate(items)}
    A = np.full((len(people), len(items)), np.nan)
    for i, p in enumerate(people):
        for q, v in p["answers"].items():
            if q in idx:
                A[i, idx[q]] = v
    return A


def marginals(A, items):
    out = []
    for j, it in enumerate(items):
        col = A[:, j]
        out.append(sa.normalize(sa.histogram(col[~np.isnan(col)], it["lo"], it["hi"])))
    return out


def make_forms(items, scope, perms, form_items, seed):
    """mixed: all questions; heldout: only questions never used in training; train: only training questions.
    Each permutation of the pool is cut into forms of form_items questions."""
    pool = {"mixed": items, "heldout": [it for it in items if it["heldout"]], "train": [it for it in items if not it["heldout"]]}[scope]
    forms = []
    for r in range(perms):
        order = list(pool)
        random.Random(f"{seed}-{scope}-{r}").shuffle(order)
        forms += [order[k:k + form_items] for k in range(0, len(order), form_items)]
    return forms


def group_summary(rows):
    def avg(key, f=lambda v: v):
        vals = [f(r[key]) for r in rows if r.get(key) is not None]
        return float(np.mean(vals)) if vals else None

    def geomean(key):
        vals = [max(r[key], 1e-3) for r in rows if r.get(key) is not None]
        return float(np.exp(np.mean(np.log(vals)))) if vals else None

    g = {"items": len(rows)}
    for key in ("w1_self", "w1_self_sampled", "w1_real_sample", "w1_tf", "tv_self", "tv_tf", "w1_other_party", "w1_uniform"):
        g[key] = avg(key)
    g["abs_mean_diff_self"] = avg("mean_diff_self", abs)
    g["abs_mean_diff_tf"] = avg("mean_diff_tf", abs)
    g["sd_ratio_self"] = geomean("sd_ratio_self")
    g["sd_ratio_tf"] = geomean("sd_ratio_tf")
    n = sum(r.get("n_tf", 0) for r in rows)
    g["nll_tf"] = float(sum(r["nll_tf"] * r["n_tf"] for r in rows if r.get("n_tf")) / n) if n else None
    return g


def evaluate(backbone, head, fmt, items, A_real, ident, forms, rows_per_form, batch, device, seed,
             do_tf=True, verify=0, A_other=None, min_sim=30, min_real=100, log=print):
    nI = len(items)
    idx = {it["id"]: j for j, it in enumerate(items)}
    real = marginals(A_real, items)
    mom = [sa.moments(real[j], items[j]["lo"]) for j in range(nI)]
    real_m, real_s = np.array([m for m, _ in mom]), np.array([s for _, s in mom])
    rng = np.random.default_rng(seed)
    gen = torch.Generator(device=device)
    gen.manual_seed(seed)
    ident_len = np.array([len(x) for x in ident])

    zeros = lambda: [np.zeros(it["hi"] - it["lo"] + 1) for it in items]
    self_p, self_c, tf_p, rs_c = zeros(), zeros(), zeros(), zeros()
    self_n, tf_n, tf_nll = np.zeros(nI), np.zeros(nI), np.zeros(nI)
    mass = {"self": [0.0, 0], "tf": [0.0, 0]}
    drift = {s: {"abs_bias": np.zeros(4), "entropy": np.zeros(4), "n": np.zeros(4)} for s in ("self", "tf")}
    repeat = {"self": [0, 0], "real": [0, 0]}
    A_sim, A_pair = [], []
    max_diff, verified, tokens, docs, t0 = 0.0, 0, 0, 0, time.time()

    for f, form in enumerate(forms):
        cols = [idx[it["id"]] for it in form]
        complete = np.where(~np.isnan(A_real[:, cols]).any(axis=1))[0]
        if len(complete) == 0:
            log(f"form {f}: no respondent answered all {len(form)} questions, skipped")
            continue
        # all rows of a batch need identity blocks of equal token length: use one length class per form,
        # drawn with probability proportional to its size
        lens, counts = np.unique(ident_len[complete], return_counts=True)
        elig = counts >= rows_per_form
        if elig.any():
            L = rng.choice(lens[elig], p=counts[elig] / counts[elig].sum())
            chosen = rng.choice(complete[ident_len[complete] == L], rows_per_form, replace=False)
        else:
            L = lens[np.argmax(counts)]
            chosen = rng.choice(complete[ident_len[complete] == L], rows_per_form, replace=True)
        expect = {"self": [], "tf": []}
        entro = {"self": [], "tf": []}
        for s in range(0, rows_per_form, batch):
            rows = chosen[s:s + batch]
            id_rows = [ident[i] for i in rows]
            real_ans = A_real[np.ix_(rows, cols)].astype(np.int64)
            roll = sa.rollout(backbone, head, fmt, form, id_rows, device, gen)
            outs = {"self": roll}
            if do_tf:
                outs["tf"] = sa.teacher_forced(backbone, head, fmt, form, real_ans, id_rows, device)
            if verified < verify and s == 0:
                # the cached step-by-step pass must give the same probabilities as one full pass over the finished document
                chk = sa.teacher_forced(backbone, head, fmt, form, roll["values"][:1], id_rows[:1], device)
                d = max(float(np.abs(chk["probs"][k][0] - roll["probs"][k][0]).max()) for k in range(len(form)))
                max_diff, verified = max(max_diff, d), verified + 1
                log(f"verify: form {f}, {chk['tokens']} tokens, max |p_stepwise - p_full| = {d:.5f}")
            for src, o in outs.items():
                e = np.zeros((len(rows), len(form)))
                h = np.zeros_like(e)
                for k, it in enumerate(form):
                    j, p = cols[k], o["probs"][k].astype(np.float64)
                    e[:, k] = p @ np.arange(it["lo"], it["hi"] + 1)
                    h[:, k] = sa.entropy(p)
                    if src == "self":
                        self_p[j] += p.sum(0)
                        self_c[j] += sa.histogram(o["values"][:, k], it["lo"], it["hi"])
                        self_n[j] += len(rows)
                    else:
                        tf_p[j] += p.sum(0)
                        tf_n[j] += len(rows)
                        tf_nll[j] -= np.log(np.clip(p[np.arange(len(rows)), real_ans[:, k] - it["lo"]], 1e-12, 1.0)).sum()
                expect[src].append(e)
                entro[src].append(h)
                mass[src][0] += float(o["mass"].sum())
                mass[src][1] += o["mass"].size
            for k, it in enumerate(form):
                rs_c[cols[k]] += sa.histogram(real_ans[:, k], it["lo"], it["hi"])
            row = np.full((len(rows), nI), np.nan)
            row[:, cols] = roll["values"]
            A_sim.append(row)
            row = np.full((len(rows), nI), np.nan)
            row[:, cols] = real_ans
            A_pair.append(row)
            repeat["self"][0] += int((roll["values"][:, 1:] == roll["values"][:, :-1]).sum())
            repeat["self"][1] += roll["values"][:, 1:].size
            repeat["real"][0] += int((real_ans[:, 1:] == real_ans[:, :-1]).sum())
            repeat["real"][1] += real_ans[:, 1:].size
            tokens += (len(id_rows[0]) + sum(len(fmt.prefix(it)) + 1 + len(fmt.sep) for it in form)) * len(rows)
            docs += len(rows)
        # does the error grow along the questionnaire? bias of the expected answer against the real mean, by position
        for src in ("self", "tf"):
            if not expect[src]:
                continue
            e, h = np.concatenate(expect[src]), np.concatenate(entro[src])
            for k, it in enumerate(form):
                b, j = min(k // 12, 3), cols[k]
                drift[src]["abs_bias"][b] += abs(e[:, k].mean() - real_m[j]) / (it["hi"] - it["lo"])
                drift[src]["entropy"][b] += h[:, k].mean()
                drift[src]["n"][b] += 1
        if (f + 1) % 5 == 0 or f + 1 == len(forms):
            el = time.time() - t0
            mem = torch.cuda.max_memory_allocated() / 1e9 if str(device).startswith("cuda") else 0.0
            log(f"form {f + 1}/{len(forms)}: {docs} simulated respondents, {el / 60:.1f} min, {tokens / el:.0f} tokens/s "
                f"(rollout tokens over all time), peak memory {mem:.1f} GB")

    other = marginals(A_other, items) if A_other is not None else None
    per_item = []
    for j, it in enumerate(items):
        if self_n[j] == 0:
            continue
        lo, rg = it["lo"], it["hi"] - it["lo"]
        p_self = self_p[j] / self_n[j]
        m, s = sa.moments(p_self, lo)
        d = {"id": it["id"], "heldout": bool(it["heldout"]), "lo": lo, "hi": it["hi"], "n": int(self_n[j]),
             "real_mean": float(real_m[j]), "real_sd": float(real_s[j]), "self_mean": m, "self_sd": s,
             "w1_self": sa.w1(p_self, real[j]), "w1_self_sampled": sa.w1(self_c[j] / self_n[j], real[j]),
             "w1_real_sample": sa.w1(sa.normalize(rs_c[j]), real[j]), "tv_self": sa.tv(p_self, real[j]),
             "mean_diff_self": (m - real_m[j]) / rg, "sd_ratio_self": s / real_s[j] if real_s[j] > 0 else None,
             "w1_uniform": sa.w1(np.full(rg + 1, 1.0 / (rg + 1)), real[j])}
        if other is not None and other[j].sum() > 0:
            d["w1_other_party"] = sa.w1(other[j], real[j])
        if tf_n[j] > 0:
            p_tf = tf_p[j] / tf_n[j]
            mt, st = sa.moments(p_tf, lo)
            d.update(n_tf=int(tf_n[j]), tf_mean=mt, tf_sd=st, w1_tf=sa.w1(p_tf, real[j]), tv_tf=sa.tv(p_tf, real[j]),
                     mean_diff_tf=(mt - real_m[j]) / rg, sd_ratio_tf=st / real_s[j] if real_s[j] > 0 else None,
                     nll_tf=float(tf_nll[j] / tf_n[j]))
        per_item.append(d)

    summary = {"all": group_summary(per_item),
               "train_items": group_summary([r for r in per_item if not r["heldout"]]),
               "heldout_items": group_summary([r for r in per_item if r["heldout"]])}
    A_sim, A_pair = np.concatenate(A_sim), np.concatenate(A_pair)
    c_real, n_real = sa.pairwise_corr(A_real)
    c_sim, n_sim = sa.pairwise_corr(A_sim)
    c_pair, n_pair = sa.pairwise_corr(A_pair)
    summary["corr_self"] = sa.corr_compare(c_sim, n_sim, c_real, n_real, min_sim, min_real)
    summary["corr_real_sample"] = sa.corr_compare(c_pair, n_pair, c_real, n_real, min_sim, min_real)
    axes, eig, R = sa.principal_axes(c_real, 2)
    sd_z = np.where(real_s > 0, real_s, np.nan)
    with np.errstate(invalid="ignore"):
        sc_sim = sa.axis_scores(A_sim, real_m, sd_z, axes, R)
        sc_pair = sa.axis_scores(A_pair, real_m, sd_z, axes, R)
    summary["axes"] = {"eigenvalues": [float(x) for x in eig],
                       "self_mean": np.nanmean(sc_sim, 0).tolist(), "self_sd": np.nanstd(sc_sim, 0).tolist(),
                       "real_sample_mean": np.nanmean(sc_pair, 0).tolist(), "real_sample_sd": np.nanstd(sc_pair, 0).tolist()}
    summary["by_position"] = {src: {"abs_bias": (d["abs_bias"] / np.maximum(d["n"], 1)).tolist(),
                                    "entropy": (d["entropy"] / np.maximum(d["n"], 1)).tolist(), "n": d["n"].tolist()}
                              for src, d in drift.items() if d["n"].sum() > 0}
    summary["repeat_rate"] = {k: v[0] / max(1, v[1]) for k, v in repeat.items()}
    summary["mass_on_valid"] = {k: v[0] / v[1] for k, v in mass.items() if v[1]}
    summary["verify_max_diff"] = max_diff if verified else None
    summary["simulated_respondents"] = int(docs)
    summary["minutes"] = round((time.time() - t0) / 60, 2)
    return summary, per_item, A_sim, A_pair


def model_parts(lm):
    return lm.base_model, lm.get_output_embeddings()


def check_parts(lm, backbone, head, fmt, items, device):
    """backbone + head must reproduce the full model's logits (same check as in train_lora.py)."""
    with torch.no_grad():
        x = torch.tensor([fmt.prefix(items[0])[:32]], device=device)
        a = lm(input_ids=x).logits[0, -1].float()
        b = head(backbone(input_ids=x).last_hidden_state[0, -1]).float()
    assert torch.allclose(a, b, atol=1e-2, rtol=1e-2), "backbone+head does not reproduce the model's logits"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="allenai/Olmo-3-1025-7B")
    ap.add_argument("--party", required=True, choices=["dem", "rep"])
    ap.add_argument("--data_dir", required=True)
    ap.add_argument("--out_dir", required=True)
    ap.add_argument("--target", default="heldout", choices=["heldout", "train"], help="real respondents to compare with")
    ap.add_argument("--adapter", action="append", default=[], metavar="NAME=DIR")
    ap.add_argument("--variant", action="append", default=[], metavar="NAME:IDENTITY",
                    help="NAME is 'base' or an adapter name; IDENTITY is none, party or full")
    ap.add_argument("--scopes", default="mixed,heldout")
    ap.add_argument("--perms", type=int, default=10, help="random orderings of the question pool per scope")
    ap.add_argument("--form_items", type=int, default=48)
    ap.add_argument("--rows_per_form", type=int, default=16, help="simulated respondents per form")
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--no_teacher_forced", action="store_true")
    ap.add_argument("--verify", type=int, default=2, help="rollouts per run re-checked with a full forward pass")
    ap.add_argument("--min_sim", type=int, default=30)
    ap.add_argument("--min_real", type=int, default=100)
    ap.add_argument("--max_people", type=int, default=0, help="debug: use only this many target respondents")
    ap.add_argument("--seed", type=int, default=20261122)
    args = ap.parse_args()

    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer

    os.makedirs(args.out_dir, exist_ok=True)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    t0 = time.time()

    def log(msg):
        print(f"[{(time.time() - t0) / 60:6.1f} min] {msg}", flush=True)

    items = json.load(open(os.path.join(args.data_dir, "items.json"), encoding="utf-8"))
    people = read_jsonl(os.path.join(args.data_dir, f"{args.party}_{args.target}.jsonl"))
    if args.max_people:
        people = people[: args.max_people]
    other_party = "rep" if args.party == "dem" else "dem"
    A_real = answer_matrix(people, items)
    A_other = answer_matrix(read_jsonl(os.path.join(args.data_dir, f"{other_party}_{args.target}.jsonl")), items)
    adapters = dict(a.split("=", 1) for a in args.adapter)
    variants = [tuple(v.split(":")) for v in args.variant]
    for name, ident_kind in variants:
        assert name == "base" or name in adapters, f"unknown adapter name {name}"
        assert ident_kind in FIELDS, f"unknown identity setting {ident_kind}"
    scopes = args.scopes.split(",")
    log(f"party={args.party} target={args.target} people={len(people)} items={len(items)} device={device} "
        f"gpu={torch.cuda.get_device_name(0) if device == 'cuda' else 'cpu'} args={vars(args)}")

    tok = AutoTokenizer.from_pretrained(args.model)
    fmt = SurveyFormatter(tok)
    dtype = torch.bfloat16 if device == "cuda" else torch.float32
    base = AutoModelForCausalLM.from_pretrained(args.model, dtype=dtype).to(device).eval()
    log("model loaded")

    table = []
    order = ["base"] + [n for n in adapters if any(v[0] == n for v in variants)]
    for vi, name in enumerate(order):
        mine = [v for v in variants if v[0] == name]
        if not mine:
            continue
        if name == "base":
            lm, pm = base, None
        else:
            pm = PeftModel.from_pretrained(base, adapters[name]).eval()
            lm = pm.get_base_model()
            log(f"adapter '{name}' loaded from {adapters[name]}")
        backbone, head = model_parts(lm)
        check_parts(lm, backbone, head, fmt, items, device)
        for _, ident_kind in mine:
            ident = [sa.identity_ids(fmt, p["identity"], FIELDS[ident_kind]) for p in people]
            for si, scope in enumerate(scopes):
                forms = make_forms(items, scope, args.perms, args.form_items, args.seed)
                tag = f"{args.party}_{args.target}_{name}_{ident_kind}_{scope}"
                log(f"=== {tag}: {len(forms)} forms x {args.rows_per_form} simulated respondents")
                summary, per_item, A_sim, A_pair = evaluate(
                    backbone, head, fmt, items, A_real, ident, forms, args.rows_per_form, args.batch, device,
                    seed=args.seed + 1000 * vi + 10 * si + list(FIELDS).index(ident_kind), do_tf=not args.no_teacher_forced,
                    verify=args.verify, A_other=A_other, min_sim=args.min_sim, min_real=args.min_real, log=log)
                res = {"tag": tag, "party": args.party, "target": args.target, "model": name, "identity": ident_kind, "scope": scope,
                       "adapter_dir": adapters.get(name), "args": vars(args), "summary": summary, "items": per_item}
                json.dump(res, open(os.path.join(args.out_dir, tag + ".json"), "w"), indent=1)
                np.savez_compressed(os.path.join(args.out_dir, tag + ".npz"), sim=A_sim.astype(np.float32), real_sample=A_pair.astype(np.float32),
                                    item_ids=np.array([it["id"] for it in items]))
                table.append(res)
                for grp in ("train_items", "heldout_items"):
                    g = summary[grp]
                    if not g["items"]:
                        continue
                    f3 = lambda v: "   n/a" if v is None else f"{v:6.3f}"
                    log(f"{tag} [{grp}] w1 self {f3(g['w1_self'])} | tf {f3(g['w1_tf'])} | real sample {f3(g['w1_real_sample'])} | "
                        f"other party {f3(g['w1_other_party'])} || sd ratio self {f3(g['sd_ratio_self'])} tf {f3(g['sd_ratio_tf'])} || nll tf {f3(g['nll_tf'])}")
                c, a = summary["corr_self"], summary["axes"]
                log(f"{tag} corr slope {c.get('slope')} pattern r {c.get('pattern_r')} undefined {c.get('undefined_share')} | "
                    f"axis1 mean {a['self_mean'][0]:.2f} sd {a['self_sd'][0]:.2f} | repeat self {summary['repeat_rate']['self']:.3f} "
                    f"real {summary['repeat_rate']['real']:.3f} | mass {summary['mass_on_valid']} | verify {summary['verify_max_diff']}")
        if pm is not None:
            base = pm.unload()
            log(f"adapter '{name}' removed")
    json.dump([{k: r[k] for k in ("tag", "model", "identity", "scope", "summary")} for r in table],
              open(os.path.join(args.out_dir, f"summary_{args.party}_{args.target}.json"), "w"), indent=1)
    log("done")


if __name__ == "__main__":
    main()
