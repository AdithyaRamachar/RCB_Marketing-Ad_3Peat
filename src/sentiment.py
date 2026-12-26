"""Score every comment with a multilingual sentiment model (cardiffnlp XLM-R)."""
import os
import sys
from pathlib import Path

import pandas as pd
import torch
from transformers import AutoModelForSequenceClassification, XLMRobertaTokenizer

ROOT = Path(__file__).resolve().parents[1]
MODEL = os.environ.get("SENTIMENT_MODEL", "cardiffnlp/twitter-xlm-roberta-base-sentiment")

if __name__ == "__main__":
    c = pd.read_csv(ROOT / "private/comments_raw.csv").dropna(subset=["text"])
    texts = sorted(c.text.unique(), key=len)
    tok = XLMRobertaTokenizer.from_pretrained(MODEL)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL).eval()
    names = [model.config.id2label[i].lower() for i in range(3)]
    rows = []
    with torch.inference_mode():
        for i in range(0, len(texts), 64):
            b = texts[i:i + 64]
            p = model(**tok(b, padding=True, truncation=True, max_length=96, return_tensors="pt")).logits.softmax(-1)
            rows += [dict(text=t, **dict(zip(names, q))) for t, q in zip(b, p.tolist())]
    d = pd.DataFrame(rows)
    d["model"] = d[names].idxmax(axis=1)
    d.to_csv(ROOT / "private/sentiment.csv", index=False)
    print(len(d), d.model.value_counts(normalize=True).round(3).to_dict(), file=sys.stderr)
