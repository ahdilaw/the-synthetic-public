"""Parse the ANES 2020 codebook text (pdftotext -layout) into a JSON of variables."""
import csv, json, re, sys

cb_path, csv_path, out_path = sys.argv[1:4]
with open(csv_path, newline="", encoding="utf-8-sig") as f:
    header = next(csv.reader(f))
names = set(header)
lines = open(cb_path, encoding="utf-8", errors="replace").read().split("\n")
# drop page headers / form feeds
clean = []
for ln in lines:
    ln = ln.replace("\f", "")
    if re.match(r"^\s*(PRE-? ?ELECTION|POST-? ?ELECTION|SAMPLE|ADMINISTRATIVE|RESTRICTED|WEIGHT|PRE-POST).*\s\d+\s*$", ln):
        continue
    clean.append(ln)
lines = clean
anchor = re.compile(r"^\s{0,3}(V\d{6}[A-Za-z0-9_]*)\b\s*(.*)$")
idx = [(i, m.group(1), m.group(2)) for i, ln in enumerate(lines) for m in [anchor.match(ln)] if m and m.group(1) in names]
MARK = ("Question", "Value Labels", "Universe", "Survey Question(s)", "Notes", "Note")
out = {}
for k, (i, name, rest) in enumerate(idx):
    # extend upward over label lines that precede the name line
    s = i
    while s > 0 and lines[s - 1].strip() and not lines[s - 1].lstrip().startswith("Survey Question") and len(lines[s - 1]) - len(lines[s - 1].lstrip()) >= 15:
        s -= 1
    e = idx[k + 1][0] if k + 1 < len(idx) else len(lines)
    # the next block may have label lines above its anchor; trim trailing after 'Survey Question(s)'
    block = lines[s:e]
    label, question, values, state = [], [], [], "label"
    for j, ln in enumerate(block):
        if s + j == i:
            content = rest.strip()
        else:
            left, content = ln[:21].strip(), ln[21:].strip()
            if left.startswith("Survey Question"):
                break
            if left and not any(left.startswith(m) for m in MARK):
                content = ln.strip()
        if not content:
            continue
        if re.match(r"^-?\d+\.\s", content):
            state = "values"
            values.append(content)
            continue
        if state == "values":
            if re.match(r"^(IF |ALL |FOR |R |RESPONDENT|\{|\[)", content) or content.isupper():
                state = "universe"
            else:
                values[-1] += " " + content
            continue
        if state == "universe":
            continue
        if state == "label" and (content.upper() == content):
            label.append(content)
        else:
            state = "question"
            question.append(content)
    out[name] = {"label": " ".join(label), "question": " ".join(question), "values": values}
json.dump(out, open(out_path, "w"), indent=0)
print(len(out), "of", len(header), "variables parsed")
