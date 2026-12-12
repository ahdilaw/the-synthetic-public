"""Draw the article sets for the news group (Method 3) from the BIGNEWS per-outlet files.

For each outlet, without overlap: a held-out set, training set A (written in training order) and a
reserve set B. The anchor outlet (the smaller one) is sampled uniformly at random. The other outlet
is sampled to match the anchor's distribution over calendar years: the same number of held-out
articles per year, and the same share of tokens per year in sets A and B. Where the other outlet has
too little text of a year, the rest is taken from the nearest years; each such case is listed under notes.

Set A holds exactly the articles that --steps optimizer steps consume, where a step ends as soon as
at least --tokens_per_step tokens have been processed (the rule train_news.py applies).

    python prep_news.py --raw_dir data/raw/bignews --out_dir data/news --steps 768 --cutoff 2019-08-31
"""
import argparse
import collections
import hashlib
import json
import os
import random
import re
import time
from urllib.parse import urlparse

import news_data as nd


def year_of(date):
    return date[:4] if date else "none"


def section_of(url):
    """First path part of the URL that is not a number (the site's section, e.g. politics, opinion)."""
    try:
        parts = [p for p in urlparse(url or "").path.split("/") if p]
    except Exception:
        return "?"
    parts = [p for p in parts if not re.fullmatch(r"\d{1,4}", p)]
    return parts[0].lower()[:30] if parts else "?"


def nearest_years(y, years):
    """The calendar years in `years`, nearest to year y first (the earlier year first on a tie)."""
    ys = [z for z in years if z.isdigit()]
    if not y.isdigit():
        return sorted(ys)
    return sorted(ys, key=lambda z: (abs(int(z) - int(y)), int(z)))


