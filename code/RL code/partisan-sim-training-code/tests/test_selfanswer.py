"""Local logic tests for selfanswer.py / eval_selfanswer.py with a tiny random Olmo3 model and a toy tokenizer.
These test the mechanics (token layout, cache equivalence, sampling, metrics, adapter load/unload),
not the behaviour of the real 7B model."""
import json, os, re, sys, tempfile

import numpy as np
import torch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "code"))
import selfanswer as sa
import eval_selfanswer as ev
from survey_format import SurveyFormatter
from transformers import Olmo3Config, Olmo3ForCausalLM

VOCAB = 3000


class ToyTok:
    """Numbers 0-100 are single tokens, a space is its own token, words are single tokens."""
    pat = re.compile(r"\d+|\n\n|\n| |[A-Za-z]+|.", re.S)

    def __init__(self):
        self.t2i, self.i2t = {}, {}

    def _id(self, t):
        if t not in self.t2i:
            i = len(self.t2i) + 5
            assert i < VOCAB, "toy vocabulary exhausted"
            self.t2i[t], self.i2t[i] = i, t
        return self.t2i[t]

    def encode(self, s, add_special_tokens=False):
        out = []
        for t in self.pat.findall(s):
            if t.isdigit() and not (str(int(t)) == t and int(t) <= 100):
                out += [self._id(c) for c in t]
            else:
                out.append(self._id(t))
        return out

    def decode(self, ids):
        return "".join(self.i2t[i] for i in ids)


def tiny_model(seed=0, window=48):
    torch.manual_seed(seed)
    cfg = Olmo3Config(vocab_size=VOCAB, hidden_size=64, intermediate_size=128, num_hidden_layers=4, num_attention_heads=4,
                      max_position_embeddings=8192, sliding_window=window, pad_token_id=1, eos_token_id=2,
                      rope_scaling={"rope_type": "yarn", "factor": 8.0, "original_max_position_embeddings": 1024,
                                    "attention_factor": 1.2, "beta_fast": 32, "beta_slow": 1}, rope_theta=500000)
    assert cfg.layer_types == ["sliding_attention"] * 3 + ["full_attention"]
    return Olmo3ForCausalLM(cfg).eval()


def synthetic(n_items=30, n_people=400, seed=0):
    rng = np.random.default_rng(seed)
    scales = [(1, 5), (1, 7), (0, 100), (1, 4), (1, 5), (1, 3)]
    items = []
    for j in range(n_items):
        lo, hi = scales[j % len(scales)]
        items.append({"id": f"V{j:03d}", "topic": "t", "text": f"Item {j} about topic number {j}? ({lo} = low, {hi} = high)",
                      "lo": lo, "hi": hi, "codes": {}, "heldout": j % 5 == 4})
    load = rng.normal(0, 1, n_items)
    labels = {"party": ["Strong Democrat", "Not very strong Democrat", "Independent, leaning Democrat"], "age": ["18-29", "30-44", "45-59", "60 or older"],
              "gender": ["Male", "Female"], "race": ["White, non-Hispanic", "Black, non-Hispanic", "Hispanic"], "education": ["High school or less", "Some college"]}
    people = {}
    for party, shift in (("dem", -0.7), ("rep", 0.7)):
        rows = []
        for i in range(n_people):
            z = rng.normal(shift, 1)
            ans = {}
            for j, it in enumerate(items):
                if rng.random() < 0.06:
                    continue
                u = 1 / (1 + np.exp(-(0.9 * load[j] * z + rng.normal(0, 1))))
                ans[it["id"]] = int(np.clip(round(it["lo"] + u * (it["hi"] - it["lo"])), it["lo"], it["hi"]))
            rows.append({"id": f"{party}{i}", "party7": 1, "identity": {k: v[int(rng.integers(len(v)))] for k, v in labels.items()}, "answers": ans})
        people[party] = rows
    return items, people


def test_equivalence_and_format():
    tok, lm = ToyTok(), tiny_model()
    fmt = SurveyFormatter(tok)
    items, people = synthetic()
    backbone, head = ev.model_parts(lm)
    ev.check_parts(lm, backbone, head, fmt, items, "cpu")
    gen = torch.Generator().manual_seed(1)
    form = items[:12]
    for fields in ([], ["party"], ["party", "age", "gender", "race", "education"]):
        p = people["dem"][0]
        idr = sa.identity_ids(fmt, p["identity"], fields)
        roll = sa.rollout(backbone, head, fmt, form, [idr] * 3, "cpu", gen)
        chk = sa.teacher_forced(backbone, head, fmt, form, roll["values"], [idr] * 3, "cpu")
        d = max(float(np.abs(chk["probs"][k] - roll["probs"][k]).max()) for k in range(len(form)))
        assert chk["tokens"] > 3 * lm.config.sliding_window, "test document should be longer than the sliding window"
        assert d < 1e-4, f"stepwise (cached) and full-pass probabilities differ: {d}"
        # same token layout and probabilities as SurveyFormatter.build + the full model, i.e. the training format
        answers = {it["id"]: int(roll["values"][0, k]) for k, it in enumerate(form)}
        ids, pos, used = fmt.build(form, answers, {k: p["identity"][k] for k in fields} if fields else None)
        with torch.no_grad():
            logits = lm(input_ids=torch.tensor([ids])).logits[0].float()
        for k, it in enumerate(form):
            assert ids[pos[k]] == fmt.num[answers[it["id"]]]
            q = torch.softmax(logits[pos[k] - 1], -1)[fmt.valid_ids(it)]
            q = (q / q.sum()).numpy()
            assert np.abs(q - roll["probs"][k][0]).max() < 1e-4, (fields, k)
    print("ok: stepwise == full pass == SurveyFormatter.build layout (with and without identity, document longer than the window)")


