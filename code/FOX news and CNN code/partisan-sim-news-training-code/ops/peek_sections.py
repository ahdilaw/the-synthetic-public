"""Read-only look at one sampled article set: openings of a few articles per URL section, and size per section.

    python3 peek_sections.py data/news/fox_A.jsonl transcript,on-air,story
"""
import collections
import json
import re
import sys
from urllib.parse import urlparse


def section_of(url):
    parts = [p for p in urlparse(url or "").path.split("/") if p]
    parts = [p for p in parts if not re.fullmatch(r"\d{1,4}", p)]
    return parts[0].lower()[:30] if parts else "?"


path, want = sys.argv[1], sys.argv[2].split(",")
seen, ntok, ndoc, cap = (collections.Counter() for _ in range(4))
for line in open(path, encoding="utf-8"):
    r = json.loads(line)
    s = section_of(r["url"])
    ndoc[s] += 1
    ntok[s] += r["n_tokens"]
    cap[s] += r["n_tokens"] >= 3700
    if s in want and seen[s] < 3:
        seen[s] += 1
        print("==", s, r["date"], r["url"])
        print(r["text"][:420].replace("\n", " | "))
print("== section, articles, tokens, articles at the 3,700-token cut (12 largest by tokens)")
for s, t in ntok.most_common(12):
    print(s, ndoc[s], t, cap[s])
print("total", sum(ndoc.values()), sum(ntok.values()), sum(cap.values()))
