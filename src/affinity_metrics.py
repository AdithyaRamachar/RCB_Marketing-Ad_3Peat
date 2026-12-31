"""Build the attention and affinity signal tables, and the two-dimensional map.

Attention is what the campaign collected: views, reach per follower, how fast the crowd arrived.
Affinity signals are what the crowd then showed: identification, memory, voluntary circulation,
and whether any of them came back. Neither index is a measured brand score; both are relative
positions among these four films, on public data.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
TEAMS = ["RCB", "Punjab Kings", "Rajasthan Royals", "KKR"]

yt = pd.read_csv(ROOT / "data/scorecard.csv").set_index("team")
ig = pd.read_csv(ROOT / "data/instagram_scorecard.csv").set_index("team")
coded = pd.read_csv(ROOT / "private/coded_youtube.csv")
ret = pd.read_csv(ROOT / "data/cohort_return.csv")
mix = pd.read_csv(ROOT / "data/cohort_mix.csv").set_index("team")
curve = pd.read_csv(ROOT / "data/reach_timepoints.csv")

share = coded.groupby("team")[[c for c in coded.columns if ":" in c]].mean().mul(100)
adv = share["behaviour:advocacy"] + share["behaviour:participation"]
rr = ret[ret.cohort == "film"].set_index("team").vs_control

rows = []
for t in TEAMS:
    rows.append(dict(
        team=t,
        views_total=int(yt.loc[t, "views"] + ig.loc[t, "views"]),
        views_per_follower=round(ig.loc[t, "views"] / ig.loc[t, "followers"], 2),
        yt_engagement=yt.loc[t, "engagement_rate"],
        comments_36h=int(curve[curve.hours == 36][t].iloc[0]),
        identity_share=round(share.loc[t, "relationship:team_identity"], 1),
        memory_share=round(share.loc[t, "memory:scene_recall"] + share.loc[t, "memory:quote"]
                           + share.loc[t, "memory:legacy"], 1),
        legacy_share=round(share.loc[t, "memory:legacy"], 1),
        advocacy_share=round(adv.loc[t], 1),
        ig_share_rate=ig.loc[t, "share_rate"],
        first_time_share=mix.loc[t, "unseen_share"],
        return_vs_control=rr.loc[t],
    ))
m = pd.DataFrame(rows).set_index("team")


def norm(col):
    return (100 * (col - col.min()) / (col.max() - col.min())).round(0)


m["attention_index"] = ((norm(m.views_total) + norm(m.views_per_follower) + norm(m.yt_engagement)) / 3).round(0)
m["affinity_index"] = ((norm(m.identity_share) + norm(m.legacy_share) + norm(m.advocacy_share)
                        + norm(m.ig_share_rate) + norm(m.return_vs_control)) / 5).round(0)
m.round(2).to_csv(ROOT / "data/attention_affinity.csv")
print(m[["views_total", "views_per_follower", "yt_engagement", "identity_share", "legacy_share",
         "advocacy_share", "ig_share_rate", "first_time_share", "return_vs_control",
         "attention_index", "affinity_index"]].to_string())

journey = pd.DataFrame([
    dict(stage="1 Exposure", measure="Views across YouTube, Instagram and X",
         rcb="33.2M", available="yes", gap="Unique reach across platforms is unknown; the same person is counted more than once"),
    dict(stage="2 Engagement", measure="Likes, comments and shares as a share of views",
         rcb="7.8% on Instagram, 3.8% on YouTube", available="yes", gap="Watch-through and completion are not public"),
    dict(stage="3 Emotional resonance", measure="Identity, memory and legacy language in comments",
         rcb="5.3% identity, 3.5% legacy", available="partly", gap="Only the minority who comment; no survey of viewers"),
    dict(stage="4 Advocacy", measure="Shares, fan uploads, people who come back",
         rcb="1.71% share rate, 1.9% of commenters returned", available="partly",
         gap="Private shares are invisible; fan uploads cannot be counted cleanly"),
    dict(stage="5 Commercial action", measure="Tickets, merchandise, memberships, subscriptions",
         rcb="not observable", available="no",
         gap="Needs club data: store traffic, ticket registrations, app installs, membership sign-ups"),
])
journey.to_csv(ROOT / "data/journey.csv", index=False)
print("\n", journey.to_string(index=False))

fan = pd.read_csv(ROOT / "data/fan_videos_raw.csv")
OFFICIAL = {"Royal Challengers Bengaluru", "Punjab Kings", "Rajasthan Royals", "KolkataKnightRiders",
            "Kolkata Knight Riders", "IndianPremierLeague", "JioCinema", "Star Sports"}
QUERY_TEAM = {"mission 3peat rcb": "RCB", "rcb 3peat edit": "RCB",
              "punjab kings greatness has many names": "Punjab Kings",
              "kolkata most wanted heist film": "KKR",
              "rajasthan royals halla bol squad 2027": "Rajasthan Royals"}
fan["team"] = fan["query"].map(QUERY_TEAM)
fan = fan[(~fan.channel_title.isin(OFFICIAL)) & (fan.published > "2026-12-17")]
fan = fan.drop_duplicates("video_id")
g = fan.groupby("team").agg(fan_videos=("video_id", "count"), channels=("channel", "nunique"),
                            total_views=("views", "sum"), median_views=("views", "median")).reindex(TEAMS)
g["capped_search"] = [True, False, True, False]
g.round(0).to_csv(ROOT / "data/fan_videos.csv")
print("\nFan uploads referencing each film (search-based, weak measure)")
print(g.round(0).to_string())

LABELS = {"motivation:celebrity": "Celebrity pull", "motivation:ai_curiosity": "AI curiosity",
          "motivation:craft": "Entertainment and craft", "motivation:humour": "Humour",
          "motivation:fandom": "Fandom", "motivation:chant": "Chant and slogan",
          "motivation:culture": "Cultural reference"}
AFF = {"relationship:team_identity": "Identity: we and our",
       "memory:quote": "Memory: lines from the film", "memory:scene_recall": "Memory: a specific moment",
       "memory:legacy": "Memory: the club's past", "behaviour:advocacy": "Advocacy",
       "behaviour:participation": "Participation"}
ig = pd.read_csv(ROOT / "private/coded_instagram.csv")
out = []
for name, d in (("YouTube", coded), ("Instagram", ig)):
    s = d.groupby("team")[list(LABELS) + list(AFF)].mean().mul(100).round(1)
    for team in TEAMS:
        for col, lab in {**LABELS, **AFF}.items():
            out.append(dict(platform=name, team=team, group="attention" if col in LABELS else "affinity",
                            label=lab, share=s.loc[team, col]))
pd.DataFrame(out).to_csv(ROOT / "data/drivers.csv", index=False)
print("\ndrivers.csv written", len(out), "rows")
