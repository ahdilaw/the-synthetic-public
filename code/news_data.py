"""Loading and filtering of the BIGNEWS per-outlet files for the news group (Method 3).

One record in train_<outlet>.json is
    {"date": "YYYY-MM-DD", "title": str, "url": str, "html": [...], "source": str, "text": [paragraph, ...]}

The filters are the ones fixed in the progress document before training:
  1. drop articles under 100 words;
  2. drop articles whose first 200 characters contain "(AP)" or "(Reuters)";
  3. within an outlet keep one article per identical opening
     (opening = first 300 characters, lower-cased, whitespace collapsed);
  4. drop from every outlet any article whose opening also occurs in another outlet.
"""
import json
import re

MIN_WORDS = 100
WIRE_MARKS = ("(AP)", "(Reuters)")
WIRE_WINDOW = 200
OPENING_CHARS = 300


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def body_of(rec):
    """Body text: the paragraphs joined by a blank line."""
    t = rec.get("text")
    if isinstance(t, list):
        return "\n\n".join(s.strip() for s in t if isinstance(s, str) and s.strip())
    return t.strip() if isinstance(t, str) else ""


def document_of(rec):
    """Text of one training document: title, blank line, body. The text is left as distributed."""
    title = rec.get("title")
    title = title.strip() if isinstance(title, str) else ""
    body = body_of(rec)
    return f"{title}\n\n{body}" if title else body


def opening_of(body):
    return re.sub(r"\s+", " ", body.lower()).strip()[:OPENING_CHARS]


def is_wire(body):
    head = body[:WIRE_WINDOW]
    return any(m in head for m in WIRE_MARKS)


def date_of(rec):
    d = rec.get("date")
    return d[:10] if isinstance(d, str) and re.match(r"^\d{4}-\d{2}-\d{2}", d) else None


def filter_outlets(recs_by_outlet):
    """Apply the fixed filters to {outlet: [records]}.

    Returns ({outlet: [indices kept, in file order]}, {outlet: counts removed at each step}).
    """
    stats, kept, openings = {}, {}, {}
    for name, recs in recs_by_outlet.items():
        c = {"records": len(recs), "short": 0, "wire": 0, "dup_within": 0, "dup_across": 0}
        seen, idx, ops = set(), [], []
        for i, r in enumerate(recs):
            b = body_of(r)
            if len(b.split()) < MIN_WORDS:
                c["short"] += 1
                continue
            if is_wire(b):
                c["wire"] += 1
                continue
            o = opening_of(b)
            if o in seen:
                c["dup_within"] += 1
                continue
            seen.add(o)
            idx.append(i)
            ops.append(o)
        kept[name], openings[name], stats[name] = idx, ops, c
    names = list(recs_by_outlet)
    sets = {n: set(openings[n]) for n in names}
    for n in names:
        other = set()
        for m in names:
            if m != n:
                other |= sets[m]
        keep = [i for i, o in zip(kept[n], openings[n]) if o not in other]
        stats[n]["dup_across"] = len(kept[n]) - len(keep)
        stats[n]["eligible"] = len(keep)
        kept[n] = keep
    return kept, stats
