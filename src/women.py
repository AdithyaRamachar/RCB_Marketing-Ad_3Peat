"""How much of RCB's shared YouTube channel covers the women's team, by video title."""
import re
from pathlib import Path

import pandas as pd

from collect import flat, get, videos

ROOT = Path(__file__).resolve().parents[1]
CHANNEL = "UCCq1xDJMBRF61kiOgU90_kw"
WOMEN = re.compile(r"\bwpl\b|tatawpl|\bwom[ae]n|smriti|mandhana|perry|shreyanka|\bricha\b|jonassen|de klerk|"
                   r"georgia voll|lauren bell|radha yadav|arundhati|sayali|gautami", re.IGNORECASE)

if __name__ == "__main__":
    ids, token = [], None
    while len(ids) < 1500:  # reaches back to 1 January 2026
        params = dict(part="contentDetails", playlistId="UU" + CHANNEL[2:], maxResults=50)
        if token:
            params["pageToken"] = token
        page = get("playlistItems", **params)
        ids += [i["contentDetails"]["videoId"] for i in page["items"]]
        token = page.get("nextPageToken")
        if not token:
            break
    v = pd.DataFrame([flat(x, "RCB") for x in videos(ids)])
    v["published"] = pd.to_datetime(v.published)
    v = v[(v.published >= "2026-01-01") & (v.published < "2026-12-20") & (v.views > 0)].copy()
    # Some titles use mathematical letters, so they are normalised before matching.
    v["content"] = v.title.str.normalize("NFKC").str.contains(WOMEN).map({True: "Women's team", False: "All other"})
    v["er"] = (v.likes + v.comments) / v.views * 100
    out = v.groupby("content").agg(videos=("views", "size"), total_views=("views", "sum"),
                                   median_views=("views", "median"), median_engagement=("er", "median"))
    out["video_share"] = out.videos / out.videos.sum() * 100
    out["view_share"] = out.total_views / out.total_views.sum() * 100
    out.round(1).reset_index().to_csv(ROOT / "data/women_channel.csv", index=False)
    print(out.round(1).to_string())
