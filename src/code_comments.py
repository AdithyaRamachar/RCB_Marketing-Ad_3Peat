"""Multi-label coding of comments: what drew attention, and what, if anything, shows affinity.

Five fields per comment, following the study's coding frame. A comment can carry several labels
in a field, and many carry none, which is itself a finding. This is the machine pass; a hand-coded
sample in data/audit_sample.csv tests it.
"""
import re
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / "private"

PLAYERS = (r"virat|kohli|vk\b|hardik|pandya|salt|padikkal|devdutt|patidar|rajat|jitesh|krunal|bhuvi|bhuvn"
           r"|hazlewood|hazelwood|tim david|romario|shepherd|venky|venkatesh|iyer|shreyas|stokes|rinku|narine"
           r"|srk|shah rukh|khan|jadeja|jaddu|archer|shami|jaiswal|parag|sanju|smriti|mandhana|richa|shreyanka"
           r"|dinesh karthik|dk\b|abd|de villiers|gayle|chahal|boult|stoinis|arya|prabhsimran|nayar|rana|suryavanshi")

FRAME = {
    "motivation": {
        "celebrity": PLAYERS + r"|king|goat|captain|entry",
        "ai_curiosity": r"\bai\b|a\.i|artificial|ai-generated|generated|veo|sora|prompt|deepfake|cgi|vfx|animation|real or|is this real|not real|slop",
        "craft": r"edit|editor|admin|cinema|movie|film|trailer|hollywood|bollywood|netflix|direct|screenplay|bgm|graphic|quality|masterpiece|production|cooked|banger|blockbuster|oscar|theatre|theater|picture",
        "humour": r"😂|🤣|😆|😅|lol\b|lmao|rofl|haha|roast|meme|troll|funny|comedy|pheku|lollipop|lolipop",
        "fandom": r"\bwe\b|\bour\b|\bus\b|namma|ನಮ್ಮ|hamar|apna|apni|ami kkr|12th man|purple army|fan\b|fans\b|loyal|support|jersey|army",
        "chant": r"namde|namdhe|namde+|nam ?de|3 ?peat|3peat|three ?peat|ee sala|korbo lorbo|halla bol|play bold",
        "culture": r"kannada|bengaluru|bangalore|chinnaswamy|vidhana|punjab|punjabi|kolkata|bengali|eden|rajasthan|jaipur|city|ee sala|sala cup|halla bol|sarpanch|ಕ|বা",
    },
    "relationship": {
        "team_identity": (r"\bwe\b|\bour\b|\bus\b|namma|ನಮ್ಮ|hamar|apna|apni|amader|ami ?kkr|amikkr|12th man|purple army"
                          r"|our team|my team|rcbian|rcbians|sada punjab|punjabi ag|royal is always loyal|knight rider\b"
                          r"|i love (rcb|rr|kkr|pbks|punjab|rajasthan|royal|knight)|love you (rcb|rr|kkr|punjab|rajasthan)"
                          r"|(rcb|kkr|rr|punjab|rajasthan) forever|big fan of (rcb|rr|kkr|punjab|rajasthan)|supporting .{0,20}from \d+ years"),
        "player_attachment": PLAYERS,
        "creative_appreciation": r"edit|editor|admin|cinema|movie|film|trailer|quality|masterpiece|graphic|production|cooked|banger|direction|bgm|oscar",
    },
    "behaviour": {
        "appreciation": r"wow|nice|super|great|amazing|best|love|awesome|goosebump|fire|🔥|❤|😍|beautiful|peak|insane|banger|masterpiece",
        "discussion": r"\?|where is|why |who |when |compare|better than|vs\b|instead|should|think",
        "sharing_tagging": r"@[a-z0-9._]{3,}|share|sent this|showed this|tag\b",
        "advocacy": (r"must watch|everyone watch|watch this|check this out|best (video|edit|ad|trailer|one)|deserve|salute|respect|proud"
                     r"|don'?t compare|who is supporting|like karo|all the best|best wishes|believe in|trust"),
        "participation": (r"i would|i wish|please (do|make|post|bring)|next time|can we|suggest|idea|bring back|release|give us"
                          r"|want (a|to see|the)|we want|next part|should (make|do|bring)|chaiye|chayhe|banao"),
    },
    "memory": {
        "scene_recall": r"\d{1,2}:\d{2}|\d+\.\d+ ?sec|scene|moment|dialogue|entry|ending|last part|97\.3|9 car|9 team|bike|drone|sniper|phone (scene|call)|monster truck",
        "quote": r"i(’|')?ve been here|been here since|one of you|one of yours|late\s*\?|fasten your|korbo lorbo|ee sala|namde|history is about",
        "legacy": (r"2008|since 20\d\d|\d+ ?years|childhood|always|every season|first ever|retro|era\b|history"
                   r"|miss you|we all miss|thank you shane|gayle|de villiers|\babd\b|mr nags|nags\b|second virat|manish pandey"),
    },
}
TONE_NEG = r"\bnot good|bad\b|worst|flop|cringe|boring|hate|trash|slop|fake|shit|fail|overrated|haag|lollipop|lolipop|beizzat|lannat|🖕"
SPAM = r"follow (me|back|karo|kar do)|check my|dm\b|subscribe|donate|upi|withdrawal|99exch|id lo|vote\b|link in|https?://"


