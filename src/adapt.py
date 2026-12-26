"""Adapt the general model to each team's fan language, then test on comments not used for tuning.

Every comment is judged against the film it was posted on. "3peat namde" is support on RCB's film
but another team's chant on KKR's, so each team has its own words for support, rivals and missing players.
"""
import json
import re
from pathlib import Path

import pandas as pd
from sklearn.metrics import cohen_kappa_score, confusion_matrix, f1_score

ROOT = Path(__file__).resolve().parents[1]
F = re.IGNORECASE
CRITIC = re.compile(r"slop|cringe|corny|boring|crap|worst|bakwas|\bpoor\b|waste|shitty|bekar|ghatiya|flop|disappoint|"
                    r"ruining|out of hand|unnecessary|\bmokka\b|overrated|pathetic|trash|garbage|\bcopy\b|copied", F)
TEAM_NAMES = {
    "RCB": r"rcb|kohli|virat|namde|3 ?-?peat|bengaluru",
    "Punjab Kings": r"punjab|panjab|pbks|\bkxip\b|hardik|pandya|sarpanch|shreyas|iyer|ਪੰਜਾਬ|पंजाब",
    "Rajasthan Royals": r"rajasthan|\brr\b|royals|halla ?bol|jaddu|jadeja|nahid|archer|parag|sooryavanshi|suryavanshi",
    "KKR": r"kkr|kolkata|knight|korbo|lorbo|stokes|rinku|narine|allen|\bgreen\b|করবো",
}
OWN = {team: re.compile(words, F) for team, words in TEAM_NAMES.items()}
RIVAL = {
    "RCB": re.compile(r"\b(csk|mi|kkr|pbks|srh|dc|gt|lsg|rr|psl|punjab|mumbai|rohit|hitman|dhoni|thala)\b", F),
    "Punjab Kings": re.compile(r"\b(rcb|csk|mi|kkr|srh|dc|gt|lsg|rr|rajasthan|mumbai|kohli|dhoni)\b|namde|3 ?-?peat", F),
    "Rajasthan Royals": re.compile(r"\b(rcb|csk|mi|kkr|srh|dc|gt|lsg|pbks|punjab|mumbai|kohli|dhoni)\b|namde|3 ?-?peat", F),
    "KKR": re.compile(r"\b(rcb|csk|mi|srh|dc|gt|gg|lsg|rr|pbks|punja?n?b|mumbai|kohli|dhoni|psl)\b|na(m|n)(de|the)|3 ?-?pea[td]", F),
}
MISSING = {
    "RCB": re.compile(r"miss|mess?ing|where|whear|kaha|bhuv|bhub|\bbhumi\b|nags|swapnil|bethell|\babd?\b", F),
    "Punjab Kings": re.compile(r"\bmissing\b|where|kaha\b|priti|preity", F),
    "Rajasthan Royals": re.compile(r"\bmissing\b|where|kaha\b|(no|nhi|nahi|without).{0,12}(jaiswal|jaisu)|j[ae]i?swal (nhi|nahi|ka)", F),
    "KKR": re.compile(r"\bmissing\b|where|kaha\b|forgot|pande?y", F),
}
TAUNT = {  # sarcasm aimed at the film's own team
    "Punjab Kings": re.compile(r"(for|get|getting).{0,12}(5th|10th|last)|last 3|harna|haarna|nahi jee?t|except.{0,12}trophy|"
                               r"every year|har ba+r|circus|miss ?use|loo?se\b", F),
}
LINEUP = re.compile(r"playing (11|xi)|\bcaptain\b.{0,8}(\?|kon|who)|impact (player|sub)|\b1\..*\b2\.", F | re.DOTALL)
ASKS_AI = re.compile(r"(is (it|this|that)|real|ye|kya|yeh).{0,25}\ba\.?i\b|\ba\.?i\b.{0,25}(real|\?|\bh(ai)?\b)", F)
HYPE = re.compile(r"goosebump|goat|\bking\b|cinema|aura|banger|peak|masterpiece|"
                  r"hollywood|bollywood|fire|crazy|insane|loading|"
                  r"doomsday|movie|epic|legend|gangster|\bog\b|love|best|super|amazing|wow", F)
