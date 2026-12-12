"""Build the reviewed ANES item list (items.json) from the parsed codebook.

Usage: python build_items.py codebook.json codebook.txt items.json
Each item: id (ANES variable), topic, text (question + scale labels), lo, hi, codes (raw code -> answer number).
"""
import json, re, sys

cb = json.load(open(sys.argv[1]))
raw = open(sys.argv[2], encoding="utf-8", errors="replace").read().replace("\f", "").split("\n")

# (variable, topic, stem variable or None)
S = [
 # ideology / role of government
 ("V201200","ideology_gov",None),("V201246","ideology_gov",None),("V202255x","ideology_gov","V202253"),("V202256","ideology_gov",None),
 # economy and welfare
 ("V201255","economy_welfare",None),("V201302x","economy_welfare","V201300"),("V201314x","economy_welfare","V201312"),
 ("V201320x","economy_welfare","V201318"),("V202259x","economy_welfare","V202257"),("V202325","economy_welfare",None),
 ("V202377","economy_welfare",None),("V201405x","economy_welfare","V201403"),("V202321","economy_welfare",None),
 ("V201305x","economy_welfare","V201303"),("V201317x","economy_welfare","V201315"),
 # health care
 ("V201252","health",None),("V202328x","health","V202326"),("V202380x","health","V202378"),("V202350x","health","V202348"),
 # environment
 ("V201262","environment",None),("V201323x","environment","V201321"),("V202336x","environment","V202334"),("V202333","environment",None),
 # immigration
 ("V201308x","immigration","V201306"),("V201417","immigration",None),("V201420x","immigration","V201418"),
 ("V201423x","immigration","V201421"),("V201426x","immigration","V201424"),("V202232","immigration",None),
 ("V202233","immigration",None),("V202236x","immigration","V202234"),("V202239x","immigration","V202237"),
 ("V202242x","immigration","V202240"),("V202245x","immigration","V202243"),
 # foreign policy and trade
 ("V201249","foreign_trade",None),("V201349x","foreign_trade","V201347"),("V201350","foreign_trade",None),
 ("V202231x","foreign_trade","V202229"),("V202361x","foreign_trade","V202359"),("V202364x","foreign_trade","V202362"),
 ("V202367x","foreign_trade","V202365"),("V202400","foreign_trade",None),("V202401","foreign_trade",None),
 ("V202402","foreign_trade",None),("V202403","foreign_trade",None),("V202404","foreign_trade",None),("V202405","foreign_trade",None),
 ("V202270","foreign_trade",None),("V202273x","foreign_trade","V202271"),
 # social and moral issues
 ("V201336","social_moral",None),("V201342x","social_moral","V201340"),("V201345x","social_moral","V201343"),
 ("V201408x","social_moral","V201406"),("V201411x","social_moral","V201409"),("V201414x","social_moral","V201412"),
 ("V202390x","social_moral","V202388"),("V202264","social_moral",None),("V202265","social_moral",None),("V202290x","social_moral","V202287"),
 # race, gender, equality
 ("V201258","race_gender_equality",None),("V202252x","race_gender_equality","V202249"),
 ("V202260","race_gender_equality",None),("V202261","race_gender_equality",None),("V202262","race_gender_equality",None),("V202263","race_gender_equality",None),
 ("V202300","race_gender_equality",None),("V202301","race_gender_equality",None),("V202302","race_gender_equality",None),("V202303","race_gender_equality",None),
 ("V202291","race_gender_equality",None),("V202292","race_gender_equality",None),("V201639","race_gender_equality",None),("V201640","race_gender_equality",None),
 ("V202373x","race_gender_equality","V202371"),("V202490x","race_gender_equality","V202488"),
 ("V202527","race_gender_equality",None),("V202528","race_gender_equality",None),("V202529","race_gender_equality",None),("V202530","race_gender_equality",None),
 ("V202531","race_gender_equality",None),("V202532","race_gender_equality",None),("V202533","race_gender_equality",None),("V202534","race_gender_equality",None),
 ("V202535","race_gender_equality",None),("V202536","race_gender_equality",None),
 ("V202220","race_gender_equality",None),("V202221","race_gender_equality",None),("V202222","race_gender_equality",None),("V202223","race_gender_equality",None),("V202224","race_gender_equality",None),
 # guns and crime
 ("V201311x","guns_crime","V201309"),("V202337","guns_crime",None),("V202341x","guns_crime","V202339"),
 ("V202344x","guns_crime","V202342"),("V202347x","guns_crime","V202345"),
 # trust and the political system
 ("V201233","system_trust",None),("V201236","system_trust",None),("V201237","system_trust",None),
 ("V202212","system_trust",None),("V202213","system_trust",None),("V202214","system_trust",None),("V202215","system_trust",None),
 ("V202304","system_trust",None),("V202305","system_trust",None),("V202311","system_trust",None),
 ("V201366","system_trust",None),("V201367","system_trust",None),("V201368","system_trust",None),("V201369","system_trust",None),("V202504","system_trust",None),
]
THERM = {  # variable -> topic
 "V201156":"therm_political","V201157":"therm_political","V202161":"therm_political","V202164":"therm_political",
 "V202167":"therm_political","V202165":"therm_political","V202179":"therm_political","V202180":"therm_political",
 "V202159":"therm_groups","V202160":"therm_groups","V202162":"therm_groups","V202163":"therm_groups","V202166":"therm_groups",
 "V202168":"therm_groups","V202169":"therm_groups","V202170":"therm_groups","V202171":"therm_groups","V202172":"therm_groups",
 "V202173":"therm_groups","V202175":"therm_groups","V202176":"therm_groups","V202177":"therm_groups","V202178":"therm_groups",
 "V202181":"therm_groups","V202182":"therm_groups","V202184":"therm_groups","V202185":"therm_groups",
 "V202477":"therm_groups","V202478":"therm_groups","V202479":"therm_groups","V202480":"therm_groups","V202481":"therm_groups","V202482":"therm_groups",
}
SCALE7 = {"V201200","V201246","V201249","V201252","V201255","V201258","V201262"}
RECODE = {  # reorder so that the numbers run along one dimension
 "V202325": {1:(1,"Favor"),3:(2,"Neither favor nor oppose"),2:(3,"Oppose")},
 "V202337": {1:(1,"More difficult"),3:(2,"Keep these rules about the same"),2:(3,"Easier")},
}
DROP = {"V201336":{5}}
FIX = [("Decreasaed","Decreased"),("stongly","strongly"),("greather","greater"),("governmenttrying","government trying"),
       ("incometaxes","income taxes"),("?Should","? Should"),("politicalleaders","political leaders"),("tooffer","to offer"),("tohelp","to help"),("tradeagreements","trade agreements"),("disagree,disagree","disagree, disagree"),("Neiter","Neither"),("’","'"),("‘","'"),("“",'"'),("”",'"'),("–","-")]

