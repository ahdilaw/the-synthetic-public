"""Turn the ANES 2020 CSV into per-respondent training records.

Usage:
    python prep_anes.py --csv anes_timeseries_2020_csv_20220210.csv --items items.json --out processed/

Writes: items.json (with a 'heldout' flag per question), {dem,rep}_{train,heldout}.jsonl, stats.json
Each record: {"id", "party7", "identity": {...}, "answers": {question id: number}}
"""
import argparse, collections, csv, json, os, random

SEED = 20261116
PARTY = {1: ("dem", "Strong Democrat"), 2: ("dem", "Not very strong Democrat"), 3: ("dem", "Independent, leaning Democrat"),
         5: ("rep", "Independent, leaning Republican"), 6: ("rep", "Not very strong Republican"), 7: ("rep", "Strong Republican")}
RACE = {1: "White, non-Hispanic", 2: "Black, non-Hispanic", 3: "Hispanic", 4: "Asian, non-Hispanic",
        5: "Other or multiple races, non-Hispanic", 6: "Other or multiple races, non-Hispanic"}
EDUC = {1: "No high school diploma", 2: "High school graduate", 3: "Some college", 4: "Bachelor's degree or higher", 5: "Bachelor's degree or higher"}
SEX = {1: "Male", 2: "Female"}


def age_group(a):
    if a < 18:
        return None
    return "18-29" if a <= 29 else "30-44" if a <= 44 else "45-59" if a <= 59 else "60 or older"


def to_int(s):
    try:
        return int(float(s))
    except (TypeError, ValueError):
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True)
    ap.add_argument("--items", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--heldout_people", type=float, default=0.20)
    ap.add_argument("--heldout_items", type=float, default=0.15)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    items = json.load(open(args.items, encoding="utf-8"))

    # held-out questions: ~15% inside every topic, fixed seed
    rng = random.Random(SEED)
    by_topic = collections.defaultdict(list)
    for it in items:
        by_topic[it["topic"]].append(it["id"])
    held = set()
    for topic in sorted(by_topic):
        ids = sorted(by_topic[topic])
        k = max(1, round(args.heldout_items * len(ids))) if len(ids) >= 4 else 0
        held.update(rng.sample(ids, k))
    for it in items:
        it["heldout"] = it["id"] in held

    people = {"dem": [], "rep": []}
    with open(args.csv, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            p = to_int(row["V201231x"])
            if p not in PARTY:
                continue
            group, party_label = PARTY[p]
            ident = {"party": party_label}
            a = to_int(row["V201507x"])
            if a is not None and a > 0 and age_group(a):
                ident["age"] = age_group(a)
            if to_int(row["V201600"]) in SEX:
                ident["gender"] = SEX[to_int(row["V201600"])]
            if to_int(row["V201549x"]) in RACE:
                ident["race"] = RACE[to_int(row["V201549x"])]
            if to_int(row["V201511x"]) in EDUC:
                ident["education"] = EDUC[to_int(row["V201511x"])]
            answers = {}
            for it in items:
                v = to_int(row[it["id"]])
                if v is None:
                    continue
                if it["codes"] == "0-100":
                    if 0 <= v <= 100:
                        answers[it["id"]] = v
                elif str(v) in it["codes"]:
                    answers[it["id"]] = it["codes"][str(v)]
            people[group].append({"id": row["V200001"], "party7": p, "identity": ident, "answers": answers})

    stats = {"seed": SEED, "n_items": len(items), "n_heldout_items": len(held), "heldout_items": sorted(held)}
    for group, rows in people.items():
        rows.sort(key=lambda r: r["id"])
        random.Random(SEED + (1 if group == "rep" else 0)).shuffle(rows)
        n_held = round(args.heldout_people * len(rows))
        parts = {"heldout": rows[:n_held], "train": rows[n_held:]}
        for name, part in parts.items():
            with open(os.path.join(args.out, f"{group}_{name}.jsonl"), "w", encoding="utf-8") as f:
                for r in part:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
            n_ans = [len(r["answers"]) for r in part]
            stats[f"{group}_{name}"] = {"people": len(part), "mean_answers": round(sum(n_ans) / len(n_ans), 1), "min_answers": min(n_ans)}
    json.dump(items, open(os.path.join(args.out, "items.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    json.dump(stats, open(os.path.join(args.out, "stats.json"), "w"), indent=1)
    print(json.dumps(stats, indent=1))


if __name__ == "__main__":
    main()
