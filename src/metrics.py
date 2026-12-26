"""Build every published table: scorecard, reach curve, themes, scenes, AI stance and team comparison."""
import json
import re
import warnings
from pathlib import Path

import pandas as pd

warnings.filterwarnings("ignore", message="This pattern is interpreted")
ROOT = Path(__file__).resolve().parents[1]
DATA, PRIV = ROOT / "data", ROOT / "private"
# YouTube views read from trendoday.com's public history of the RCB film (UTC, thousands).
TRACKER = {"2026-12-20T11:10": 869, "2026-12-20T13:10": 997, "2026-12-20T15:10": 1325, "2026-12-20T17:10": 1645,
           "2026-12-20T19:10": 2124, "2026-12-20T21:10": 2627, "2026-12-20T23:10": 2702, "2026-12-21T01:10": 2735,
           "2026-12-21T03:10": 2785, "2026-12-21T05:10": 2936, "2026-12-21T07:10": 3183, "2026-12-21T09:10": 3407,
           "2026-12-21T11:10": 3624, "2026-12-21T13:10": 3793, "2026-12-21T15:10": 3945, "2026-12-21T17:10": 4150}
# Each film has its own themes, because each fan base talks about different things. Only the first two are shared.
SHARED = {
    "Film-like quality": r"hollywood|bollywood|cinema|movie|\bfilm\b|netflix|oscar|theat(?:re|er)|marvel|trailer|doomsday",
    "Uses of AI": r"\ba\.?i\b|artificial",
}
THEMES = {"RCB": {
    "Third title (3peat, namde)": r"3 ?-?p(?:eat|ith|rat)|namm?a?de|nam ?de|ನಮ್ದ|ನಮ್ಮದ|hat ?trick|(?:3rd|third) (?:cup|title|trophy)",
    "Virat Kohli": r"kohli|virat|\bking\b|\bvk\b|cheeku|973|97\.3",
    "Missing Bhuvneshwar": r"bhuv|bhub|buvi|swing king|\bbhumi\b",
    "Emotion and goosebumps": r"goose ?b|\bcry|tears|emotion|🥹|🥺",
    "Loyalty since 2008": r"2008",
    "Women's team and WPL": r"\bwi?pl\b|\bwom[ae]n'?s?\b|smriti|smirti|mandhana|shreyanka|\bricha\b|\bperry\b",
    "Fans and the city": r"12th|\barmy\b|\bfans?\b|bengaluru|bangalore|banglore|this city",
}, "Punjab Kings": {
    "Hardik Pandya's entrance": r"hardik|harthik|hardhik|pand[iy]+a|\bhp\b|kung ?fu",
    "Captain Shreyas Iyer": r"shre?yas|\biyer\b|sarpanch|captain",
    "Aura and gangster style": r"aura|gangster",
    "Punjabi pride": r"punjabb?i|panjabi|\boye|ਪੰਜਾਬ|\bshers?\b|ਸ਼ੇਰ",
    "Hopes for a first title": r"troph|\bcup\b|jee?t|win(?:ner|ning)?\b|champion|🏆",
    "Other teams' chants and films": r"\brcb\b|namde|3 ?-?peat|\brr\b|rajasthan|\bkkr\b|\bcsk\b",
}, "Rajasthan Royals": {
    "The joke about the PSL": r"\bpsl\b|\bph?[ei]+[nck]*[ko]+u?\b|(?:super|salwar|premier) le?a|pakistan|1:1[5-9]",
    "Nahid Rana and Bangladesh": r"nahid|\brana\b|bangla|🇧🇩|বাংলা",
    "Admin and editing": r"admin|edit",
    "Missing Jaiswal": r"j[ae]i?swal|jaisu|yashasvi|oswaal",
    "Song and team slogan": r"halla ?bol|\bsong\b|music|illumi?nati",
    "Shane Warne tribute": r"warne|\bshane\b",
    "Hopes for a title": r"troph|\bcup\b|jee?t|champion|🏆",
}, "KKR": {
    "Ben Stokes and new signings": r"stoc?ks|stroks|\bben\b|allen|\bgreen\b",
    "RCB's chant and visiting RCB fans": r"\brcb\b|na[mn](?:de|the)|3 ?-?pea[td]",
    "Line-up and captaincy": r"playing (?:11|xi)|captain|impact|bowl(?:er|ing)|\b1\.",
    "Korbo lorbo and title hopes": r"korbo|lorbo|lo?a?rbo|jee?tbo|করবো|troph|\bcup\b|champion|🏆",
    "Rinku Singh": r"rinku",
    "Shah Rukh Khan": r"\bsrk\b|shah ?ruk|hakla|happy new year",
    "Rajasthan's and Punjab's films": r"\brr\b|rajasthan|punja|pbks",
}}
RIVAL_PRAISE = r"\b(?:as an?|i am an?|i'm an?|from an?) (?:hard ?core )?\(?(?:hardcore\) )?(?:csk|mi|kkr|srh|rr|pbks|dc|gt|lsg|mumbai|punjab)"


