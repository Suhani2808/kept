# Kept

Find the ad promises that cause returns, and the orders likely to come back.

**Try it:** https://suhani2808.github.io/kept/

**Status:** working prototype, no customers yet. The sample brand is made up.

![Kept](docs/screen.png)

## The problem
An ad says "fits everyone". The parcel comes back marked "wrong size". The ad team sees cheap sales, the operations team sees returns, and nobody connects the two. Profit trackers show which campaign lost money. Kept looks at which words lost it.

## What it does
- Reads an orders file and an ads file, in the browser only
- Finds six kinds of promise in the ad copy and shows the exact words
- Compares return rates with and without each promise, separately for cash on delivery and prepaid
- Puts a rupee cost on each broken promise and suggests a fix
- Checks a new ad against the brand's own history before launch
- Predicts which open orders are likely to come back, so the brand can confirm them first

## How it decides
The return gap is a Mantel-Haenszel risk difference, grouped by payment type. A promise is called broken only when the whole confidence interval is above zero (widened because six promises are tested) and there are at least 40 finished orders on each side.

## Results on simulated brands
I planted two broken promises in 300 simulated brands and checked what the tool found.

| Orders per ad | Broken promises found | Innocent promise also blamed | False alarm when nothing is wrong |
|---|---|---|---|
| 100 | 30% | 0.0% | 1.7% |
| 220 | 58% | 0.3% | 0.3% |
| 500 | 84% | 1.0% | 0.7% |

It rarely accuses wrongly, but it misses a lot on small samples. Real orders will be messier than my simulation.

## The return model
A logistic regression trained in the browser on payment type, order value, repeat buyers and the ad's promises. The return reason is left out, because it isn't known before dispatch. It trains on 70% of finished orders and is tested on the rest.

Across 60 simulated brands, AUC averaged 0.72 on unseen orders (0.50 is a guess). The riskiest 20% of orders held 39% of the returns.

## The bot and its proof
Ask about your own returns, for example "which ad is the worst?" It finds the right passage (BM25 search, word families, spelling tolerance), answers in that passage's own words and names it. When nothing fits, it says "I don't know". Meaning search (MiniLM embeddings, 23 MB, runs in the visitor's browser) is an optional button.

I wrote the test questions after the bot was finished and did not tune on them.

| Test | Word search | With meaning search |
|---|---|---|
| Found the right answer | 7 of 12 | 9 of 12 |
| Said "I don't know" to trick questions | 6 of 6 | 4 of 6 |
| Answered from the wrong source | 1 | 4 |

Meaning search finds more, and it is also wrong more often. So it is off by default. [Run the test yourself](https://suhani2808.github.io/portfolio/bot/lab/).

## Business in India
- **Who pays:** online brands that ship cash on delivery
- **Price I would test first:** ₹1,999 a month
- **Market:** online D2C sales are forecast to grow about 37% a year to 2031. Estimates vary a lot by source ([Inc42](https://inc42.com/features/d2c-3-0-the-new-rules-of-indias-d2c-economy/))

## Product thinking
| | |
|---|---|
| User | The person who runs ads at a small online brand |
| Decision | Stay silent until a gap is too big to be luck, because blaming a good ad loses trust |
| Left out | A profit dashboard. Those already exist |
| Success | Return rate falls after a brand rewrites one promise |

## Limits
- Ads also differ in audience, price and product, so a result is a reason to run a test, not proof
- Promises are found with English patterns, so Hinglish and spoken claims in videos are missed

## Run it
No install and no build step.
```bash
python3 -m http.server 8000     # open http://localhost:8000
node --test test/*.test.js      # tests
node test/eval.js               # the table above
```

## Where it could go
- First proof: 5 brands each rewrite one broken promise and returns fall
- Next: read claims from video speech, connect Shopify and courier accounts

`research/` holds earlier Python work on creator matching, spend alerts and budget allocation, with its own tests.

Built by Suhani Malhotra.
