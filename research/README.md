> Earlier research version. The product is in the folder above.

# SquaredUp Growth

Creator matching, campaign alerts and budget advice for small brands.

**Status:** working prototype, runs locally, no users yet.

![SquaredUp Growth screen](docs/screen.png)

## The problem
Small brands choose creators by follower count, notice broken campaigns late and split budgets by habit. This is the kind of work an agency such as SquaredUp Media, which I co-founded, does for clients.

## What it does
- **Match:** ranks creators by brief, audience and real engagement, inside a budget, with reasons
- **Watch:** flags days when revenue is far below what that spend normally earns
- **Allocate:** learns diminishing returns per channel and suggests a safer split
- **Report:** writes a client update and rejects any LLM text containing a number that is not in the data

## How it works
```mermaid
flowchart LR
  A[Campaign data] --> B[Fit spend and revenue curve] --> C[Alerts]
  B --> D[Budget split] --> E[Report] --> F{Numbers match facts?}
  F -->|yes| G[Send for review]
  F -->|no| H[Plain template]
  I[Brief] --> J[Creator ranking] --> K[Shortlist in budget]
```

## Run it
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py            # open http://localhost:5003
python -m pytest         # tests
python evals/run.py      # the results below
```

Optional: set `ANTHROPIC_API_KEY` for LLM wording. Never commit the key.

## Results
Measured on 20 **synthetic** datasets where the true answer is known.

| Test | Result |
|---|---|
| Broken campaign days found | 240 of 240, no false alerts |
| Revenue lift from the new split, same spend | 3.7% on average, 1.3% to 5.1% |
| Top 10 creators with the right niche and a real audience | 100%, against 81% when sorted by followers |

Synthetic data is tidy: planted failures cut revenue by 65%, and the simulation has the same curve shape as the model. Expect lower results on real accounts. No client data is used.

## Decisions and trade-offs
| Decision | Why | Cost |
|---|---|---|
| Limit budget moves to 40% | The curve is only reliable near past spend | Slower gains |
| Compare revenue with expected revenue | A low-spend day is not a failure | Needs history per channel |
| Weighted score, not a learned ranker | No outcome data yet, and clients want reasons | Weights are judgement |
| Check every number in the report | A wrong figure loses a client | Some good drafts are rejected |

## Limits
- Synthetic data and no Meta or Google Ads connection
- Assumes channels do not affect one another
- Correlation only. A real budget change should run as a controlled test

## Where it could go
- Metric to prove first: hours saved per client report
- Next: run on one consenting client's export, then connect the ad platforms

Built by Suhani Malhotra.
