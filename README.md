# PromiseGap

Find the ad promises that cause returns.

**Try it:** https://suhani2808.github.io/promisegap/

**Status:** working prototype, no customers yet. The sample brand is made up.

![PromiseGap](docs/screen.png)

## The problem
An ad says "fits everyone". The parcel comes back marked "wrong size". The ad team sees cheap sales, the operations team sees returns, and nobody connects the two. Profit trackers show which campaign lost money. PromiseGap looks at which words lost it.

## What it does
- Reads an orders file and an ads file, in the browser only
- Finds six kinds of promise in the ad copy and shows the exact words
- Compares return rates with and without each promise, separately for cash on delivery and prepaid
- Puts a rupee cost on each broken promise and suggests a fix
- Checks a new ad against the brand's own history before launch

## How it decides
The return gap is a Mantel-Haenszel risk difference, grouped by payment type. A promise is called broken only when the whole confidence interval is above zero (widened because six promises are tested) and there are at least 40 finished orders on each side.

## Results on simulated brands
I planted two broken promises in 300 simulated brands and checked what the tool found.

| Orders per ad | Broken promises found | Innocent promise also blamed | False alarm when nothing is wrong |
|---|---|---|---|
| 100 | 36% | 1.0% | 2.0% |
| 220 | 64% | 0.3% | 0.7% |
| 500 | 87% | 1.0% | 1.0% |

It rarely accuses wrongly, but it misses a lot on small samples. Real orders will be messier than my simulation.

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