def has(s, pattern):
    return s.str.contains(pattern, flags=re.IGNORECASE, regex=True)


if __name__ == "__main__":
    films = pd.read_csv(DATA / "films.csv")
    base = pd.read_csv(DATA / "channel_baseline.csv")
    every = pd.read_csv(PRIV / "comments_raw.csv")
    every["published"] = pd.to_datetime(every.published)
    start = pd.to_datetime(films.set_index("team").published)
    every["hours"] = (every.published - every.team.map(start)).dt.total_seconds() / 3600
    c = every.dropna(subset=["text"])  # text analysis skips comments that hold no readable text
    rcb = c[c.team == "RCB"]

    f = films.drop(columns="description")
    f["days_live"] = ((pd.to_datetime(f.collected_at) - pd.to_datetime(f.published)).dt.total_seconds() / 86400).round(1)
    f["like_rate"] = f.likes / f.views * 100
    f["comment_rate"] = f.comments / f.views * 100
    f["engagement_rate"] = (f.likes + f.comments) / f.views * 100
    f["likes_per_comment"] = f.likes / f.comments
    f["views_per_subscriber"] = f.views / f.subscribers
    base["er"] = (base.likes + base.comments) / base.views * 100
    longer = base[base.seconds > 180].groupby("team").agg(baseline_videos=("views", "size"),
        baseline_median_views=("views", "median"), baseline_median_engagement=("er", "median")).reset_index()
    f = f.merge(longer, on="team")
    enough = f.baseline_videos >= 3  # Punjab has one comparable video, so it gets no typical rate
    f["typical_engagement"] = f.baseline_median_engagement.where(enough)
    f["engagement_lift"] = f.engagement_rate / f.typical_engagement
    f.round(3).to_csv(DATA / "scorecard.csv", index=False)

    tr = pd.Series({pd.Timestamp(k, tz="UTC"): v * 1000 for k, v in TRACKER.items()})
    age = (tr.index - start["RCB"]).total_seconds() / 3600
    pd.DataFrame(dict(hours=age.round(2), views=tr.values)).to_csv(DATA / "views_tracker.csv", index=False)
    pts = []
    for h in (1, 3, 12, 24, 36):
        v = None
        for (a, x), (b, y) in zip(list(zip(age, tr))[:-1], list(zip(age, tr))[1:]):
            if a <= h <= b:
                v = round(x + (y - x) * (h - a) / (b - a), -4)
        pts.append(dict(hours=h, est_views=v, **{t: int((every[every.team == t].hours <= h).sum()) for t in films.team}))
    pd.DataFrame(pts).to_csv(DATA / "reach_timepoints.csv", index=False)
    hourly = pd.DataFrame([dict(hour=h, team=t, share=round((every[every.team == t].hours <= h).mean() * 100, 1),
                                comments=int((every[every.team == t].hours <= h).sum()))
                           for t in films.team for h in range(0, 145, 2)])
    hourly.to_csv(DATA / "comment_curve.csv", index=False)

    rows = []
    for t, g in c.groupby("team"):
        for name, p in {**THEMES[t], **SHARED}.items():
            m = g[has(g.text, p)]
            rows.append(dict(theme=name, team=t, comments=len(m), share=round(len(m) / len(g) * 100, 1),
                             like_share=round(m.likes.sum() / g.likes.sum() * 100, 1)))
    themes = pd.DataFrame(rows)
    themes.to_csv(DATA / "themes.csv", index=False)

    scenes = []
    for text, likes in zip(rcb.text, rcb.likes):
        for mm, ss in re.findall(r"(?<!\d)(\d{1,2}):([0-5]\d)(?!\d)", text):
            s = int(mm) * 60 + int(ss)
            if s <= 691:
                scenes.append(s // 30 * 30)
    sc = pd.Series(scenes).value_counts().reindex(range(0, 691, 30), fill_value=0)
    pd.DataFrame(dict(second=sc.index, time=[f"{s // 60}:{s % 60:02d}" for s in sc.index],
                      mentions=sc.values)).to_csv(DATA / "scene_mentions.csv", index=False)

    ig = pd.read_csv(DATA / "instagram.csv")  # read by hand from the public posts; Instagram rounds large counts
    ig["engagement_rate"] = (ig.likes + ig.comments) / ig.views * 100
    ig["share_rate"] = ig.shares / ig.views * 100
    ig["views_per_follower"] = ig.views / ig.followers
    ig.round(2).to_csv(DATA / "instagram_scorecard.csv", index=False)

    r0 = f[f.team == "RCB"].iloc[0]
    i0 = ig[ig.team == "RCB"].iloc[0]
    x = dict(platform="X", views=2007660, likes=15606, comments=426, reposts=4056, shares=None)  # read by hand
    pd.DataFrame([dict(platform="Instagram", **i0[["views", "likes", "comments", "reposts", "shares"]]),
                  dict(platform="YouTube", views=r0.views, likes=r0.likes, comments=r0.comments), x]).to_csv(
        DATA / "platforms.csv", index=False)

    lab = pd.read_csv(DATA / "labels.csv")
    ai = lab[lab["sample"] == "ai_stance"].label.value_counts().reindex(
        ["praise", "criticism", "asks_if_real", "neutral_remark"])
    pd.DataFrame(dict(stance=ai.index, comments=ai.values, share=(ai.values / ai.sum() * 100).round(1))).to_csv(
        DATA / "ai_stance.csv", index=False)

    s = pd.read_csv(PRIV / "sentiment_by_team.csv")
    lab = lab[lab["sample"].isin(["tune", "test"])]
    r = s[s.team == "RCB"]
    sent = []
    for t in films.team:  # each film is judged by its own comments
        sample, scored = lab[lab.team == t], s[s.team == t]
        for k in ("positive", "neutral", "negative"):
            sent.append(dict(team=t, sentiment=k, labelled_comments=len(sample),
                             labelled_share=round((sample.label == k).mean() * 100, 1),
                             model_comments=len(scored), model_share=round((scored.adapted == k).mean() * 100, 1)))
    pd.DataFrame(sent).to_csv(DATA / "sentiment.csv", index=False)
    slogans = {"3peat": r"3 ?-?p(?:eat|ith|rat)", "ee sala cup": r"\b(?:ee|e|i) ?sala? ?(?!n[uo])|ಈ ಸಲ ಕಪ್",
               "salanu (this time too)": r"sala ?a?nu|ಸಲ ?ಾ?ನೂ"}
    own_top5 = {t: round(float(g.likes.nlargest(5).sum() / g.likes.sum() * 100), 1) for t, g in c.groupby("team")}
    extra = dict(top5_like_share_by_team=own_top5,
                 collected=len(every), rcb_collected=int((every.team == "RCB").sum()), rcb_with_text=len(rcb),
                 with_text=len(c), slogans={k: int(has(rcb.text, p).sum()) for k, p in slogans.items()}, rcb_comment_likes=int(rcb.likes.sum()),
                 rival_fan_comments=int(has(rcb.text, RIVAL_PRAISE).sum()),
                 rival_fan_positive=float((r[has(r.text, RIVAL_PRAISE)].adapted == "positive").mean().round(3)),
                 top5_like_share=round(float(rcb.likes.nlargest(5).sum() / rcb.likes.sum() * 100), 1),
                 kannada_script=int(rcb.text.str.contains(r"[\u0C80-\u0CFF]").sum()),
                 scene_mentions=len(scenes), scene_9_to_10=int(sum(540 <= x < 600 for x in scenes)))
    (DATA / "summary.json").write_text(json.dumps(extra, indent=1))
    print(f.round(2).T.to_string(), pd.DataFrame(pts).to_string(), themes.to_string(), pd.DataFrame(sent).to_string(), sc.to_string(), extra, sep="\n\n")
