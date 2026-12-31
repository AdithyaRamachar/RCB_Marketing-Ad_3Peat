"""Did the people the film attracted come back?

For each team, three groups of public commenters on that team's own YouTube channel:
  film       commented on the film
  known      of those, had commented on the channel in the six months before the film
  unseen     of those, had not
  control    commented on the channel's routine videos in the 11 days before the film

returned = posted a comment on a video the channel published after the film, within 11 days of its release.
The film and its teasers are excluded everywhere.

Commenting is a minority behaviour, so not returning is not evidence of indifference. The comparison
between the film's crowd and the channel's own control group is what carries the meaning.
"""
from pathlib import Path
import datetime as dt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / "private"
TEAMS = {
    "RCB": ("2026-12-20T03:53:21Z", "rcb"),
    "Punjab Kings": ("2026-12-17T15:36:04Z", "Punjab_Kings"),
    "Rajasthan Royals": ("2026-12-17T10:16:56Z", "Rajasthan_Royals"),
    "KKR": ("2026-12-17T05:02:08Z", "KKR"),
}
WINDOW = 11  # days


def ids(df):
    return set(df.commenter.dropna()) - {""}


film_all = pd.read_csv(PRIVATE / "film_comments.csv").fillna({"text": "", "commenter": ""})
rows, mix = [], []
for team, (date, slug) in TEAMS.items():
    released = dt.datetime.fromisoformat(date)
    end = (released + dt.timedelta(days=WINDOW)).isoformat().replace("+00:00", "Z")
    start = (released - dt.timedelta(days=WINDOW)).isoformat().replace("+00:00", "Z")
    pre = pd.read_csv(PRIVATE / f"{slug}_pre_comments.csv").fillna({"commenter": ""})
    post = pd.read_csv(PRIVATE / f"{slug}_post_comments.csv").fillna({"commenter": ""})
    post = post[post.published < end]
    f = ids(film_all[film_all.team == team])
    before = ids(pre[pre.published < date])
    back = ids(post)
    control = ids(pre[(pre.published >= start) & (pre.published < date)]) - f
    known, unseen = f & before, f - before
    base = 100 * len(control & back) / max(len(control), 1)
    for label, group in (("film", f), ("known", known), ("unseen", unseen), ("control", control)):
        rate = 100 * len(group & back) / max(len(group), 1)
        rows.append(dict(team=team, cohort=label, people=len(group), returned=len(group & back),
                         return_rate=round(rate, 2), vs_control=round(rate / base, 2) if base else None))
    mix.append(dict(team=team, film_commenters=len(f), known=len(known), unseen=len(unseen),
                    unseen_share=round(100 * len(unseen) / max(len(f), 1), 1),
                    post_videos=post.video_id.nunique(), post_comments=len(post),
                    prior_commenters=len(before)))

pd.DataFrame(rows).to_csv(ROOT / "data/cohort_return.csv", index=False)
pd.DataFrame(mix).to_csv(ROOT / "data/cohort_mix.csv", index=False)
print(pd.DataFrame(rows).pivot(index="team", columns="cohort", values=["people", "return_rate", "vs_control"]).to_string())
print()
print(pd.DataFrame(mix).to_string(index=False))
