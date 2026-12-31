"""Did anyone pick up the call to action?

For each film we take the words the team itself promoted (video title, description, tags and the
Instagram caption) and ask three things of the public comment record:

  baseline   how often the phrase already appeared on that channel in the six months before the film
  uptake     how many of the film's commenters used it, split into known fans and first-time commenters
  carry      how often it appeared on the channel's other videos in the 11 days after the film

A phrase with a baseline is a standing slogan, not something the film created. Only the gap between
baseline and carry can be read as the campaign moving language, and even then only as association.
"""
from pathlib import Path
import datetime as dt
import re
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / "private"
WINDOW = 11

TEAMS = {
    "RCB": ("2026-12-20T03:53:21Z", "rcb"),
    "Punjab Kings": ("2026-12-17T15:36:04Z", "Punjab_Kings"),
    "Rajasthan Royals": ("2026-12-17T10:16:56Z", "Rajasthan_Royals"),
    "KKR": ("2026-12-17T05:02:08Z", "KKR"),
}

# term -> (team, kind, regex, promoted). kind: campaign = introduced or led with by this film,
# standing = the club's existing slogan, chant = fan-owned language the club did not promote here.
# promoted = the club put these words in front of viewers, in the title, description or caption.
TERMS = [
    ("Mission 3PEAT", "RCB", "campaign", r"(mission\s*3\s*peat|3\s*-?\s*peat|three\s*-?\s*peat|threepeat)", True),
    ("12th Man Army", "RCB", "campaign", r"12\s*th\s*man(\s*army)?", True),
    ("Ee Sala Cup Namde", "RCB", "chant", r"(ee\s*sala|esala|e\s*sala)\s*cup\s*nam", False),
    ("3PEAT Namde (fusion)", "RCB", "fusion",
     r"(?:3\s*-?peat|threepeat|three\s*peat)[^a-z]{0,12}namde|namde[^a-z]{0,12}(?:3\s*-?peat|threepeat)", False),
    ("Greatness has many names", "Punjab Kings", "campaign", r"greatness\s+has\s+many\s+names", True),
    ("Punjab calls them Kings", "Punjab Kings", "campaign", r"calls?\s+them\s+kings", True),
    ("Sadda Punjab", "Punjab Kings", "standing", r"sadda\s*punjab", False),
    ("Halla Bol", "Rajasthan Royals", "standing", r"halla\s*bol", True),
    ("Royals Family", "Rajasthan Royals", "standing", r"royals\s*family", True),
    ("Kolkata's Most Wanted", "KKR", "campaign", r"(kolkata'?s?\s*most\s*wanted|most\s*wanted)", True),
    ("Ami KKR", "KKR", "standing", r"ami\s*kkr", True),
]


def hits(series, rx):
    return series.str.lower().str.contains(rx, regex=True, na=False)


film_all = pd.read_csv(PRIVATE / "film_comments.csv").fillna({"text": "", "commenter": ""})
rows, cohort_rows = [], []

for name, team, kind, rx, promoted in TERMS:
    date, slug = TEAMS[team]
    released = dt.datetime.fromisoformat(date)
    end = (released + dt.timedelta(days=WINDOW)).isoformat().replace("+00:00", "Z")
    pre = pd.read_csv(PRIVATE / f"{slug}_pre_comments.csv").fillna({"text": "", "commenter": ""})
    post = pd.read_csv(PRIVATE / f"{slug}_post_comments.csv").fillna({"text": "", "commenter": ""})
    pre = pre[pre.published < date]
    post = post[post.published < end]
    film = film_all[film_all.team == team]

    before_ids = set(pre.commenter) - {""}
    back_ids = set(post.commenter) - {""}

    f_hit = film[hits(film.text, rx)]
    users = set(f_hit.commenter) - {""}
    known_users = users & before_ids
    unseen_users = users - before_ids
    non_users = (set(film.commenter) - {""}) - users

    rows.append(dict(
        term=name, team=team, kind=kind, promoted=promoted,
        baseline_rate=round(100 * hits(pre.text, rx).mean(), 3),
        film_rate=round(100 * hits(film.text, rx).mean(), 3),
        carry_rate=round(100 * hits(post.text, rx).mean(), 3),
        film_comments=int(hits(film.text, rx).sum()),
        users=len(users),
        known_users=len(known_users),
        unseen_users=len(unseen_users),
        unseen_share=round(100 * len(unseen_users) / max(len(users), 1), 1),
        user_return_rate=round(100 * len(users & back_ids) / max(len(users), 1), 2),
        other_return_rate=round(100 * len(non_users & back_ids) / max(len(non_users), 1), 2),
    ))

