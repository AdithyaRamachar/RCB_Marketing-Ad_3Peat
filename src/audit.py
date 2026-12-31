"""Compare the machine coding with a hand-coded sample of 240 comments.

The sample is 20 most-liked and 40 random comments per film. The random part alone gives
unbiased shares; the whole sample is used for agreement, so that heavily-liked comments,
which carry most of the visible endorsement, are tested too.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
s = pd.read_csv(ROOT / "private/audit_sample.csv")
hand = {r.field: {int(i) for i in str(r.ids).split(",")} for r in pd.read_csv(ROOT / "data/hand_codes.csv").itertuples()}
for f, ids in hand.items():
    s["h_" + f] = s.id.isin(ids).astype(int)

full = pd.read_csv(ROOT / "private/coded_youtube.csv")
key = full.set_index(full.text.astype(str) + "|" + full.likes.astype(str))
s = s.join(key[[c for c in full.columns if ":" in c] + ["spam"]],
           on=s.text.astype(str) + "|" + s.likes.astype(str), rsuffix="_m")
s = s[~s.index.duplicated()]
s["m_ident"] = s["relationship:team_identity"]
s["m_craft"] = ((s["relationship:creative_appreciation"] + s["motivation:craft"]) > 0).astype(int)
s["m_celeb"] = ((s["motivation:celebrity"] + s["relationship:player_attachment"]) > 0).astype(int)
s["m_mem"] = ((s["memory:scene_recall"] + s["memory:quote"] + s["memory:legacy"]) > 0).astype(int)
s["m_affinity"] = ((s["relationship:team_identity"] + s["memory:legacy"] +
                    s["behaviour:advocacy"] + s["behaviour:participation"]) > 0).astype(int)

rows = []
for f in ["ident", "craft", "celeb", "mem", "affinity"]:
    h, m = s["h_" + f], s["m_" + f]
    tp = int(((h == 1) & (m == 1)).sum()); fp = int(((h == 0) & (m == 1)).sum()); fn = int(((h == 1) & (m == 0)).sum())
    prec = tp / (tp + fp) if tp + fp else 0
    rec = tp / (tp + fn) if tp + fn else 0
    po = float((h == m).mean())
    pe = float((h.mean() * m.mean()) + ((1 - h.mean()) * (1 - m.mean())))
    rows.append(dict(field=f, hand_positives=int(h.sum()), machine_positives=int(m.sum()),
                     agreement=round(100 * po, 1), kappa=round((po - pe) / (1 - pe), 2) if pe < 1 else None,
                     precision=round(100 * prec, 1), recall=round(100 * rec, 1)))
a = pd.DataFrame(rows)
a.to_csv(ROOT / "data/audit_agreement.csv", index=False)
print(a.to_string(index=False))

rnd = s[s.stratum == "random"]
est = rnd.groupby("team")[["h_ident", "h_craft", "h_celeb", "h_mem", "h_affinity"]].mean().mul(100).round(1)
est.columns = [c[2:] for c in est.columns]
est.to_csv(ROOT / "data/hand_shares_random.csv")
print("\nHand-coded shares, random stratum only, 40 comments per film (%)")
print(est.to_string())
top = s[s.stratum == "top"].groupby("team")[["h_ident", "h_craft", "h_celeb", "h_mem", "h_affinity"]].mean().mul(100).round(1)
top.columns = [c[2:] for c in top.columns]
top.to_csv(ROOT / "data/hand_shares_top.csv")
print("\nHand-coded shares, 20 most-liked comments per film (%)")
print(top.to_string())

held = s[s.stratum == "random"]
rows = []
for f in ["ident", "craft", "celeb", "mem", "affinity"]:
    h, m = held["h_" + f], held["m_" + f]
    po = float((h == m).mean())
    pe = float((h.mean() * m.mean()) + ((1 - h.mean()) * (1 - m.mean())))
    tp = int(((h == 1) & (m == 1)).sum()); fp = int(((h == 0) & (m == 1)).sum()); fn = int(((h == 1) & (m == 0)).sum())
    rows.append(dict(field=f, hand=int(h.sum()), machine=int(m.sum()), agreement=round(100 * po, 1),
                     kappa=round((po - pe) / (1 - pe), 2) if pe < 1 else None,
                     precision=round(100 * tp / (tp + fp), 1) if tp + fp else 0,
                     recall=round(100 * tp / (tp + fn), 1) if tp + fn else 0))
held_df = pd.DataFrame(rows)
held_df.to_csv(ROOT / "data/audit_agreement_random.csv", index=False)
print("\nHeld-out test: the 160 random comments only, after the rules were revised on the most-liked ones")
print(held_df.to_string(index=False))
