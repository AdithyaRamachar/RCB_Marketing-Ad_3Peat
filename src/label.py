"""Rebuild the labelled samples by joining data/labels.csv to the raw comments.

Labels are keyed by a hash of the comment text, so no comment text is published.
They were made by Claude from the text alone, before seeing model output for that comment.
Rule: sentiment is the feeling towards that film or that film's own team, never towards RCB by default.
Hype, love, hope and enjoying the film's own jokes are positive. Notes about a missing player,
another team's chants or praise, questions, side jokes and requests are neutral.
A second person should re-label a share of these before the figures are treated as final.
"""
import hashlib
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def text_hash(text):
    return hashlib.sha256(text.encode()).hexdigest()[:16]


if __name__ == "__main__":
    c = pd.read_csv(ROOT / "private/comments_raw.csv").dropna(subset=["text"])
    c["text_hash"] = c.text.map(text_hash)
    labels = pd.read_csv(ROOT / "data/labels.csv").merge(
        c[["team", "text_hash", "text"]].drop_duplicates(["team", "text_hash"]), on=["team", "text_hash"], how="left")
    print(f"{labels.text.isna().sum()} labelled comments are no longer available")
    for name in ("tune", "test"):
        part = labels[(labels["sample"] == name) & labels.text.notna()]
        part[["team", "text", "label"]].to_csv(ROOT / f"private/labelled_{name}.csv", index=False)