def test_sampling():
    tok, lm = ToyTok(), tiny_model()
    fmt = SurveyFormatter(tok)
    items, _ = synthetic()
    backbone, head = ev.model_parts(lm)
    gen = torch.Generator().manual_seed(2)
    form = [items[1], items[0]]
    roll = sa.rollout(backbone, head, fmt, form, [[]] * 4000, "cpu", gen)
    p = roll["probs"][0][0]
    assert np.abs(roll["probs"][0] - p).max() < 1e-5, "same context must give the same probabilities"
    emp = sa.normalize(sa.histogram(roll["values"][:, 0], form[0]["lo"], form[0]["hi"]))
    assert np.abs(emp - p).max() < 0.03, (emp, p)
    # second answer: the sampled histogram must match the average of the conditional probabilities
    emp2 = sa.normalize(sa.histogram(roll["values"][:, 1], form[1]["lo"], form[1]["hi"]))
    assert np.abs(emp2 - roll["probs"][1].mean(0)).max() < 0.03
    assert roll["values"][:, 0].min() >= form[0]["lo"] and roll["values"][:, 0].max() <= form[0]["hi"]
    print("ok: sampled answers follow the model's probabilities")


def test_metrics():
    rng = np.random.default_rng(0)
    p = sa.normalize(np.array([1, 2, 3, 4, 5.0]))
    assert sa.w1(p, p) == 0 and sa.tv(p, p) == 0
    a, b = np.array([1, 0, 0, 0, 0.0]), np.array([0, 0, 0, 0, 1.0])
    assert abs(sa.w1(a, b) - 1) < 1e-12 and abs(sa.tv(a, b) - 1) < 1e-12
    assert abs(sa.w1(np.array([1, 0, 0.0]), np.array([0, 1, 0.0])) - 0.5) < 1e-12
    m, s = sa.moments(np.array([0.5, 0, 0.5]), 1)
    assert abs(m - 2) < 1e-12 and abs(s - 1) < 1e-12
    assert abs(sa.entropy(np.full((1, 4), 0.25))[0] - 1) < 1e-9 and sa.entropy(np.array([[1.0, 0, 0, 0]]))[0] < 1e-9
    # pairwise correlations with missing values against numpy on complete pairs
    X = rng.normal(size=(500, 6)); X[:, 1] += X[:, 0]; X[:, 2] -= 0.5 * X[:, 0]
    A = X.copy(); A[rng.random(A.shape) < 0.2] = np.nan
    c, n = sa.pairwise_corr(A)
    for j, k in ((0, 1), (0, 2), (3, 4)):
        ok = ~np.isnan(A[:, j]) & ~np.isnan(A[:, k])
        assert abs(c[j, k] - np.corrcoef(A[ok, j], A[ok, k])[0, 1]) < 1e-9 and n[j, k] == ok.sum()
    # a fresh sample from the same population: slope near 1; independent answers: slope near 0
    items, people = synthetic(n_items=40, n_people=3000)
    A_real = ev.answer_matrix(people["dem"], items)
    c_real, n_real = sa.pairwise_corr(A_real)
    half = ev.answer_matrix(people["dem"][:600], items)
    res = sa.corr_compare(*sa.pairwise_corr(half), c_real, n_real)
    assert 0.85 < res["slope"] < 1.15 and res["rms_diff_debiased"] < 0.05, res
    shuffled = half.copy()
    for j in range(shuffled.shape[1]):
        shuffled[:, j] = rng.permutation(shuffled[:, j])
    res0 = sa.corr_compare(*sa.pairwise_corr(shuffled), c_real, n_real)
    assert abs(res0["slope"]) < 0.15, res0
    # axis scores: real respondents have mean 0 and sd 1; shuffled answers have a smaller spread on the main axis
    real = ev.marginals(A_real, items)
    mom = [sa.moments(real[j], items[j]["lo"]) for j in range(len(items))]
    mu, sd = np.array([m for m, _ in mom]), np.array([s for _, s in mom])
    axes, eig, R = sa.principal_axes(c_real, 2)
    sub = half.copy(); sub[:, 20:] = np.nan            # as if only 20 of the questions were asked
    sc = sa.axis_scores(sub, mu, sd, axes, R)
    assert abs(np.nanmean(sc[:, 0])) < 0.15 and 0.85 < np.nanstd(sc[:, 0]) < 1.15, (np.nanmean(sc, 0), np.nanstd(sc, 0))
    sub0 = shuffled.copy(); sub0[:, 20:] = np.nan
    sc0 = sa.axis_scores(sub0, mu, sd, axes, R)
    assert np.nanstd(sc0[:, 0]) < 0.8 * np.nanstd(sc[:, 0]), (np.nanstd(sc0[:, 0]), np.nanstd(sc[:, 0]))
    print(f"ok: metrics (real-sample slope {res['slope']:.2f}, shuffled slope {res0['slope']:.2f}, axis sd real {np.nanstd(sc[:, 0]):.2f} shuffled {np.nanstd(sc0[:, 0]):.2f})")


