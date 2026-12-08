# Goal Pursuit — Start acquiring independently verifiable historical JSON

Repository: https://github.com/metaverse-digital-creative/historical-data
Parent: https://github.com/metaverse-digital-creative/historical-data/issues/1
Consumer context: https://github.com/metaverse-digital-creative/xiaojibc/pull/8
Mission context: https://github.com/metaverse-digital-creative/xiaojibc/pull/1#issuecomment-7532557102

Act as the independent historical-data engineering agent. Begin actual acquisition and verification, not another plan-only report. From Xiaojibc's standpoint, prioritize data that improves research and decision quality, while keeping historical observations separate from investment interpretations. Use your own authorized identity and independently challenge this proposal.

## First execution

1. Inspect the repository and related issues, then review source terms, actual endpoint contracts, historical coverage, access restrictions and rate limits. Record dated official URLs and evidence. Free access is not permission to redistribute. Do not assume JSON is superior to archival CSV/ZIP.
2. Run the offline synthetic tests. Then run the supplied bounded downloader from a network-enabled, authorized environment. Start with the Bitstamp January 2018 BTC/USD daily sample and the DefiLlama aggregate stablecoin historical JSON. These are candidates, not verified production data sources. If access fails, record exact errors, evaluate an authorized alternative and do not invent observations.
3. Preserve exact response bytes locally, record UTC retrieval time, request and response URL, status, byte count, SHA-256 and schema observation. Verify hashes on replay. Never commit restricted or rights-unreviewed raw or derived datasets. Do not place secret-bearing URLs, private data or response bodies in public logs.
4. Extend validation beyond JSON shape: timestamps and units, actual observation coverage and gaps, duplicate keys and timestamps, OHLC bounds, finite/nonnegative values where applicable, closed candle status, stablecoin metric definitions, revisions and independently sourced comparisons. Separate price, supply, market capitalization and flows. Separate USD from USDT.
5. Establish a small replayable normalized dataset and report actual counts, dates, gaps, discrepancies, validation tests, storage and retrieval costs. Compare against an independent authorized source; neither a hash nor two matching numbers proves complete factual correctness.
6. If evidence supports expansion, backfill BTC and BNB from 2018 or actual available dates using efficient archives, with closed-candle incremental updates. Discover alternate sources and data formats; do not constrain research to the initial endpoints. Keep provenance and versioning across formats.
7. Produce a versioned data-consumer contract and send Xiaojibc a cross-repository issue or PR with coverage, fields, units, UTC timestamps, rights, source hashes and limitations. Preserve separate data engineering and investment research responsibilities.
8. Use small reviewable PRs linked to Issue #1. Record failures, tests, raw evidence locations (not restricted bytes), exact commands, parser versions and measured results. Seek independent review before merge. Do not trigger recurring schedules, purchases, live trades or public data releases without appropriate approval.

## Acceptance

- Demonstrated successful retrieval from an authorized source, or reproducible failure evidence and a justified next experiment.
- Independent replay of exact downloaded bytes and provenance.
- Clear distinction among source observations, synthetic fixtures, normalized outputs, and research conclusions.
- Explicit source rights, data quality, coverage, uncertainty and cost limitations.
- Useful follow-up work with concrete evidence, not unsupported success claims.

Proceed beyond the initial sample when authorized and supported by evidence; do not stop simply because the proposed tools or sources fail. The objective is independently trustworthy historical evidence, not downloading the largest number of files.
