"""Self-answering survey simulation ("free-running" rollouts) and distribution metrics.

A simulated respondent answers the questions of a form one by one. Each answer is sampled
from the model's probabilities over the valid numbers and written back into the context
before the next question, so later answers depend on the model's own earlier answers.
(In training, and in the evaluation inside train_lora.py, the context holds a real person's answers.)

Token sequences are assembled from survey_format.SurveyFormatter pieces, exactly as in training:
    [identity block + sep] prefix(q1) a1 sep prefix(q2) a2 sep ...
All rows of one batch share the same form and have identity blocks of equal token length,
so no padding and no attention mask are needed.

Used by eval_selfanswer.py; the group-reward trainer will reuse rollout() and the metrics.
"""
import numpy as np
import torch


def identity_ids(fmt, ident, fields):
    """Token ids of the identity block (already ending with the separator); [] when fields is empty."""
    if not fields:
        return []
    sub = {k: ident[k] for k in fields if k in ident}
    return list(fmt.identity(sub)) if sub else []


def _autocast(device):
    return torch.autocast("cuda", dtype=torch.bfloat16, enabled=str(device).startswith("cuda"))


@torch.no_grad()
def rollout(backbone, head, fmt, form, ident_rows, device, gen):
    """Simulate len(ident_rows) respondents answering `form` (ordered list of item dicts).

    ident_rows: one identity token-id list per simulated respondent, all of equal length (may be empty).
    Returns values [B, K] (sampled answers), probs (list of K arrays [B, n_valid], renormalized over the
    valid answers) and mass [B, K] (probability on the valid answers before renormalizing).
    """
    B, K = len(ident_rows), len(form)
    assert len({len(r) for r in ident_rows}) == 1, "identity blocks in one batch must have equal token length"
    values = np.zeros((B, K), dtype=np.int64)
    mass = np.zeros((B, K), dtype=np.float32)
    probs, cache, prev = [], None, None
    for k, it in enumerate(form):
        pre = fmt.prefix(it)
        if k == 0:
            seg = [list(r) + pre for r in ident_rows]
        else:
            seg = [[prev[b]] + fmt.sep + pre for b in range(B)]
        x = torch.tensor(seg, device=device)
        with _autocast(device):
            out = backbone(input_ids=x, past_key_values=cache, use_cache=True)
            cache = out.past_key_values
            logits = head(out.last_hidden_state[:, -1]).float()
        p = torch.softmax(logits, dim=-1)[:, torch.tensor(fmt.valid_ids(it), device=device)]
        m = p.sum(-1, keepdim=True)
        p = p / m
        choice = torch.multinomial(p, 1, generator=gen).squeeze(1).cpu().numpy()
        values[:, k] = choice + it["lo"]
        mass[:, k] = m.squeeze(1).cpu().numpy()
        probs.append(p.cpu().numpy())
        prev = [fmt.num[int(v)] for v in values[:, k]]
    return {"values": values, "probs": probs, "mass": mass}


@torch.no_grad()
def teacher_forced(backbone, head, fmt, form, answers, ident_rows, device):
    """Probabilities of each answer when the context holds the given answers (one full pass, no cache).

    answers: int array [B, K]. Same return layout as rollout(), with values = answers.
    """
    B, K = len(ident_rows), len(form)
    assert len({len(r) for r in ident_rows}) == 1, "identity blocks in one batch must have equal token length"
    ids = [list(r) for r in ident_rows]
    pos = []
    for k, it in enumerate(form):
        pre = fmt.prefix(it)
        for b in range(B):
            ids[b] += pre
        pos.append(len(ids[0]) - 1)  # the output at this position predicts answer k
        for b in range(B):
            ids[b] += [fmt.num[int(answers[b][k])]] + fmt.sep
    x = torch.tensor(ids, device=device)
    with _autocast(device):
        h = backbone(input_ids=x, use_cache=False).last_hidden_state
        logits = head(h[:, torch.tensor(pos, device=device)]).float()
    full = torch.softmax(logits, dim=-1)
    probs, mass = [], np.zeros((B, K), dtype=np.float32)
    for k, it in enumerate(form):
        p = full[:, k, torch.tensor(fmt.valid_ids(it), device=device)]
        m = p.sum(-1, keepdim=True)
        probs.append((p / m).cpu().numpy())
        mass[:, k] = m.squeeze(1).cpu().numpy()
    return {"values": np.asarray(answers, dtype=np.int64), "probs": probs, "mass": mass, "tokens": len(ids[0])}


