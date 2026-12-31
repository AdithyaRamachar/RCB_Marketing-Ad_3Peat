"""Collect the data for the attention vs affinity study.

Adds three things the first collection did not have:
  1. A stable, hashed commenter id on every comment, so the same person can be followed across videos.
  2. Commenters on RCB videos published before the film (pre-existing) and after it (returners).
  3. Fan-created videos that reference each film.

Raw comment text and hashed ids go to private/, which is git-ignored. Display names are never stored.
"""
import datetime as dt
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / "private"
API = "https://www.googleapis.com/youtube/v3/"
FILM_DATE = "2026-12-20T03:53:21Z"
FILMS = {
    "ZAq7g6YjI6w": "RCB",
    "uMGV2qUitZg": "Punjab Kings",
    "HCFTLhxLhfo": "Rajasthan Royals",
    "Plvunbe6RqA": "KKR",
}
RCB_CHANNEL = "UCCq1xDJMBRF61kiOgU90_kw"
TEASERS = {"ND0qS28ho9g", "HnML6vZ5YDE"}  # the film's own teasers
SALT = "mission3peat"


def uid(channel_id):
    return hashlib.sha256((SALT + (channel_id or "")).encode()).hexdigest()[:16] if channel_id else ""


def get(path, **params):
    headers = {}
    if os.environ.get("YOUTUBE_API_KEY"):
        headers["X-Goog-Api-Key"] = os.environ["YOUTUBE_API_KEY"]
    url = f"{API}{path}?{urllib.parse.urlencode(params)}"
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=40) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (403, 404):
                return {"items": [], "error": e.code}
            if attempt == 3:
                raise
            time.sleep(2 * (attempt + 1))
        except Exception:
            if attempt == 3:
                raise
            time.sleep(2 * (attempt + 1))


def comments(video_id, team="", limit=None):
    """Top-level comments, newest first, with a hashed commenter id."""
    out, token = [], None
    while True:
        params = dict(part="snippet", videoId=video_id, maxResults=100, order="time", textFormat="plainText")
        if token:
            params["pageToken"] = token
        page = get("commentThreads", **params)
        for item in page.get("items", []):
            c = item["snippet"]["topLevelComment"]["snippet"]
            out.append(dict(video_id=video_id, team=team, commenter=uid((c.get("authorChannelId") or {}).get("value")),
                            published=c["publishedAt"], text=c["textOriginal"], likes=c["likeCount"],
                            replies=item["snippet"]["totalReplyCount"]))
        token = page.get("nextPageToken")
        if not token or (limit and len(out) >= limit):
            return out


def uploads(channel_id, want=400):
    ids, token = [], None
    while len(ids) < want:
        params = dict(part="contentDetails", playlistId="UU" + channel_id[2:], maxResults=50)
        if token:
            params["pageToken"] = token
        page = get("playlistItems", **params)
        ids += [i["contentDetails"]["videoId"] for i in page.get("items", [])]
        token = page.get("nextPageToken")
        if not token:
            break
    rows = []
    for i in range(0, len(ids), 50):
        for v in get("videos", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50]))["items"]:
            s, t = v["snippet"], v["statistics"]
            rows.append(dict(video_id=v["id"], published=s["publishedAt"], title=s["title"],
                             duration=v["contentDetails"]["duration"], views=int(t.get("viewCount", 0)),
                             likes=int(t.get("likeCount", 0)), comments=int(t.get("commentCount", 0))))
    return pd.DataFrame(rows)


def fan_videos(query, after, before):
    """Videos by other channels that reference a film."""
    rows, token = [], None
    for _ in range(3):
        params = dict(part="snippet", q=query, type="video", maxResults=50, order="viewCount",
                      publishedAfter=after, publishedBefore=before)
        if token:
            params["pageToken"] = token
        page = get("search", **params)
        ids = [i["id"]["videoId"] for i in page.get("items", [])]
        if ids:
            for v in get("videos", part="snippet,statistics,contentDetails", id=",".join(ids))["items"]:
                s, t = v["snippet"], v["statistics"]
                rows.append(dict(query=query, video_id=v["id"], channel=s["channelId"], channel_title=s["channelTitle"],
                                 published=s["publishedAt"], title=s["title"], duration=v["contentDetails"]["duration"],
                                 views=int(t.get("viewCount", 0)), likes=int(t.get("likeCount", 0)),
                                 comments=int(t.get("commentCount", 0))))
        token = page.get("nextPageToken")
        if not token:
            break
    return rows


if __name__ == "__main__":
    PRIVATE.mkdir(exist_ok=True)
    stamp = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    step = sys.argv[1] if len(sys.argv) > 1 else "all"

    if step in ("all", "films"):
        with ThreadPoolExecutor(4) as ex:
            got = list(ex.map(lambda kv: comments(kv[0], kv[1]), FILMS.items()))
        df = pd.DataFrame([c for g in got for c in g])
        df.to_csv(PRIVATE / "film_comments.csv", index=False)
        print("film comments", len(df), df.groupby("team").size().to_dict(), flush=True)

    if step in ("all", "channel"):
        up = uploads(RCB_CHANNEL)
        up["is_film"] = up.video_id.isin(set(FILMS) | TEASERS)
        up.to_csv(ROOT / "data/rcb_uploads.csv", index=False)
        pre = up[(up.published < FILM_DATE) & (~up.is_film) & (up.comments > 0)].head(70)
        post = up[(up.published > FILM_DATE) & (~up.is_film) & (up.comments > 0)]
        print("uploads", len(up), "pre", len(pre), "post", len(post), flush=True)
        for name, part in (("pre", pre), ("post", post)):
            with ThreadPoolExecutor(6) as ex:
                got = list(ex.map(lambda v: comments(v, "RCB channel"), part.video_id.tolist()))
            df = pd.DataFrame([c for g in got for c in g])
            df["window"] = name
            df.to_csv(PRIVATE / f"rcb_{name}_comments.csv", index=False)
            print(name, "comments", len(df), "videos", df.video_id.nunique(), flush=True)

    if step in ("all", "fan"):
        rows = []
        for q in ["mission 3peat rcb", "rcb 3peat edit", "punjab kings greatness has many names",
                  "kolkata most wanted heist film", "rajasthan royals halla bol squad 2027"]:
            rows += fan_videos(q, "2026-12-17T00:00:00Z", stamp)
        df = pd.DataFrame(rows).drop_duplicates("video_id")
        df.to_csv(ROOT / "data/fan_videos_raw.csv", index=False)
        print("fan videos", len(df), flush=True)