def test_driver():
    """Whole command-line path with the tiny model: base variants first, then an adapter, then unload."""
    import transformers
    from peft import LoraConfig, get_peft_model
    tok = ToyTok()
    items, people = synthetic(n_items=30, n_people=300)
    with tempfile.TemporaryDirectory() as d:
        data, out, ad = os.path.join(d, "data"), os.path.join(d, "out"), os.path.join(d, "adapter")
        os.makedirs(data)
        json.dump(items, open(os.path.join(data, "items.json"), "w"))
        for party in ("dem", "rep"):
            with open(os.path.join(data, f"{party}_heldout.jsonl"), "w") as f:
                for p in people[party]:
                    f.write(json.dumps(p) + "\n")
        # a LoRA adapter with non-zero weights, saved the way train_lora.py saves it
        lm = tiny_model(seed=0)
        pm = get_peft_model(lm, LoraConfig(r=4, lora_alpha=8, lora_dropout=0.05, bias="none", task_type="CAUSAL_LM",
                                           target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]))
        torch.manual_seed(5)
        for n, p in pm.named_parameters():
            if "lora_B" in n:
                torch.nn.init.normal_(p, std=0.3)
        pm.save_pretrained(ad)
        base = tiny_model(seed=0)
        x = torch.tensor([SurveyFormatter(tok).prefix(items[0])])
        with torch.no_grad():
            before = base(input_ids=x).logits.clone()
        transformers.AutoTokenizer.from_pretrained = staticmethod(lambda *a, **k: tok)
        transformers.AutoModelForCausalLM.from_pretrained = staticmethod(lambda *a, **k: base)
        sys.argv = ["eval_selfanswer.py", "--party", "dem", "--data_dir", data, "--out_dir", out, "--adapter", f"sft={ad}",
                    "--variant", "base:party", "--variant", "base:full", "--variant", "sft:none", "--variant", "sft:full",
                    "--scopes", "mixed,heldout", "--perms", "6", "--form_items", "12", "--rows_per_form", "16", "--batch", "8",
                    "--min_sim", "20", "--min_real", "50"]
        ev.main()
        with torch.no_grad():
            after = base(input_ids=x).logits
        assert torch.allclose(before, after, atol=1e-6), "unloading the adapter must restore the original model"
        table = json.load(open(os.path.join(out, "summary_dem_heldout.json")))
        assert len(table) == 8, len(table)
        by = {r["tag"]: r["summary"] for r in table}
        for tag, s in by.items():
            assert s["verify_max_diff"] is not None and s["verify_max_diff"] < 1e-4, (tag, s["verify_max_diff"])
            assert 0.8 < s["axes"]["real_sample_sd"][0] < 1.25, (tag, s["axes"])
            assert s["all"]["w1_real_sample"] < s["all"]["w1_other_party"], tag
        a, b = by["dem_heldout_base_party_mixed"], by["dem_heldout_sft_none_mixed"]
        assert abs(a["all"]["nll_tf"] - b["all"]["nll_tf"]) > 1e-3, "adapter should change the predictions"
        assert by["dem_heldout_sft_none_heldout"]["train_items"]["items"] == 0
        z = np.load(os.path.join(out, "dem_heldout_sft_none_mixed.npz"))
        assert z["sim"].shape == (6 * 3 * 16, 30) and np.isfinite(z["sim"]).sum() == 6 * 30 * 16, z["sim"].shape
        s = by["dem_heldout_base_party_mixed"]
        print("ok: driver. example summary (tiny random model):")
        print(json.dumps({k: s[k] for k in ("all", "corr_self", "corr_real_sample", "axes", "by_position", "repeat_rate", "mass_on_valid")}, indent=1)[:2500])


if __name__ == "__main__":
    test_metrics()
    test_equivalence_and_format()
    test_sampling()
    test_driver()
    print("ALL TESTS PASSED")
