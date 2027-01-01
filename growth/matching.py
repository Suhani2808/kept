"""Creator matching: text relevance + audience fit + engagement quality, inside a budget."""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

WEIGHTS = {"relevance": 0.45, "audience": 0.25, "engagement": 0.30}


def expected_engagement(followers):
    """Rate that is typical for the account size. Larger accounts usually engage less."""
    return 0.045 * (30000 / np.asarray(followers, dtype=float)) ** 0.12


def score(df, brief, women_target=None, city=None):
    out = df.copy()
    vec = TfidfVectorizer(stop_words="english")
    m = vec.fit_transform(out["bio"] + " " + out["niche"])
    rel = linear_kernel(vec.transform([brief]), m)[0]
    out["relevance"] = rel / rel.max() if rel.max() > 0 else 0.0
    fit = out["age_18_34_pct"] / 100
    if women_target is not None:
        fit = (fit + 1 - (out["women_pct"] - women_target).abs() / 100) / 2
    if city:
        fit = 0.8 * fit + 0.2 * (out["city"] == city)
    out["audience"] = fit
    ratio = out["engagement_rate"] / expected_engagement(out["followers"])
    out["engagement"] = np.clip(ratio / 1.5, 0, 1)
    out["suspect"] = ratio < 0.4
    out["score"] = sum(out[k] * w for k, w in WEIGHTS.items()) * np.where(out["suspect"], 0.4, 1)
    return out.sort_values("score", ascending=False)


def shortlist(df, brief, budget, k=8, **kw):
    """Take creators in score order while the money lasts. Returns reasons with every pick."""
    left, picks = budget, []
    for r in score(df, brief, **kw).to_dict("records"):
        if len(picks) == k:
            break
        if r["relevance"] == 0 or r["suspect"] or r["fee_inr"] > left:
            continue
        left -= r["fee_inr"]
        picks.append({"id": r["id"], "bio": r["bio"], "city": r["city"], "followers": r["followers"], "fee_inr": r["fee_inr"], "score": round(r["score"], 3),
                      "why": {"relevance": round(r["relevance"], 2), "audience": round(r["audience"], 2), "engagement": round(r["engagement"], 2)}})
    return {"picks": picks, "spent": budget - left, "left": left}
