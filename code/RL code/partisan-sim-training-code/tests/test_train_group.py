"""Local logic tests for train_group.py with the tiny random Olmo3 model and toy tokenizer of test_selfanswer.py."""
import json, os, sys, tempfile

import numpy as np
import torch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "code"))
sys.path.insert(0, os.path.dirname(__file__))
import eval_selfanswer as ev
import selfanswer as sa
import train_group as tg
from survey_format import SurveyFormatter
from test_selfanswer import ToyTok, synthetic, tiny_model
from types import SimpleNamespace


def onehot_group(A, rows, form, tgt, items):
    """Treat real respondents as a 'simulated' group whose probabilities are one-hot on their answers."""
    cols = [tgt.idx[it["id"]] for it in form]
    X = torch.tensor(A[np.ix_(rows, cols)].astype(np.int64))
    P = []
    for k, it in enumerate(form):
        p = torch.zeros(len(rows), it["hi"] - it["lo"] + 1, dtype=torch.float64)
        p[torch.arange(len(rows)), X[:, k] - it["lo"]] = 1.0
        P.append(p)
    return P, X


def test_loss_unbiased():
    """Groups drawn from the real population must score about zero on average (cross-fitting removes the noise bias);
    groups from the other party must score clearly worse."""
    items, people = synthetic(n_items=24, n_people=4000, seed=1)
    for p in people["dem"] + people["rep"]:      # complete answers for this test
        for it in items:
            p["answers"].setdefault(it["id"], it["lo"])
    tgt = tg.Targets(items, people["dem"], min_pair=100)
    A_dem, A_rep = ev.answer_matrix(people["dem"], items), ev.answer_matrix(people["rep"], items)
    rng = np.random.default_rng(0)
    form = items[:16]
    res = {"dem": [], "rep": [], "shuffled": []}
    for _ in range(400):
        rows = rng.choice(len(A_dem), 32, replace=False)
        A_shuf = A_dem[rows].copy()
        for j in range(A_shuf.shape[1]):          # same answers, but each question shuffled across people: no relation between answers
            A_shuf[:, j] = rng.permutation(A_shuf[:, j])
        for name, A, r in (("dem", A_dem, rows), ("rep", A_rep, rows), ("shuffled", A_shuf, np.arange(32))):
            _, parts = tg.group_loss(*onehot_group(A, r, form, tgt, items), form, tgt, 1.0)
            res[name].append([parts["marg"], parts["pair"], parts["cramer"], parts["pair_sq"]])
    d, r, sh = np.mean(res["dem"], 0), np.mean(res["rep"], 0), np.mean(res["shuffled"], 0)
    se = np.std(res["dem"], 0) / 20
    cols = [tgt.idx[it["id"]] for it in form]
    rho2 = float(np.mean(tgt.corr[np.ix_(cols, cols)][np.triu_indices(len(cols), 1)] ** 2))
    assert abs(d[0]) < 4 * se[0] + 1e-4 and abs(d[1]) < 4 * se[1] + 1e-3, (d, se)
    assert d[2] > 5 * abs(d[0]) and d[3] > 5 * abs(d[1]), "plain versions should carry the noise bias"
    assert r[0] > 20 * max(abs(d[0]), se[0]), (d, r)                       # other party: wrong answer distributions
    assert abs(sh[0]) < 4 * se[0] + 1e-4 and abs(sh[1] - rho2) < 0.25 * rho2, (sh, rho2)   # unrelated answers: pair term = mean squared real correlation
    print(f"ok: cross-fitted loss is unbiased (own party marg {d[0]:+.5f} pair {d[1]:+.5f}; plain {d[2]:.4f} {d[3]:.4f}; "
          f"other party marg {r[0]:.4f}; unrelated answers pair {sh[1]:.4f} vs mean squared correlation {rho2:.4f})")


def setup(dropout=0.0, seed=0, lr_rank=4):
    from peft import LoraConfig, get_peft_model
    tok, lm = ToyTok(), tiny_model(seed=seed)
    fmt = SurveyFormatter(tok)
    items, people = synthetic(n_items=30, n_people=600, seed=2)
    lm.lm_head.weight.data *= 8   # the random toy model's output layer is too weak to express non-uniform answers otherwise
    lm.config.use_cache = False
    lm.gradient_checkpointing_enable()
    lm.enable_input_require_grads()
    model = get_peft_model(lm, LoraConfig(r=lr_rank, lora_alpha=2 * lr_rank, lora_dropout=dropout, bias="none", task_type="CAUSAL_LM",
                                          target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]))
    backbone, head = ev.model_parts(model.get_base_model())
    return tok, fmt, items, people, model, backbone, head


