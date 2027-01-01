from flask import Flask, jsonify, request, send_from_directory

from growth.analytics import anomalies, kpis, recommend
from growth.data import campaigns, creators
from growth.matching import shortlist
from growth.report import write


def create_app():
    app = Flask(__name__, static_folder="static")
    people, (ads, _) = creators(), campaigns()

    @app.get("/")
    def home():
        return send_from_directory("static", "index.html")

    @app.post("/api/match")
    def match():
        d = request.get_json(silent=True)
        d = d if isinstance(d, dict) else {}
        brief = str(d.get("brief", "")).strip()[:500]
        try:
            budget = int(d.get("budget", 50000))
        except (TypeError, ValueError):
            budget = 0
        if not brief or not 1000 <= budget <= 10_000_000:
            return jsonify(error="Send a brief and a budget from 1,000 to 1,00,00,000."), 400
        return jsonify(shortlist(people, brief, budget, women_target=70 if d.get("mostly_women") else None))

    @app.get("/api/performance")
    def performance():
        k, a, r = kpis(ads), anomalies(ads), recommend(ads)
        return jsonify(kpis=[{"channel": c, **row} for c, row in k.round(4).to_dict("index").items()], alerts=a,
                       budget=[{"channel": c, "now": round(r["current"][c]), "next": round(r["recommended"][c])} for c in r["current"]],
                       lift=round(r["predicted_lift"], 4), report=write(k, a, r))

    return app


if __name__ == "__main__":
    create_app().run(port=5003)
