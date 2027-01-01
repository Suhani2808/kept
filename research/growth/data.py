"""Synthetic data with known answers, so each method can be tested against the truth.

No client data is used anywhere in this repository.
"""
import numpy as np
import pandas as pd

NICHES = {"skincare": "skincare routine sunscreen serum glow beauty", "fitness": "gym workout protein strength running fitness",
          "food": "recipes cooking street food kitchen snacks", "fashion": "outfits sarees styling thrift streetwear fashion",
          "tech": "gadgets phones apps reviews laptops tech", "home": "decor interiors plants organising home"}
CITIES = ["Delhi", "Mumbai", "Bengaluru", "Jaipur", "Pune", "Kolkata"]


def creators(n=300, seed=7):
    r = np.random.default_rng(seed)
    rows = []
    for i in range(n):
        niche = r.choice(list(NICHES))
        words = r.choice(NICHES[niche].split(), 3, replace=False)
        followers = int(np.exp(r.normal(10.3, 1.0)))
        padded = r.random() < 0.18  # accounts with bought followers
        er = float(np.clip(r.normal(0.045, 0.015) * (30000 / followers) ** 0.12, 0.008, 0.15)) * (0.2 if padded else 1)
        rows.append({"id": f"C{i:03d}", "niche": niche, "bio": "Creator sharing " + ", ".join(words), "city": r.choice(CITIES),
                     "followers": followers, "engagement_rate": round(er, 4), "women_pct": int(np.clip(r.normal(70 if niche in ("skincare", "fashion") else 48, 12), 5, 95)),
                     "age_18_34_pct": int(np.clip(r.normal(68, 12), 20, 95)), "fee_inr": int(1500 + followers * r.uniform(0.10, 0.25)), "_padded": padded})
    return pd.DataFrame(rows)


CHANNELS = {"Instagram": (55, 0.72), "Google Search": (95, 0.66), "YouTube": (30, 0.74), "Influencers": (42, 0.70)}
AOV = 900


def true_revenue(channel, spend):
    a, b = CHANNELS[channel]
    return a * np.power(spend, b)


def campaigns(days=90, seed=11):
    r = np.random.default_rng(seed)
    rows, bad = [], []
    for ch in CHANNELS:
        base = r.uniform(4000, 9000)
        broken = set(r.choice(np.arange(20, days), 3, replace=False).tolist())
        for d in range(days):
            spend = base * np.exp(r.normal(0, 0.35))
            rev = true_revenue(ch, spend) * np.exp(r.normal(0, 0.10))
            if d in broken:  # e.g. a broken checkout or tracking tag
                rev *= 0.35
                bad.append((ch, d))
            clicks = int(spend / r.uniform(7, 10))
            rows.append({"day": d, "date": pd.Timestamp("2026-09-01") + pd.Timedelta(days=d), "channel": ch, "spend": round(spend, 2),
                         "impressions": int(clicks / r.uniform(0.010, 0.018)), "clicks": clicks, "orders": int(rev / AOV), "revenue": round(rev, 2)})
    return pd.DataFrame(rows), set(bad)