def take_steps(order, ntok, steps, tokens_per_step):
    """Walk `order`; return (articles consumed by full steps, number of steps completed).

    A step ends as soon as at least tokens_per_step tokens have been processed. Articles of an
    unfinished last step are left out.
    """
    used, cur, acc, done = [], [], 0, 0
    for i in order:
        if done >= steps:
            break
        cur.append(i)
        acc += ntok[i]
        if acc >= tokens_per_step:
            used += cur
            cur, acc = [], 0
            done += 1
    return used, done


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 24), b""):
            h.update(block)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw_dir", required=True)
    ap.add_argument("--out_dir", required=True)
    ap.add_argument("--anchor", default="cnn", help="outlet sampled uniformly (the smaller one)")
    ap.add_argument("--other", default="fox", help="outlet sampled to match the anchor's years")
    ap.add_argument("--steps", type=int, default=768)
    ap.add_argument("--tokens_per_step", type=int, default=29600)
    ap.add_argument("--heldout", type=int, default=500)
    ap.add_argument("--cutoff", default="", help="use only articles dated on or before this day; empty = all dates")
    ap.add_argument("--max_tokens", type=int, default=3700)
    ap.add_argument("--margin", type=float, default=0.05, help="extra tokens drawn per year for the other outlet")
    ap.add_argument("--seed", type=int, default=20261209)
    ap.add_argument("--model", default="allenai/Olmo-3-1025-7B")
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    t0 = time.time()
    names = [args.anchor, args.other]
    paths = {n: os.path.join(args.raw_dir, f"train_{n}.json") for n in names}
    recs = {n: nd.load(paths[n]) for n in names}
    kept, fstats = nd.filter_outlets(recs)
    stats = {"args": vars(args), "filters": fstats, "raw_sha256": {n: sha256_of(paths[n]) for n in names}, "sets": {}}

    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(args.model)
    elig, ntok, date, text, r_url = {}, {}, {}, {}, {}
    for n in names:
        idx = kept[n]
        if args.cutoff:
            idx = [i for i in idx if nd.date_of(recs[n][i]) is not None and nd.date_of(recs[n][i]) <= args.cutoff]
        elig[n] = idx
        date[n] = {i: nd.date_of(recs[n][i]) for i in idx}
        text[n] = {i: nd.document_of(recs[n][i]) for i in idx}
        ntok[n] = {}
        B = 2000
        for s in range(0, len(idx), B):
            part = idx[s:s + B]
            for i, ids in zip(part, tok([text[n][i] for i in part], add_special_tokens=False)["input_ids"]):
                ntok[n][i] = min(len(ids), args.max_tokens)
        stats["filters"][n]["eligible_after_cutoff"] = len(idx)
        stats["filters"][n]["eligible_tokens"] = sum(ntok[n].values())
        r_url[n] = {i: recs[n][i].get("url") for i in idx}
        sect = collections.Counter()
        for i in idx:
            sect[section_of(r_url[n][i])] += ntok[n][i]
        stats["filters"][n]["eligible_tokens_by_section_top"] = sect.most_common(12)
        print(f"[{n}] eligible {len(idx)} articles, {sum(ntok[n].values())} tokens, {time.time() - t0:.0f}s", flush=True)

    # anchor outlet: uniform at random, in this order: held-out, A, B
    a = args.anchor
    order = list(elig[a])
    random.Random(f"{args.seed}-{a}").shuffle(order)
    sets = {a: {}, args.other: {}}
    sets[a]["heldout"] = order[:args.heldout]
    rest = order[args.heldout:]
    used_a, steps_a = take_steps(rest, ntok[a], args.steps, args.tokens_per_step)
    sets[a]["A"] = used_a
    rest = rest[len(used_a):]
    used_b, steps_b = take_steps(rest, ntok[a], args.steps, args.tokens_per_step)
    sets[a]["B"] = used_b
    done = {a: {"A": steps_a, "B": steps_b}}

    # other outlet: match the anchor's years
    o = args.other
    by_year = collections.defaultdict(list)
    for i in elig[o]:
        by_year[year_of(date[o][i])].append(i)
    for y in by_year:
        random.Random(f"{args.seed}-{o}-{y}").shuffle(by_year[y])
    pos = collections.Counter()  # how many articles of each year are already taken
    notes = []

    def take_nearest(y, need, size):
        """Take articles of the other outlet from the years nearest to y until their sizes add up to `need`."""
        got, total = [], 0
        for z in nearest_years(y, by_year):
            pool = by_year[z]
            while total < need and pos[z] < len(pool):
                i = pool[pos[z]]
                pos[z] += 1
                got.append(i)
                total += size(i)
            if total >= need:
                break
        return got, total

    held_years = collections.Counter(year_of(date[a][i]) for i in sets[a]["heldout"])
    held = []
    for y, c in sorted(held_years.items()):
        got = by_year.get(y, [])[pos[y]:pos[y] + c]
        pos[y] += len(got)
        if len(got) < c:
            extra, n_extra = take_nearest(y, c - len(got), lambda i: 1)
            notes.append(f"heldout: year {y} has {len(got)} of {c} articles in {o}; {n_extra} taken from the nearest years")
            got = got + extra
        held += got
    sets[o]["heldout"] = held
    done[o] = {}

    for name in ("A", "B"):
        target = collections.Counter()
        for i in sets[a][name]:
            target[year_of(date[a][i])] += ntok[a][i]
        picked = []
        for y, t in sorted(target.items()):
            want, got = t * (1 + args.margin), 0
            pool = by_year.get(y, [])
            while got < want and pos[y] < len(pool):
                i = pool[pos[y]]
                pos[y] += 1
                picked.append(i)
                got += ntok[o][i]
            if got < want:
                extra, n_extra = take_nearest(y, want - got, lambda i: ntok[o][i])
                picked += extra
                notes.append(f"{name}: year {y} has {int(got)} of {int(want)} tokens in {o}; {n_extra} taken from the nearest years")
        random.Random(f"{args.seed}-{o}-{name}").shuffle(picked)
        used, steps_done = take_steps(picked, ntok[o], done[a][name], args.tokens_per_step)
        sets[o][name] = used
        done[o][name] = steps_done
        if steps_done < done[a][name]:
            notes.append(f"{name}: {o} fills only {steps_done} of {done[a][name]} steps")

    for n in names:
        for name in ("heldout", "A", "B"):
            ids = sets[n][name]
            with open(os.path.join(args.out_dir, f"{n}_{name}.jsonl"), "w", encoding="utf-8") as f:
                for i in ids:
                    r = recs[n][i]
                    f.write(json.dumps({"id": f"{n}-{i}", "date": date[n][i], "url": r.get("url"), "n_tokens": ntok[n][i],
                                        "text": text[n][i]}, ensure_ascii=False) + "\n")
            years, toks, sect = collections.Counter(), collections.Counter(), collections.Counter()
            for i in ids:
                years[year_of(date[n][i])] += 1
                toks[year_of(date[n][i])] += ntok[n][i]
                sect[section_of(r_url[n][i])] += ntok[n][i]
            stats["sets"][f"{n}_{name}"] = {
                "articles": len(ids), "tokens": sum(ntok[n][i] for i in ids), "steps": done[n].get(name),
                "date_min": min((date[n][i] for i in ids if date[n][i]), default=None),
                "date_max": max((date[n][i] for i in ids if date[n][i]), default=None),
                "docs_at_max_tokens": sum(1 for i in ids if ntok[n][i] >= args.max_tokens),
                "articles_by_year": dict(sorted(years.items())), "tokens_by_year": dict(sorted(toks.items())),
                "tokens_by_section_top": sect.most_common(12)}
        overlap = set(sets[n]["heldout"]) & set(sets[n]["A"]) | set(sets[n]["A"]) & set(sets[n]["B"]) | set(sets[n]["heldout"]) & set(sets[n]["B"])
        assert not overlap, f"sets of {n} overlap"
    stats["notes"] = notes
    stats["seconds"] = round(time.time() - t0, 1)
    with open(os.path.join(args.out_dir, "prep_stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=1)
    print(json.dumps(stats, indent=1))
    print("PREP_DONE")


if __name__ == "__main__":
    main()
