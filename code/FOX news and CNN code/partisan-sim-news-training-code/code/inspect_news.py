"""First look at the BIGNEWS files for the news group: fields, counts, dates, filters, token counts.

Reads the raw files only; writes <out_dir>/inspect_stats.json and prints the same numbers.

    python inspect_news.py --raw_dir $HOME/partisan-sim/data/raw/bignews --out_dir $HOME/partisan-sim/data/news
"""
import argparse
import collections
import json
import os
import random
import re
import time
from urllib.parse import urlparse

import news_data as nd


def section_of(url):
    try:
        parts = [p for p in urlparse(url or "").path.split("/") if p]
    except Exception:
        return "?"
    parts = [p for p in parts if not re.fullmatch(r"\d{1,4}", p)]
    return parts[0].lower()[:30] if parts else "?"


def quantiles(xs, qs=(0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99)):
    xs = sorted(xs)
    n = len(xs)
    return {str(q): xs[min(n - 1, int(q * n))] for q in qs} if n else {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw_dir", required=True)
    ap.add_argument("--out_dir", required=True)
    ap.add_argument("--outlets", default="cnn,fox")
    ap.add_argument("--model", default="allenai/Olmo-3-1025-7B")
    ap.add_argument("--cutoff", default="2019-08-31")
    ap.add_argument("--max_tokens", type=int, default=3700)
    ap.add_argument("--tokens_per_step", type=int, default=29600)
    ap.add_argument("--no_tokens", action="store_true", help="skip the tokenizer (for a local test)")
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    t0 = time.time()
    out = {"args": vars(args), "raw": {}, "eligible": {}}
    names = args.outlets.split(",")
    recs = {}
    for name in names:
        path = os.path.join(args.raw_dir, f"train_{name}.json")
        r = nd.load(path)
        recs[name] = r
        bodies = [nd.body_of(x) for x in r]
        words = [len(b.split()) for b in bodies]
        years = collections.Counter((nd.date_of(x) or "none")[:4] for x in r)
        raw = {
            "file_bytes": os.path.getsize(path),
            "records": len(r),
            "keys": dict(collections.Counter(k for x in r for k in x)),
            "text_types": dict(collections.Counter(type(x.get("text")).__name__ for x in r)),
            "sources": dict(collections.Counter(str(x.get("source")) for x in r)),
            "no_date": sum(1 for x in r if nd.date_of(x) is None),
            "no_title": sum(1 for x in r if not (isinstance(x.get("title"), str) and x["title"].strip())),
            "date_min": min((nd.date_of(x) for x in r if nd.date_of(x)), default=None),
            "date_max": max((nd.date_of(x) for x in r if nd.date_of(x)), default=None),
            "years": dict(sorted(years.items())),
            "words_total": sum(words),
            "words_mean": round(sum(words) / max(1, len(words)), 1),
            "words_quantiles": quantiles(words),
            "under_100_words": sum(1 for w in words if w < nd.MIN_WORDS),
            "wire_dateline": sum(1 for b in bodies if nd.is_wire(b)),
            "mentions_associated_press": sum(1 for b in bodies if "Associated Press" in b),
            "mentions_reuters": sum(1 for b in bodies if "Reuters" in b),
            "own_name_in_first_200": sum(1 for b in bodies if ("CNN" if name == "cnn" else "Fox News") in b[:200]),
            "own_name_anywhere": sum(1 for b in bodies if ("CNN" if name == "cnn" else "Fox News") in b),
            "mask_like_strings": sum(1 for b in bodies if re.search(r"\[MASK\]|<mask>|\[MEDIA\]|\[OUTLET\]", b)),
            "sections_top": collections.Counter(section_of(x.get("url")) for x in r).most_common(25),
        }
        out["raw"][name] = raw
        print(f"[{name}] loaded {len(r)} records in {time.time() - t0:.0f}s", flush=True)

    kept, fstats = nd.filter_outlets(recs)
    tok = None
    if not args.no_tokens:
        from transformers import AutoTokenizer
        tok = AutoTokenizer.from_pretrained(args.model)
    rng = random.Random(0)
    for name in names:
        r = recs[name]
        idx = kept[name]
        dates = [nd.date_of(r[i]) for i in idx]
        before = [d is not None and d <= args.cutoff for d in dates]
        el = dict(fstats[name])
        el["eligible_by_year"] = dict(sorted(collections.Counter((d or "none")[:4] for d in dates).items()))
        el["eligible_on_or_before_cutoff"] = sum(before)
        el["sections_top_eligible"] = collections.Counter(section_of(r[i].get("url")) for i in idx).most_common(15)
        if tok is not None:
            ntok, raw_tok, B = [], 0, 2000
            for s in range(0, len(idx), B):
                texts = [nd.document_of(r[i]) for i in idx[s:s + B]]
                for ids in tok(texts, add_special_tokens=False)["input_ids"]:
                    raw_tok += len(ids)
                    ntok.append(min(len(ids), args.max_tokens))
                if (s // B) % 25 == 0:
                    print(f"[{name}] tokenized {s + len(texts)}/{len(idx)} in {time.time() - t0:.0f}s", flush=True)
            words = sum(len(nd.document_of(r[i]).split()) for i in idx)
            by_year = collections.Counter()
            for d, n in zip(dates, ntok):
                by_year[(d or "none")[:4]] += n
            el.update({
                "tokens_total": sum(ntok),
                "tokens_untruncated": raw_tok,
                "tokens_mean": round(sum(ntok) / max(1, len(ntok)), 1),
                "tokens_quantiles": quantiles(ntok),
                "docs_over_max_tokens": sum(1 for n in ntok if n >= args.max_tokens),
                "tokens_per_word": round(raw_tok / max(1, words), 4),
                "tokens_on_or_before_cutoff": sum(n for n, b in zip(ntok, before) if b),
                "tokens_by_year": dict(sorted(by_year.items())),
            })
            mean = el["tokens_mean"]
            for steps in (384, 768):
                el[f"tokens_needed_{steps}_steps"] = int(steps * (args.tokens_per_step + mean / 2))
            el["heldout_500_tokens"] = int(500 * mean)
        out["eligible"][name] = el
        samples = []
        for i in rng.sample(idx, min(3, len(idx))):
            samples.append({"date": r[i].get("date"), "url": r[i].get("url"), "start": nd.document_of(r[i])[:500]})
        out["eligible"][name]["samples"] = samples

    out["seconds"] = round(time.time() - t0, 1)
    with open(os.path.join(args.out_dir, "inspect_stats.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))
    print("INSPECT_DONE")


if __name__ == "__main__":
    main()