def code(text):
    t = (text or "").lower()
    row = {}
    for field, labels in FRAME.items():
        hit = [name for name, pat in labels.items() if re.search(pat, t, re.I)]
        row[field] = "|".join(hit)
        for name in labels:
            row[f"{field}:{name}"] = int(name in hit)
    row["spam"] = int(bool(re.search(SPAM, t, re.I)))
    row["negative_marker"] = int(bool(re.search(TONE_NEG, t, re.I)))
    words = len(re.findall(r"[a-z\u0900-\u0CFF]{2,}", t))
    row["words"] = words
    row["low_information"] = int(words < 3)
    # confidence: short or emoji-only comments carry little, long ones with several hits carry more
    hits = sum(v for k, v in row.items() if ":" in str(k) and isinstance(v, int))
    row["confidence"] = "low" if words < 3 or hits == 0 else ("high" if words >= 8 and hits >= 2 else "medium")
    return row


def run(df, source):
    coded = pd.DataFrame([code(t) for t in df.text.fillna("")])
    out = pd.concat([df.reset_index(drop=True), coded], axis=1)
    out["source"] = source
    return out


if __name__ == "__main__":
    yt = pd.read_csv(PRIVATE / "film_comments.csv")
    yt = run(yt, "youtube")
    yt.to_csv(PRIVATE / "coded_youtube.csv", index=False)
    igs = []
    for team, slug in [("RCB", "RCB"), ("Punjab Kings", "Punjab_Kings"),
                       ("Rajasthan Royals", "Rajasthan_Royals"), ("KKR", "KKR")]:
        p = PRIVATE / f"ig_{slug}.tsv"
        d = pd.read_csv(p, sep="\t", header=None, names=["likes", "text"], quoting=3, engine="python")
        d["team"] = team
        igs.append(run(d, "instagram"))
    ig = pd.concat(igs)
    ig.to_csv(PRIVATE / "coded_instagram.csv", index=False)
    print("youtube", len(yt), "instagram", len(ig))
    cols = [c for c in yt.columns if ":" in c]
    for name, d in (("YOUTUBE", yt), ("INSTAGRAM", ig)):
        print(f"\n== {name}: share of comments carrying each label (%)")
        g = d.groupby("team")[cols].mean().mul(100).round(1)
        print(g.T.to_string())
        print("spam", d.groupby("team").spam.mean().mul(100).round(1).to_dict())
        print("low information", d.groupby("team").low_information.mean().mul(100).round(1).to_dict())