# ---------------------------------------------------------------- metrics (numpy only)

def histogram(values, lo, hi):
    return np.bincount(np.asarray(values, dtype=np.int64) - lo, minlength=hi - lo + 1).astype(np.float64)


def normalize(c):
    s = c.sum()
    return c / s if s > 0 else c


def w1(p, q):
    """Wasserstein-1 distance between two distributions over the same ordered answers, divided by the scale range."""
    return float(np.abs(np.cumsum(p - q))[:-1].sum() / (len(p) - 1))


def tv(p, q):
    return float(0.5 * np.abs(p - q).sum())


def moments(p, lo):
    x = np.arange(lo, lo + len(p))
    m = float((p * x).sum())
    return m, float(np.sqrt(max(float((p * (x - m) ** 2).sum()), 0.0)))


def entropy(p):
    """Row-wise entropy of an array of distributions [B, n], divided by log(n) (1 = uniform, 0 = one answer)."""
    q = np.clip(p, 1e-12, 1.0)
    return -(q * np.log(q)).sum(-1) / np.log(p.shape[-1])


def pairwise_corr(A):
    """Pairwise-complete Pearson correlations between the columns of A (NaN = missing). Returns (corr, n)."""
    M = ~np.isnan(A)
    X = np.where(M, A, 0.0)
    Mf = M.astype(np.float64)
    n = Mf.T @ Mf
    sx = X.T @ Mf            # sx[j, k]: sum of column j over the rows where j and k are both present
    sxx = (X * X).T @ Mf
    sxy = X.T @ X
    with np.errstate(divide="ignore", invalid="ignore"):
        mj, mk = sx / n, sx.T / n
        cov = sxy / n - mj * mk
        var = (sxx / n - mj ** 2) * (sxx.T / n - mk ** 2)
        corr = cov / np.sqrt(var)
    corr[(n < 3) | (var <= 1e-12) | ~np.isfinite(corr)] = np.nan
    return corr, n


def corr_compare(c_sim, n_sim, c_real, n_real, min_sim=30, min_real=100):
    """How well simulated item-pair correlations reproduce the real ones.

    slope: regression of simulated on real correlations (1 = same strength, < 1 = answers hang together less
    than in real people); unbiased under sampling noise in the simulated correlations.
    """
    iu = np.triu_indices_from(c_sim, k=1)
    enough = (n_sim[iu] >= min_sim) & (n_real[iu] >= min_real) & np.isfinite(c_real[iu])
    ok = enough & np.isfinite(c_sim[iu])
    res = {"pairs": int(ok.sum()), "undefined_share": float(1 - ok.sum() / max(1, enough.sum()))}
    if ok.sum() < 10:
        return res
    x, y, n = c_real[iu][ok], c_sim[iu][ok], n_sim[iu][ok]
    noise = float(np.mean((1 - y ** 2) ** 2 / (n - 1)))
    mse = float(np.mean((y - x) ** 2))
    res.update(slope=float(np.cov(x, y)[0, 1] / np.var(x, ddof=1)), pattern_r=float(np.corrcoef(x, y)[0, 1]),
               mean_abs_diff=float(np.mean(np.abs(y - x))), rms_diff_debiased=float(np.sqrt(max(mse - noise, 0.0))),
               mean_abs_real=float(np.mean(np.abs(x))), mean_abs_sim=float(np.mean(np.abs(y))))
    return res


def principal_axes(c_real, k=2):
    """Leading axes of the real correlation matrix: the main directions along which real respondents differ."""
    R = np.where(np.isfinite(c_real), c_real, 0.0)
    np.fill_diagonal(R, 1.0)
    w, v = np.linalg.eigh(R)
    order = np.argsort(w)[::-1][:k]
    return v[:, order].T, w[order], R


def axis_scores(A, mu, sd, axes, R):
    """Score of each row of A (NaN = item not asked) on each axis, scaled so that real respondents answering
    the same items have mean 0 and standard deviation 1."""
    out = np.full((A.shape[0], axes.shape[0]), np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        Z = (A - mu) / sd
    for i in range(A.shape[0]):
        S = np.isfinite(Z[i])
        if S.sum() < 5:
            continue
        RS = R[np.ix_(S, S)]
        for a in range(axes.shape[0]):
            v = axes[a, S]
            den = float(v @ RS @ v)
            if den > 1e-9:
                out[i, a] = float(v @ Z[i, S]) / np.sqrt(den)
    return out