OWN_HYPE = {
    "RCB": re.compile(r"3 ?-?p(eat|ith|rat)|namm?a?de|namm?ade|since 2008|\brcb\b|kohli|virat|hat ?trick|3rd|escn|"
                      r"ನಮ್ದೇ|ಬೆಂಕಿ|benki", F),
    "Punjab Kings": re.compile(r"oye|punjabb?i+ a+|ba?s+ ?j|jee?t(na|ega|enge)|winner|entry|sher|better than|sw?aa?d|\batt+|sira+|"
                               r"cook|supp?erb|avenger|\baag\b|best wishes|paka|[❤🔥🥵💯👑😎✅☠💀]", F),
    "Rajasthan Royals": re.compile(r"halla ?bol|admin|editor|editing|roast|troll|cook|coock|warne|"
                                   r"(psl|league|1:1\d).{0,12}[😂🤣😅😆💥☠💀]|🇧🇩|nahid rana.{0,4}[❤🔥]", F),
    "KKR": re.compile(r"korbo|lorbo|lo?a?rbo|jee?tbo|ami ?kkr|💜|করবো|জিতব|back in purple", F),
}
WORD = re.compile(r"[^\W\d_]", re.UNICODE)


def classify(text, p, team="RCB"):
    t = str(text)
    if not WORD.search(t):
        return "neutral" if re.fullmatch(r"[\s\d:.,?!😮]*", t) else "positive"
    own, own_hype = OWN[team].search(t), OWN_HYPE[team].search(t)
    if CRITIC.search(t) or (team in TAUNT and TAUNT[team].search(t)):
        return "negative"
    if MISSING[team].search(t) and p["positive"] < 0.8:
        return "neutral"
    if ASKS_AI.search(t) and p["positive"] < 0.8:
        return "neutral"
    if team != "RCB":
        if LINEUP.search(t):
            return "neutral"
        if RIVAL[team].search(t) and not own and not own_hype:  # support for another team, even when enthusiastic
            return "neutral"
    elif RIVAL[team].search(t) and not own and not (HYPE.search(t) or own_hype):
        return "neutral"
    if (HYPE.search(t) or own_hype) and p["negative"] < 0.85:
        return "positive"
    if p["negative"] > 0.7:
        return "negative"
    return "positive" if p["positive"] >= 0.45 else "neutral"


def report(df, col):
    return dict(n=len(df), accuracy=round((df.label == df[col]).mean(), 3),
                always_positive_accuracy=round((df.label == "positive").mean(), 3),
                macro_f1=round(f1_score(df.label, df[col], average="macro"), 3),
                kappa=round(cohen_kappa_score(df.label, df[col]), 3),
                confusion_pos_neu_neg=confusion_matrix(df.label, df[col],
                                                       labels=["positive", "neutral", "negative"]).tolist())


if __name__ == "__main__":
    s = pd.read_csv(ROOT / "private/sentiment.csv")[["text", "positive", "negative", "model"]].drop_duplicates("text")
    c = pd.read_csv(ROOT / "private/comments_raw.csv").dropna(subset=["text"]).merge(s, on="text")
    c["adapted"] = [classify(r.text, dict(positive=r.positive, negative=r.negative), r.team) for r in c.itertuples()]
    c[["team", "text", "likes", "model", "adapted"]].to_csv(ROOT / "private/sentiment_by_team.csv", index=False)
    scored = c.drop_duplicates(["team", "text"])[["team", "text", "model", "adapted"]]
    out = {}
    for name in ("tune", "test"):
        d = pd.read_csv(ROOT / f"private/labelled_{name}.csv").merge(scored, on=["team", "text"], how="left")
        out[name] = {team: dict(general_model=report(g, "model"), adapted=report(g, "adapted"))
                     for team, g in d.groupby("team")}
        if name == "tune":
            print(d[d.label != d.adapted][["team", "label", "adapted", "text"]].to_string(max_colwidth=70))
    (ROOT / "data/sentiment_validation.json").write_text(json.dumps(out, indent=1))
    for name, teams in out.items():
        for team, r in teams.items():
            print(name, team, r["general_model"]["accuracy"], r["adapted"]["accuracy"], r["adapted"]["macro_f1"],
                  r["adapted"]["always_positive_accuracy"], r["adapted"]["confusion_pos_neu_neg"])
    print(c.groupby("team").adapted.value_counts(normalize=True).unstack().round(3))
