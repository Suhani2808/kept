"""Campaign metrics, anomaly alerts and budget allocation."""
import numpy as np


def kpis(df):
    g = df.groupby("channel")[["spend", "impressions", "clicks", "orders", "revenue"]].sum()
    g["ctr"] = g.clicks / g.impressions
    g["cvr"] = g.orders / g.clicks
    g["cac"] = g.spend / g.orders
    g["roas"] = g.revenue / g.spend
    return g


def fit_curve(spend, revenue):
    """Fit revenue = a * spend^b. b below 1 means each extra rupee earns less.

    A second pass drops large outliers, so broken-tracking days do not bend the curve.
    """
    x, y = np.log(spend), np.log(revenue)
    keep = np.ones(len(x), bool)
    for _ in range(2):
        b, a = np.polyfit(x[keep], y[keep], 1)
        res = y - (a + b * x)
        mad = np.median(np.abs(res - np.median(res))) * 1.4826
        keep = np.abs(res - np.median(res)) < 4 * mad
    return float(np.exp(a)), float(np.clip(b, 0.05, 0.95)), res, mad


def anomalies(df, z=4.0):
    """Flag days when revenue is far below what that day's spend should earn."""
    out = []
    for ch, g in df.groupby("channel"):
        a, b, res, mad = fit_curve(g.spend.to_numpy(), g.revenue.to_numpy())
        for i in np.where((res - np.median(res)) / mad < -z)[0]:
            r = g.iloc[i]
            out.append({"channel": ch, "day": int(r.day), "date": str(r.date.date()), "revenue": float(r.revenue), "expected": round(float(a * r.spend**b), 2)})
    return out


def allocate(curves, total, current=None, max_change=0.4):
    """Split a daily budget so the last rupee earns about the same in every channel.

    Limits each channel to +/- max_change of today, because the curve is only
    trustworthy near spend levels already seen.
    """
    names = list(curves)
    lo = {n: current[n] * (1 - max_change) if current else 0.0 for n in names}
    hi = {n: current[n] * (1 + max_change) if current else total for n in names}
    if not sum(lo.values()) <= total <= sum(hi.values()) + 1e-6:
        raise ValueError("total budget is outside the safe range")

    def spend_at(lam):
        return {n: float(np.clip((lam / (a * b)) ** (1 / (b - 1)), lo[n], hi[n])) for n, (a, b) in curves.items()}

    left, right = 1e-9, 1e9
    for _ in range(200):
        mid = (left * right) ** 0.5
        if sum(spend_at(mid).values()) > total:
            left = mid
        else:
            right = mid
    return spend_at(right)


def recommend(df, max_change=0.4):
    curves = {ch: fit_curve(g.spend.to_numpy(), g.revenue.to_numpy())[:2] for ch, g in df.groupby("channel")}
    current = df.groupby("channel").spend.mean().to_dict()
    new = allocate(curves, sum(current.values()), current, max_change)
    before = sum(a * current[c] ** b for c, (a, b) in curves.items())
    after = sum(a * new[c] ** b for c, (a, b) in curves.items())
    return {"current": current, "recommended": new, "curves": curves, "predicted_lift": after / before - 1}
