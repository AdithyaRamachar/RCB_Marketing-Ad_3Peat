"""Collect public YouTube data: film stats, comments and channel baselines.

Set YOUTUBE_API_KEY, or run behind a proxy that adds the key for you.
Raw comments go to private/, which is git-ignored. Usernames are never stored.
"""
import datetime as dt
import json
import os
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
API = "https://www.googleapis.com/youtube/v3/"
FILMS = {
    "ZAq7g6YjI6w": "RCB",
    "uMGV2qUitZg": "Punjab Kings",
    "HCFTLhxLhfo": "Rajasthan Royals",
    "Plvunbe6RqA": "KKR",
}


def get(path, **params):
    headers = {}
    if os.environ.get("YOUTUBE_API_KEY"):
        headers["X-Goog-Api-Key"] = os.environ["YOUTUBE_API_KEY"]
    url = f"{API}{path}?{urllib.parse.urlencode(params)}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return json.load(r)


def videos(ids):
    rows = []
    for i in range(0, len(ids), 50):
        rows += get("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50]))["items"]
    return rows


def flat(v, team):
    s, t = v["snippet"], v["statistics"]
    d = pd.Timedelta(v["contentDetails"]["duration"].replace("P0D", "PT0S")).total_seconds()
    return dict(video_id=v["id"], team=team, title=s["title"], published=s["publishedAt"], seconds=d,
                views=int(t.get("viewCount", 0)), likes=int(t["likeCount"]) if "likeCount" in t else None,
                comments=int(t["commentCount"]) if "commentCount" in t else None)


def comments(video_id):
    out, token = [], None
    while True:
        params = dict(part="snippet", videoId=video_id, maxResults=100, order="time", textFormat="plainText")
        if token:
            params["pageToken"] = token
        page = get("commentThreads", **params)
        for item in page["items"]:
            c = item["snippet"]["topLevelComment"]["snippet"]
            out.append(dict(video_id=video_id, team=FILMS[video_id], published=c["publishedAt"], text=c["textDisplay"],
                            likes=c["likeCount"], replies=item["snippet"]["totalReplyCount"]))
        token = page.get("nextPageToken")
        if not token:
            return out


def baseline(video):
    """The channel's previous 100 uploads before the film."""
    channel, team = video["snippet"]["channelId"], FILMS[video["id"]]
    subs = int(get("channels", part="statistics", id=channel)["items"][0]["statistics"]["subscriberCount"])
    ids, token = [], None
    while len(ids) < 250:
        params = dict(part="contentDetails", playlistId="UU" + channel[2:], maxResults=50)
        if token:
            params["pageToken"] = token
        page = get("playlistItems", **params)
        ids += [i["contentDetails"]["videoId"] for i in page["items"]]
        token = page.get("nextPageToken")
        if not token:
            break
    rows = [flat(v, team) for v in videos(ids)]
    rows = [r for r in rows if r["published"] < video["snippet"]["publishedAt"] and r["views"]]
    rows.sort(key=lambda r: r["published"], reverse=True)
    return subs, rows[:100]


if __name__ == "__main__":
    stamp = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    raw = videos(list(FILMS))
    with ThreadPoolExecutor(4) as ex:
        base = list(ex.map(baseline, raw))
        threads = list(ex.map(comments, FILMS))
    films = []
    for v, (subs, _) in zip(raw, base):
        films.append(flat(v, FILMS[v["id"]]) | dict(subscribers=subs, collected_at=stamp,
                     description=v["snippet"]["description"]))
    pd.DataFrame(films).to_csv(ROOT / "data/films.csv", index=False)
    pd.DataFrame([r for _, b in base for r in b]).to_csv(ROOT / "data/channel_baseline.csv", index=False)
    (ROOT / "private").mkdir(exist_ok=True)
    pd.DataFrame([c for t in threads for c in t]).to_csv(ROOT / "private/comments_raw.csv", index=False)