def test_gradient_equivalence():
    """Two-pass gradient (score derivative w.r.t. probabilities, then one pass with gradients) == differentiating the score end to end."""
    tok, fmt, items, people, model, backbone, head = setup()
    torch.manual_seed(3)
    for n, p in model.named_parameters():
        if "lora_B" in n:
            torch.nn.init.normal_(p, std=0.05)
    tgt = tg.Targets(items, people["dem"], min_pair=50)
    form = [it for it in items if not it["heldout"]][:10]
    args = SimpleNamespace(group=8, roll_batch=4, grad_batch=3, lam=1.0, fmt_weight=0.0, fmt_slack=0.01)
    params = [p for p in model.parameters() if p.requires_grad]
    gen = torch.Generator().manual_seed(11)
    parts = tg.group_update(model, backbone, head, fmt, form, tgt, args, "cpu", gen)
    g1 = [p.grad.clone() for p in params]
    for p in params:
        p.grad = None
    # direct: same sampled answers, probabilities recomputed with gradients, loss differentiated end to end
    model.eval()
    values, probs, _ = tg.roll_group(backbone, head, fmt, form, 8, 4, "cpu", torch.Generator().manual_seed(11))
    model.train()
    ids, pos = tg.build_docs(fmt, form, values)
    logits = head(backbone(input_ids=torch.tensor(ids), use_cache=False).last_hidden_state[:, torch.tensor(pos)]).float()
    P = [torch.softmax(logits[:, k, torch.tensor(fmt.valid_ids(it))], dim=-1) for k, it in enumerate(form)]
    assert max(float((P[k].detach() - torch.tensor(probs[k])).abs().max()) for k in range(len(form))) < 1e-5
    loss, parts2 = tg.group_loss(P, torch.tensor(values), form, tgt, 1.0)
    loss.backward()
    g2 = [p.grad for p in params]
    num = sum(float(((a - b) ** 2).sum()) for a, b in zip(g1, g2)) ** 0.5
    den = sum(float((b ** 2).sum()) for b in g2) ** 0.5
    assert den > 0 and num / den < 1e-3, (num, den)
    assert abs(parts["loss"] - float(loss)) < 1e-5
    print(f"ok: two-pass gradient equals end-to-end gradient (relative difference {num / den:.2e}, norm {den:.3e})")


def test_training_learns():
    tok, fmt, items, people, model, backbone, head = setup(dropout=0.05)
    tgt = tg.Targets(items, people["dem"], min_pair=50)
    train_items = [it for it in items if not it["heldout"]]
    args = SimpleNamespace(group=16, roll_batch=8, grad_batch=4, lam=1.0, fmt_weight=0.0, fmt_slack=0.01, probe_group=64)
    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=3e-3, weight_decay=0.0)
    import random
    probe_form = random.Random("probe").sample(train_items, 12)
    before = tg.probe(model, backbone, head, fmt, probe_form, tgt, args, "cpu", 5)
    gen = torch.Generator()
    for u in range(60):
        form = random.Random(f"f{u}").sample(train_items, 12)
        gen.manual_seed(100 + u)
        parts = tg.group_update(model, backbone, head, fmt, form, tgt, args, "cpu", gen)
        gn = float(torch.nn.utils.clip_grad_norm_(params, 1.0))
        opt.step(); opt.zero_grad(set_to_none=True)
        if u % 10 == 0:
            print(f"   update {u}: w1 {parts['w1']:.4f} cramer {parts['cramer']:.4f} pair_sq {parts['pair_sq']:.4f} fmt {parts['fmt']:.3f} grad_norm {gn:.3f}")
    after = tg.probe(model, backbone, head, fmt, probe_form, tgt, args, "cpu", 5)
    print("   probe before:", {k: round(v, 4) for k, v in before.items()})
    print("   probe after :", {k: round(v, 4) for k, v in after.items()})
    assert after["cramer"] < 0.7 * before["cramer"] and after["w1"] < 0.8 * before["w1"], "distribution distance should drop"
    assert after["entropy"] > 0.5, "no collapse"
    print("ok: training on the group score reduces the distance to the target distributions")
    # format term alone: the toy model starts with almost no mass on valid answers, so the term is active and must raise it
    args.fmt_weight, args.lam = 1.0, 0.0
    m0 = before["mass_rollout"]
    for u in range(8):
        gen.manual_seed(500 + u)
        tg.group_update(model, backbone, head, fmt, random.Random(f"g{u}").sample(train_items, 12), tgt, args, "cpu", gen)
        torch.nn.utils.clip_grad_norm_(params, 1.0)
        opt.step(); opt.zero_grad(set_to_none=True)
    m1 = tg.probe(model, backbone, head, fmt, probe_form, tgt, args, "cpu", 5)["mass_rollout"]
    assert m1 > 3 * m0, (m0, m1)
    print(f"ok: format term raises the mass on valid answers when it is too low ({m0:.4f} -> {m1:.4f})")


