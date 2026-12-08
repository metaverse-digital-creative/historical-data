# First historical JSON acquisition pilot

Read [PROMPT.md](PROMPT.md) for the execution mandate, and [sources.json](sources.json) for the proposed endpoints. Related: historical-data #1; [Xiaojibc #8](https://github.com/metaverse-digital-creative/xiaojibc/pull/8).

From the repository root, using Python 3:

```bash
python -m unittest discover -s research/json-pilot -p 'test_*.py' -v
python research/json-pilot/download_json.py --source all
```

The downloader uses only the standard library, no API key, no trading endpoints, a 25-second request timeout and a 10 MB per-response bound. It preserves validated JSON bytes by SHA-256, records timestamped local manifests, and exits nonzero if any selected source fails. A shape check is not semantic validation; provider rights, actual historical coverage, numeric checks and independent replay remain open. Output defaults to ignored .local-data/json-pilot; any custom output path must be authorized and kept out of public Git. Do not force-add raw or unreviewed data.

## Initial attempt — 2026-12-09

- Bitstamp BTC/USD January 2018 OHLC JSON: direct Python HTTP attempt failed with DNS resolution error in this execution environment; browser retrieval did not produce the raw response.
- DefiLlama aggregate stablecoin history: web retrieval identified an application/json response, but direct Python HTTP retrieval failed with DNS resolution error and a separate file download attempt failed. Exact raw bytes were not acquired; no hash, row count, coverage or numerical result is asserted.
- These are limitations of the observed acquisition paths, not proof that the providers are unavailable globally.
- No raw dataset has been committed, no data rights have been approved, and no scheduled job or publication has been enabled.

Official reference URLs: https://www.bitstamp.net/api/ and https://api-docs.defillama.com/ . Verify source terms and endpoint semantics before use. The first historical sample does not constitute a full 2018-to-present backfill.
