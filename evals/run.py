"""Score each method against the known truth, over 20 random datasets."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parents[1]))
from growth.analytics import anomalies, recommend  # noqa: E402
from growth.data import NICHES, campaigns, creators, true_revenue  # noqa: E402
from growth.matching import score  # noqa: E402

BRIEFS = {"skincare": "sunscreen and serum launch", "fitness": "protein for gym beginners", "food": "snacks and easy recipes",
          "fashion": "festive sarees and styling", "tech": "budget phones and gadgets", "home": "plants and decor for small flats"}
if __name__ == "__main__":
    tp = fp = fn = 0
    lifts, ours, base = [], [], []
    for seed in range(100, 120):
        ads, bad = campaigns(seed=seed)
        found = {(a["channel"], a["day"]) for a in anomalies(ads)}
        tp, fp, fn = tp + len(found & bad), fp + len(found - bad), fn + len(bad - found)
        r = recommend(ads)
        earn = lambda s: sum(true_revenue(c, v) for c, v in s.items())  # noqa: E731
        lifts.append(earn(r["recommended"]) / earn(r["current"]) - 1)
        people = creators(seed=seed)
        for niche, brief in BRIEFS.items():
            good = lambda d: ((d.niche == niche) & ~d._padded).mean()  # noqa: E731
            ours.append(good(score(people, brief).head(10)))
            rel = people[people.niche == niche]
            base.append(good(rel.nlargest(10, "followers")))
    print(f"anomaly alerts: precision {tp / (tp + fp):.2f}, recall {tp / (tp + fn):.2f} ({tp + fn} planted)")
    print(f"budget split: true revenue lift mean {np.mean(lifts):.1%}, worst {np.min(lifts):.1%}, best {np.max(lifts):.1%}")
    print(f"creator precision@10 (right niche, real audience): ours {np.mean(ours):.2f}, right niche sorted by followers {np.mean(base):.2f}")