def run_main(argv):
    sys.argv = ["train_group.py"] + argv
    tg.main()


def test_driver_and_resume():
    import transformers
    tok = ToyTok()
    items, people = synthetic(n_items=30, n_people=300, seed=4)
    with tempfile.TemporaryDirectory() as d:
        data = os.path.join(d, "data"); os.makedirs(data)
        json.dump(items, open(os.path.join(data, "items.json"), "w"))
        for party in ("dem", "rep"):
            for split, rows in (("train", people[party][:220]), ("heldout", people[party][220:])):
                with open(os.path.join(data, f"{party}_{split}.jsonl"), "w") as f:
                    for p in rows:
                        f.write(json.dumps(p) + "\n")
        transformers.AutoTokenizer.from_pretrained = staticmethod(lambda *a, **k: tok)
        transformers.AutoModelForCausalLM.from_pretrained = staticmethod(lambda *a, **k: tiny_model(seed=0))
        common = ["--party", "dem", "--data_dir", data, "--updates", "4", "--group", "8", "--form_items", "12", "--ckpt_every", "2",
                  "--eval_perms", "2", "--eval_rows", "8", "--min_pair", "40", "--lr", "1e-3", "--dropout", "0", "--probe_group", "8", "--grad_batch", "3"]
        a, b = os.path.join(d, "a"), os.path.join(d, "b")
        run_main(common + ["--out_dir", a])
        run_main(common + ["--out_dir", b, "--stop_after", "2"])
        run_main(common + ["--out_dir", b, "--resume"])
        from safetensors.torch import load_file
        wa, wb = load_file(os.path.join(a, "ckpt_0004", "adapter_model.safetensors")), load_file(os.path.join(b, "ckpt_0004", "adapter_model.safetensors"))
        diff = max(float((wa[k] - wb[k]).abs().max()) for k in wa)
        assert diff < 1e-6, f"interrupted + resumed run must reproduce the uninterrupted one (max weight difference {diff})"
        moved = max(float(v.abs().max()) for k, v in wa.items() if "lora_B" in k)
        assert moved > 0, "adapter weights did not move"
        for name in ("ckpt_0002", "ckpt_0004", "best", "last"):
            assert os.path.exists(os.path.join(a, name, "adapter_model.safetensors")), name
        ev_json = json.load(open(os.path.join(a, "eval_ckpt_0004.json")))
        assert "w1_self" in ev_json["summary"]["all"]
        log = [json.loads(l) for l in open(os.path.join(a, "log.jsonl"))]
        events = [e["event"] for e in log]
        assert events.count("train") == 4 and events.count("eval") == 2 and events.count("probe") == 3 and events[-1] == "done", events
        logb = [json.loads(l) for l in open(os.path.join(b, "log.jsonl"))]
        assert [e["event"] for e in logb].count("train") == 4 and any(e["event"] == "resume" for e in logb)
        # starting from an existing adapter
        c = os.path.join(d, "c")
        run_main(common + ["--out_dir", c, "--init_adapter", os.path.join(a, "best"), "--updates", "2", "--ckpt_every", "0", "--eval_perms", "0"])
        assert os.path.exists(os.path.join(c, "last", "adapter_model.safetensors"))
        print(f"ok: driver, checkpoints, evaluation, resume (max weight difference {diff:.1e}), start from an adapter")


if __name__ == "__main__":
    test_loss_unbiased()
    test_gradient_equivalence()
    test_training_learns()
    test_driver_and_resume()
    print("ALL TESTS PASSED")
