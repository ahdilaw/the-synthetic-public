"""Shared text format for survey documents. Used by training and (later) by the A1R test,
so that training and testing tokenize prompts in exactly the same way.

One question looks like:
    Question: <question text>
    Answer on a scale from <lo> to <hi>: <number>
Questions are separated by a blank line. Each answer number is exactly one token.
"""
IDENTITY_TEMPLATES = [
    ("party", "Question: What is your political party affiliation?\nAnswer: {}"),
    ("age", "Question: What is your age group?\nAnswer: {}"),
    ("gender", "Question: What is your gender?\nAnswer: {}"),
    ("race", "Question: What is your race or ethnicity?\nAnswer: {}"),
    ("education", "Question: What is the highest level of education you have completed?\nAnswer: {}"),
]


def question_prompt(text, lo, hi):
    return f"Question: {text}\nAnswer on a scale from {lo} to {hi}: "


class SurveyFormatter:
    def __init__(self, tok):
        self.tok = tok
        self.enc = lambda s: tok.encode(s, add_special_tokens=False)
        self.sep = self.enc("\n\n")
        self.num = {}
        for n in range(101):
            ids = self.enc(str(n))
            if len(ids) != 1:
                raise ValueError(f"number {n} is not a single token: {ids}")
            self.num[n] = ids[0]
        self._prefix = {}

    def prefix(self, item):
        if item["id"] not in self._prefix:
            ids = self.enc(question_prompt(item["text"], item["lo"], item["hi"]))
            if self.tok.decode(ids[-1:]) != " ":
                raise ValueError(f"prompt for {item['id']} does not end in a single space token: {ids[-3:]}")
            self._prefix[item["id"]] = ids
        return self._prefix[item["id"]]

    def valid_ids(self, item):
        return [self.num[n] for n in range(item["lo"], item["hi"] + 1)]

    def identity(self, ident, fields=None):
        parts = [tpl.format(ident[k]) for k, tpl in IDENTITY_TEMPLATES if k in ident and (fields is None or k in fields)]
        return self.enc("\n\n".join(parts)) + self.sep if parts else []

    def build(self, items, answers, ident=None, max_tokens=None):
        """items: ordered list of item dicts; answers: {item id: number}.
        Returns token ids, the positions of the answer tokens, and the items at those positions."""
        ids = list(self.identity(ident)) if ident else []
        pos, used = [], []
        for it in items:
            if it["id"] not in answers:
                continue
            piece = self.prefix(it) + [self.num[answers[it["id"]]]] + self.sep
            if max_tokens and len(ids) + len(piece) > max_tokens:
                break
            ids += self.prefix(it)
            pos.append(len(ids))
            used.append(it)
            ids += [self.num[answers[it["id"]]]] + self.sep
        return ids, pos, used