def clean(s):
    s = re.sub(r"\s*\d{2,3}\s{5,}CODEBOOK: VARIABLES.*$", "", s)
    s = re.sub(r"\s+\d{2,3}\s*$", "", s) if re.search(r"\s{3,}\d{2,3}\s*$", s) else s
    s = re.sub(r"\{[^}]*\}", "", s)
    for a, b in FIX:
        s = s.replace(a, b)
    return re.sub(r"\s+", " ", s).strip()

def qclean(q):
    q = clean(q)
    q = re.sub(r"^(What about [^?]*\? ?)", "", q)
    q = re.sub(r"^(Now for questions on different topics\. |Next, |What about your opinion - )", "", q)
    q = q.replace(" You can just tell me the number of the opinion you choose.", "").replace(" You can just tell me the number of your choice.", "")
    q = q.replace(", or haven't you thought much about this?", "?")
    return q[0].upper() + q[1:] if q else q

def intro(var):
    """7-point scales: the paragraph printed above the variable block."""
    pat = re.compile(r"^\s{0,3}" + var + r"\b")
    i = next(k for k, ln in enumerate(raw) if pat.match(ln))
    k = i - 1
    while k > 0 and (not raw[k].strip() or len(raw[k]) - len(raw[k].lstrip()) >= 15):
        k -= 1
    out = []
    while k > 0 and raw[k].strip() and 4 <= len(raw[k]) - len(raw[k].lstrip()) <= 12:
        out.append(raw[k].strip()); k -= 1
    return clean(" ".join(reversed(out)))

items, problems = [], []
for var, topic, stem in S:
    v = cb[var]
    vals = []
    for x in v["values"]:
        m = re.match(r"^(-?\d+)\.\s*(.*)$", x)
        code, lab = int(m.group(1)), clean(m.group(2))
        if code < 0 or code >= 90 or code in DROP.get(var, ()):
            continue
        vals.append((code, lab))
    q = qclean(cb[stem]["question"] if stem else v["question"])
    if var in SCALE7:
        lo_lab = re.sub(r"( \d\.)+$", "", vals[0][1]).strip()
        hi_lab = [l for c, l in vals if c == 7][0]
        codes = {c: c for c in range(1, 8)}
        it = intro(var)
        text = (it + " " if it else "") + f"{q} (1 = {lo_lab}, 7 = {hi_lab})"
        if var == "V201200":
            labs = [l for c, l in vals if 1 <= c <= 7]
            text = "We hear a lot of talk these days about liberals and conservatives. Where would you place yourself on this scale? (" + ", ".join(f"{c} = {l}" for c, l in zip(range(1, 8), labs)) + ")"
        lo, hi = 1, 7
    else:
        if var in RECODE:
            mp = RECODE[var]; codes = {c: n for c, (n, _) in mp.items()}
            labs = sorted((n, l) for c, (n, l) in mp.items())
        else:
            codes = {c: c for c, _ in vals}; labs = vals
        lo, hi = labs[0][0], labs[-1][0]
        if [n for n, _ in labs] != list(range(lo, hi + 1)) or any(not l for _, l in labs):
            problems.append((var, "codes/labels", labs))
        text = f"{q} (" + ", ".join(f"{n} = {l}" for n, l in labs) + ")"
    if not q:
        problems.append((var, "no question", ""))
    items.append({"id": var, "topic": topic, "text": text, "lo": lo, "hi": hi, "codes": {str(k): v2 for k, v2 in codes.items()}})

