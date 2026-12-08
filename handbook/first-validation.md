# First validation experiment: BTC candles and stablecoin history

Reproduce from the repository root with `python -m unittest discover -s research/statistics -v` and `python research/statistics/report.py`. The raw inputs and manifests are ignored local artifacts under `.local-data/json-pilot`; this report intentionally contains only quality metadata.

## Experiment result (2026-12-08)

Exact byte replay yielded Bitstamp SHA-256 `e26cad0f5699c45ff36ad5baa2b0f4979d9bfdb08e19f24953ff3054b8ef7dc8` (4,272 bytes, 31 rows) and DefiLlama SHA-256 `47f152c72d93732cd2bb3495ffdac41d7764851c75e7f2ba0bd05b9ea42341f0` (1,390,632 bytes, 3,297 rows). Both matched local manifests. The Bitstamp timestamps span Jan 1–31, 2018 UTC at 00:00, one day apart, no duplicate timestamps, and all parsed OHLC prices and volume are finite/nonnegative with low ≤ open/close ≤ high. This does not establish candle closure: the endpoint does not expose a finality flag, and current retrieval of historical candles is not contemporaneous evidence of when they became final. BTC/USD is the source pair; volume is exchange traded BTC quantity, not USD turnover.

DefiLlama sample dates span 2017-11-29 to 2026-12-08, with no duplicate or non-increasing dates and no negative/non-finite quantities in the fields checked. Date intervals were not asserted as daily complete. The endpoint exposes `totalCirculating` and `totalCirculatingUSD`, with categories such as `peggedUSD`; these are provider aggregates of token quantities and USD valuations by peg category. USD-valued supply is not the same field as circulating token quantity. Neither is by itself a measure of capital inflows: changes can reflect issuance, burns, classification/coverage changes, price/FX valuation, chain attribution, and revisions. It is not a liquidity-flow series or a market-cap series unless source documentation defines it as such.

## Mathematical definition and assumptions

OHLC consistency is the deterministic constraint `low ≤ min(open, close) ≤ max(open, close) ≤ high`; nonnegative finite values are required for this BTC spot sample. UTC daily alignment is `timestamp mod 86400 = 0`, and expected daily adjacency is `t[i+1]-t[i] = 86400`. These checks do not detect incorrect but internally consistent prices, exchange outages, timezone/source changes, or unreported revisions. Decimal parsing avoids introducing binary floating point rounding in the validator; source strings retain their supplied decimal precision, which is not a claim of measurement accuracy.

Replay checks `SHA256(raw bytes)` and exact byte length against the manifest. This establishes local byte integrity only. Shape and quality rules are tested with synthetic positive and deliberately invalid fixtures; tests are not provider validation.

## Limitations and next experiments

Only the specified January 2018 month was acquired for Bitstamp, not 2018 onward. No authorized independent exchange comparison or historical revision snapshot is available in this experiment. Bitstamp endpoint documentation should be checked alongside fetched output before production use; API OHLC documentation notes the most recent candle is always present, but this January-only historical slice cannot establish finality policy for all windows. DefiLlama category definitions and methodology require dated documentation review before interpreting category totals. Redistribution rights remain unreviewed; preserve raw data locally. Next: compare overlapping BTC/USD daily closes against an independently sourced exchange dataset, record tolerance and quote-market differences, and snapshot reruns to quantify revisions.

## Independent venue comparison (2026-12-08)

A Coinbase Exchange BTC-USD daily candle request for 2018-01-01 through 2018-02-01 returned 32 candles, matching all 31 Bitstamp UTC daily timestamps. The Coinbase raw body remains ignored local evidence (1,867 bytes, SHA-256 `8bc3a5b632d4dcebee3f612a9a86aa207609accdcb89f30d5acb5991da519eba`). The reproducible comparison is `python research/statistics/compare.py`: Bitstamp close minus Coinbase close, absolute MAE $47.4590, RMSE $63.3770, median absolute difference $39.61, maximum $183.67, mean absolute relative difference 0.3828%, and type-7 p95 absolute difference $138.56. These are descriptive venue differences, not errors or statistical significance tests. They can arise from venue-specific trades, liquidity, and candle rules. A market-wide price series would require a defined aggregation methodology and should not be made by silently averaging venues.

The endpoint response was requested using Coinbase Exchange public candles with `granularity=86400`. This experiment does not establish Coinbase candle finality for all retrieval windows or historical revision behavior. To reproduce, reacquire the same endpoint request and save its exact response as `.local-data/json-pilot/coinbase-btcusd-2018-01/coinbase.json`, then run `python research/statistics/compare.py`. Do not commit the provider response pending rights review.

## Reference computations

`core.py` defines mean, median, type-7 quantile (`h=(n-1)p`), population and sample variance (divisors n and n−1), standard deviation, simple returns, compounded cumulative return, and peak-relative drawdown. Decimal is used for decimal inputs, but arithmetic follows the active Decimal context (normally 28 significant digits); square root and division can round. Geometric return is compounded by `product(1+r)-1`; returns below −1 are invalid. No silent missing-value deletion is performed. Tests use exact small rational reference cases and reject empty, nonfinite, invalid probability, insufficient sample, and nonpositive prices.

These foundational functions are not yet a comprehensive time-series library: logarithmic returns, rolling estimators, autocorrelation, quantile confidence intervals, covariance/correlation, and missing interval inference remain future units. For inference or large-scale computation, compare against a pinned mature library and a separate high-precision reference before use.
