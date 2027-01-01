import numpy as np
import pytest

from app import create_app
from growth.analytics import allocate, anomalies, fit_curve, kpis, recommend
from growth.data import campaigns, creators, true_revenue
from growth.matching import shortlist
from growth.report import grounded

ADS, BAD = campaigns()


def test_kpis_reconcile():
    k = kpis(ADS)
    assert k.revenue.sum() == pytest.approx(ADS.revenue.sum())
    assert k.roas["YouTube"] == pytest.approx(ADS[ADS.channel == "YouTube"].revenue.sum() / ADS[ADS.channel == "YouTube"].spend.sum())


def test_curve_recovers_known_values():
    s = np.linspace(1000, 9000, 60)
    a, b, *_ = fit_curve(s, 50 * s**0.7 * np.exp(np.random.default_rng(0).normal(0, 0.02, 60)))
    assert a == pytest.approx(50, rel=0.15) and b == pytest.approx(0.7, abs=0.02)


def test_allocation_spends_exactly_and_respects_limits():
    r = recommend(ADS)
    assert sum(r["recommended"].values()) == pytest.approx(sum(r["current"].values()), rel=1e-6)
    for c, now in r["current"].items():
        assert now * 0.6 - 1e-6 <= r["recommended"][c] <= now * 1.4 + 1e-6


def test_allocation_beats_random_splits():
    curves = {"a": (50, 0.7), "b": (90, 0.6), "c": (20, 0.8)}
    earn = lambda s: sum(a * s[n] ** b for n, (a, b) in curves.items())  # noqa: E731
    best = earn(allocate(curves, 10000))
    for w in np.random.default_rng(1).dirichlet([1, 1, 1], 300):
        assert best >= earn(dict(zip(curves, w * 10000))) - 1e-6


def test_shortlist_respects_budget_and_relevance():
    out = shortlist(creators(), "sunscreen and serum launch", 40000)
    assert out["picks"] and out["spent"] <= 40000
    assert out["spent"] == sum(p["fee_inr"] for p in out["picks"])


def test_no_match_is_empty_not_random():
    assert shortlist(creators(), "submarine welding", 40000)["picks"] == []


def test_report_number_check():
    assert grounded("Up 12.5% to Rs 1,200", "12.5 and 1200")
    assert not grounded("Up 40%", "12.5 and 1200")


def test_api():
    c = create_app().test_client()
    assert c.post("/api/match", json={"brief": ""}).status_code == 400
    assert c.post("/api/match", json={"brief": "gym protein", "budget": 60000}).json["picks"]
    p = c.get("/api/performance").json
    assert len(p["kpis"]) == 4 and p["report"]