for var, topic in THERM.items():
    obj = clean(cb[var]["question"]).replace("How would you rate:", "").strip()
    if not obj:
        problems.append((var, "no thermometer object", cb[var]["label"]))
    text = (f"On a feeling thermometer from 0 to 100, how would you rate {obj}? "
            "(0 = very cold or unfavorable feeling, 50 = no feeling at all, 100 = very warm or favorable feeling)")
    items.append({"id": var, "topic": topic, "text": text, "lo": 0, "hi": 100, "codes": "0-100"})


# ---- manual corrections after reviewing every generated text ----
AGREE5 = "(1 = Agree strongly, 2 = Agree somewhat, 3 = Neither agree nor disagree, 4 = Disagree somewhat, 5 = Disagree strongly)"
DISC = {"V202527":"blacks","V202528":"Hispanics","V202529":"Asians","V202530":"whites","V202531":"Muslims","V202532":"Christians",
        "V202533":"gays and lesbians","V202534":"women","V202535":"men","V202536":"transgender people"}
OBJ = {"V202161":"liberals","V202164":"conservatives","V202165":"the U.S. Supreme Court","V202179":"socialists","V202180":"capitalists",
       "V202159":"Christian fundamentalists","V202160":"feminists","V202162":"labor unions","V202163":"big business","V202166":"gay men and lesbians",
       "V202171":"the police","V202172":"transgender people","V202173":"scientists","V202175":"journalists","V202176":"the North Atlantic Treaty Organization (NATO)",
       "V202177":"the United Nations (UN)","V202178":"the National Rifle Association (NRA)","V202181":"the Federal Bureau of Investigation (FBI)",
       "V202182":"the Immigration and Customs Enforcement (ICE) agency","V202184":"rural Americans","V202477":"Asian-Americans","V202478":"Asians",
       "V202479":"Hispanics","V202480":"blacks","V202481":"illegal immigrants","V202482":"whites"}
for it in items:
    v, t = it["id"], it["text"]
    if v in DISC:
        t = f"How much discrimination is there in the United States today against {DISC[v]}? (1 = A great deal, 2 = A lot, 3 = A moderate amount, 4 = A little, 5 = None at all)"
    if v in THERM:
        obj = OBJ.get(v) or re.search(r"rate (.*?)\? \(", t).group(1)
        t = (f"On a feeling thermometer from 0 to 100, how would you rate {obj}? "
             "(0 = very cold or unfavorable, 50 = neither warm nor cold, 100 = very warm or favorable)")
    if v == "V202255x":
        t = ("Which of the following statements comes closer to your view: the less government, the better; or there are more things that government should be doing? "
             "(1 = Strongly: the less government, the better, 2 = Somewhat strongly: the less government, the better, 3 = Not strongly: the less government, the better, "
             "4 = Not strongly: there are more things that government should be doing, 5 = Somewhat strongly: there are more things that government should be doing, "
             "6 = Strongly: there are more things that government should be doing)")
    if v == "V202252x":
        t = ("Some people say that because of past discrimination, blacks should be given preference in hiring and promotion. Others say that such preference in hiring and "
             "promotion of blacks is wrong because it gives blacks advantages they haven't earned. Are you for or against preferential hiring and promotion of blacks? "
             "(1 = Strongly for, 2 = Not strongly for, 3 = Not strongly against, 4 = Strongly against)")
    if v == "V202367x":
        t = t.replace("5 = Increased a lot)", "5 = Decreased a lot)")
    if v == "V201423x":
        t = t.replace("allowed to live and work in)", "allowed to live and work in US)")
    if v == "V202212":
        t = t.replace("For the following statements, please tell me how strongly you agree or disagree: ", "")
    if v == "V202213":
        t = "'" + t
    if v == "V202233":
        t = t.replace("Now I'd like to ask you about immigration in recent years. ", "")
    if v == "V202400":
        t = t.replace("We'll ask you the same question for several countries: ", "")
    if v == "V201366":
        t = ("How important is it to the United States maintaining a strong democracy that news organizations are free to criticize political leaders? "
             "(1 = Not important at all, 2 = A little important, 3 = Moderately important, 4 = Very important, 5 = Extremely important)")
    if v in ("V201367", "V201368", "V201369"):
        t = t.replace("How important is it that", "How important is it to the United States maintaining a strong democracy that")
    it["text"] = t
    assert "  " not in t and t[0] != " " and "CODEBOOK" not in t and "This variable" not in t, (v, t)

json.dump(items, open(sys.argv[3], "w"), indent=1, ensure_ascii=False)
print(len(items), "items;", len(problems), "problems")
for p in problems:
    print("PROBLEM", p)
