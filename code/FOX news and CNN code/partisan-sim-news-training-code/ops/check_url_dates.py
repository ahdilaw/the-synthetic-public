"""Read-only check of the date field against the date in the article's URL, for sampled article sets.

    python3 check_url_dates.py 2019-08-31 data/news/cnn_A.jsonl data/news/fox_A.jsonl
"""
import collections
import datetime
import json
import re
import sys

cutoff = sys.argv[1]
pat = re.compile(r"/((?:19|20)\d\d)/(\d\d)/(\d\d)/")
for path in sys.argv[2:]:
    c = collections.Counter()
    worst = []
    for line in open(path, encoding="utf-8"):
        r = json.loads(line)
        c["articles"] += 1
        m = pat.search(r["url"] or "")
        if not m:
            c["no_date_in_url"] += 1
            continue
        try:
            u = datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            d = datetime.date.fromisoformat(r["date"])
        except ValueError:
            c["unreadable"] += 1
            continue
        diff = (u - d).days
        c["with_date_in_url"] += 1
        if abs(diff) <= 1:
            c["same_within_1_day"] += 1
        elif diff < 0:
            c["url_earlier_than_field"] += 1
            c["url_earlier_by_over_30_days"] += diff < -30
        else:
            c["url_later_than_field"] += 1
            c["url_later_by_over_30_days"] += diff > 30
            worst.append((diff, r["date"], r["url"]))
        if u.isoformat() > cutoff:
            c["url_date_after_cutoff"] += 1
    print(path.split("/")[-1], dict(c))
    for diff, d, url in sorted(worst, reverse=True)[:3]:
        print("   url later by", diff, "days:", d, url[:110])
