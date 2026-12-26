"""Exploratory comment topics: multilingual embeddings, K-means, class TF-IDF keywords."""
import os
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import CountVectorizer
from transformers import AutoModel, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
MODEL = os.environ.get("EMBEDDING_MODEL", "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
K = 18

if __name__ == "__main__":
    c = pd.read_csv(ROOT / "private/comments_raw.csv").dropna(subset=["text"])
    c = c[(c.team == "RCB") & c.text.str.contains(r"\w{3,}", regex=True)].reset_index(drop=True)
    texts = c.text.str.slice(0, 300).tolist()
    order = np.argsort([len(t) for t in texts])
    tok, model = AutoTokenizer.from_pretrained(MODEL), AutoModel.from_pretrained(MODEL).eval()
    emb = np.zeros((len(texts), model.config.hidden_size), dtype=np.float32)
    with torch.inference_mode():
        for i in range(0, len(order), 64):
            idx = order[i:i + 64]
            b = tok([texts[j] for j in idx], padding=True, truncation=True, max_length=64, return_tensors="pt")
            h, m = model(**b).last_hidden_state, b["attention_mask"].unsqueeze(-1)
            emb[idx] = torch.nn.functional.normalize((h * m).sum(1) / m.sum(1), dim=1).numpy()
    c["topic"] = KMeans(K, n_init=5, random_state=0).fit_predict(emb)
    cv = CountVectorizer(stop_words="english", min_df=5)
    tf = cv.fit_transform(c.groupby("topic").text.apply(" ".join)).toarray()
    score = tf / tf.sum(1, keepdims=True) * np.log(1 + tf.sum() / K / tf.sum(0))
    words = np.array(cv.get_feature_names_out())
    out = pd.DataFrame(dict(topic=range(K), comments=c.topic.value_counts().sort_index(),
                            comment_likes=c.groupby("topic").likes.sum(),
                            keywords=[", ".join(words[s.argsort()[::-1][:8]]) for s in score]))
    out.sort_values("comments", ascending=False).to_csv(ROOT / "data/topics_exploratory.csv", index=False)
    print(out.sort_values("comments", ascending=False).to_string(index=False))
