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
