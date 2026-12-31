"""The same phrase and like-weighted analysis on Instagram as on YouTube.

Instagram comments were read from the public reels in a signed-in browser, and only the like count and
the text were kept. There is no commenter identity, so nothing here can be split into known fans and
first-time commenters, and no one can be followed over time. What Instagram can answer is how often each
club's promoted words appear, and how much endorsement those comments collect.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TEAMS = ["RCB", "Punjab Kings", "Rajasthan Royals", "KKR"]
from cta import TERMS, hits  # noqa: E402  the single source of truth for the phrases

yt = pd.read_csv(ROOT / "private/film_comments.csv").fillna({"text": "", "likes": 0})
ig = pd.read_csv(ROOT / "private/coded_instagram.csv").fillna({"text": "", "likes": 0})

rows = []
for name, team, kind, rx, promoted in TERMS:
    y, i = yt[yt.team == team], ig[ig.team == team]
    yh, ih = hits(y.text, rx), hits(i.text, rx)
    rows.append(dict(
        term=name, team=team, kind=kind, promoted=promoted,
        yt_comments=len(y), yt_rate=round(100 * yh.mean(), 2), yt_hits=int(yh.sum()),
        yt_like_share=round(100 * y[yh].likes.sum() / max(y.likes.sum(), 1), 2),
        ig_comments=len(i), ig_rate=round(100 * ih.mean(), 2), ig_hits=int(ih.sum()),
        ig_like_share=round(100 * i[ih].likes.sum() / max(i.likes.sum(), 1), 2),
    ))
terms = pd.DataFrame(rows)
terms.to_csv(ROOT / "data/cta_platform.csv", index=False)
print(terms.to_string(index=False))

# Like-weighted coding shares, both platforms, the way the YouTube table in the study reads.
LABELS = {"memory:legacy": "The club's past", "relationship:team_identity": "Identity",
          "motivation:craft": "Craft", "motivation:celebrity": "Celebrity",
          "motivation:chant": "Chant", "motivation:ai_curiosity": "AI",
          "motivation:humour": "Humour", "behaviour:advocacy": "Advocacy"}
coded_yt = pd.read_csv(ROOT / "private/coded_youtube.csv").fillna({"likes": 0})
out = []
for platform, d in (("YouTube", coded_yt), ("Instagram", ig)):
    for team in TEAMS:
        t = d[d.team == team]
        for col, lab in LABELS.items():
            m = t[col] == 1
            out.append(dict(platform=platform, team=team, label=lab,
                            comment_share=round(100 * m.mean(), 1),
                            like_share=round(100 * t[m].likes.sum() / max(t.likes.sum(), 1), 1),
                            lift=round((t[m].likes.sum() / max(t.likes.sum(), 1)) / max(m.mean(), 1e-9), 2)
                            if m.any() else 0.0))
weighted = pd.DataFrame(out)
weighted.to_csv(ROOT / "data/like_weighted.csv", index=False)
print()
print(weighted[weighted.team == "RCB"].to_string(index=False))