# Any campaign phrase at all, per team: the honest team-level number.
for team, (date, slug) in TEAMS.items():
    rxs = [rx for _, t, k, rx, pr in TERMS if t == team and pr]
    if not rxs:
        continue
    rx = "(" + "|".join(rxs) + ")"
    released = dt.datetime.fromisoformat(date)
    end = (released + dt.timedelta(days=WINDOW)).isoformat().replace("+00:00", "Z")
    pre = pd.read_csv(PRIVATE / f"{slug}_pre_comments.csv").fillna({"text": "", "commenter": ""})
    post = pd.read_csv(PRIVATE / f"{slug}_post_comments.csv").fillna({"text": "", "commenter": ""})
    pre, post = pre[pre.published < date], post[post.published < end]
    film = film_all[film_all.team == team]
    before_ids, back_ids = set(pre.commenter) - {""}, set(post.commenter) - {""}
    users = set(film[hits(film.text, rx)].commenter) - {""}
    non_users = (set(film.commenter) - {""}) - users
    new_words = any(k == "campaign" for _, t, k, _, pr in TERMS if t == team and pr)
    cohort_rows.append(dict(
        team=team, new_words=new_words, people=len(set(film.commenter) - {""}), users=len(users),
        uptake=round(100 * len(users) / max(len(set(film.commenter) - {''}), 1), 2),
        known_users=len(users & before_ids), unseen_users=len(users - before_ids),
        unseen_share=round(100 * len(users - before_ids) / max(len(users), 1), 1),
        known_adopt_rate=round(100 * len(users & before_ids) / max(len((set(film.commenter) - {''}) & before_ids), 1), 2),
        unseen_adopt_rate=round(100 * len(users - before_ids) / max(len((set(film.commenter) - {''}) - before_ids), 1), 2),
        user_return_rate=round(100 * len(users & back_ids) / max(len(users), 1), 2),
        other_return_rate=round(100 * len(non_users & back_ids) / max(len(non_users), 1), 2),
        baseline_rate=round(100 * hits(pre.text, rx).mean(), 3),
        carry_rate=round(100 * hits(post.text, rx).mean(), 3),
    ))

# Weekly rate of each team's campaign language in its own channel's comments.
tl = []
for team, (date, slug) in TEAMS.items():
    rxs = [rx for _, t, k, rx, pr in TERMS if t == team and pr]
    if not rxs:
        continue
    rx = "(" + "|".join(rxs) + ")"
    pre = pd.read_csv(PRIVATE / f"{slug}_pre_comments.csv").fillna({"text": ""})
    post = pd.read_csv(PRIVATE / f"{slug}_post_comments.csv").fillna({"text": ""})
    released = dt.datetime.fromisoformat(date)
    end = (released + dt.timedelta(days=WINDOW)).isoformat().replace("+00:00", "Z")
    a = pd.concat([pre[pre.published < date], post[post.published < end]])
    a = a.assign(hit=hits(a.text, rx), d=pd.to_datetime(a.published).dt.tz_convert(None))
    a = a[a.d >= "2026-10-01"]
    w = a.assign(week=a.d.dt.to_period("W").dt.start_time.dt.date.astype(str)).groupby("week").agg(
        comments=("hit", "size"), mentions=("hit", "sum"))
    w = w[w.comments >= 30]  # a week with a handful of comments is noise, not a reading
    w["rate"] = (100 * w.mentions / w.comments).round(2)
    w["after_film"] = [d >= released.date().isoformat() for d in w.index]
    tl += [dict(team=team, week=i, **r) for i, r in w.reset_index(drop=False).set_index("week").iterrows()]
pd.DataFrame(tl).to_csv(ROOT / "data/cta_timeline.csv", index=False)

# Fan uploads: how many carry the team's own campaign words in the title.
fan = pd.read_csv(ROOT / "data/fan_videos_raw.csv")
fan = fan[(fan.published >= "2026-12-16") & (fan.channel != "UCCq1xDJMBRF61kiOgU90_kw")]
QT = {"mission 3peat rcb": ("RCB", r"3\s*-?peat|threepeat"),
      "rcb 3peat edit": ("RCB", r"3\s*-?peat|threepeat"),
      "rajasthan royals halla bol squad 2027": ("Rajasthan Royals", r"halla\s*bol"),
      "punjab kings greatness has many names": ("Punjab Kings", r"greatness|sadda\s*punjab"),
      "kolkata most wanted heist film": ("KKR", r"most\s*wanted|ami\s*kkr")}
ft = []
for team in ("RCB", "Punjab Kings", "Rajasthan Royals", "KKR"):
    qs = [q for q, (t, _) in QT.items() if t == team]
    rx = QT[qs[0]][1]
    d = fan[fan["query"].isin(qs)].drop_duplicates("video_id")
    h = hits(d.title, rx)
    ft.append(dict(team=team, uploads=len(d), with_campaign_words=int(h.sum()),
                   share=round(100 * h.mean(), 1) if len(d) else 0,
                   views_with=int(d[h].views.sum()), search_capped=len(qs) * 150 <= len(d) + 5))
pd.DataFrame(ft).to_csv(ROOT / "data/cta_fan_titles.csv", index=False)
print(pd.DataFrame(ft).to_string(index=False))

pd.DataFrame(rows).to_csv(ROOT / "data/cta_terms.csv", index=False)
pd.DataFrame(cohort_rows).to_csv(ROOT / "data/cta_uptake.csv", index=False)
print(pd.DataFrame(rows).to_string(index=False))
print()
print(pd.DataFrame(cohort_rows).to_string(index=False))
