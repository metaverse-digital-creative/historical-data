"""Bounded, read-only JSON acquisition. Raw bytes and manifests are local-only."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import tempfile
from urllib.request import Request, urlopen

MAX_BYTES = 10_000_000
REGISTRY = Path(__file__).with_name("sources.json")
DEFAULT_OUT = Path(__file__).resolve().parents[2] / ".local-data" / "json-pilot"

def reject_constant(value):
    raise ValueError("Nonstandard JSON constant: " + value)

def reject_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key: " + key)
        result[key] = value
    return result

def inspect_payload(raw, kind):
    if not raw or len(raw) > MAX_BYTES:
        raise ValueError("Empty or oversized body")
    payload = json.loads(raw, parse_constant=reject_constant,
                         object_pairs_hook=reject_duplicates)
    if kind == "bitstamp_ohlc":
        if not isinstance(payload, dict) or not isinstance(payload.get("data"), dict):
            raise ValueError("Unexpected Bitstamp envelope")
        rows = payload["data"].get("ohlc")
        if not isinstance(rows, list) or not rows:
            raise ValueError("No OHLC rows")
        fields = {"timestamp", "open", "high", "low", "close", "volume"}
        if any(not isinstance(row, dict) or not fields.issubset(row) for row in rows):
            raise ValueError("Unexpected OHLC fields")
    elif kind == "stablecoin_history":
        rows = payload
        if not isinstance(rows, list) or not rows:
            raise ValueError("No stablecoin rows")
        if any(not isinstance(row, dict) or "date" not in row for row in rows):
            raise ValueError("Unexpected stablecoin fields")
    else:
        raise ValueError("Unknown source type")
    return len(rows)

def write_atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        name = stream.name
        try:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        except BaseException:
            os.unlink(name)
            raise
    try:
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)

def capture(source, out=DEFAULT_OUT, opener=urlopen):
    req = Request(source["url"], headers={
        "User-Agent": "historical-data-json-pilot/0.1",
        "Accept": "application/json",
    })
    with opener(req, timeout=25) as response:
        status = response.status
        if status != 200:
            raise ValueError("Unexpected HTTP status: " + str(status))
        raw = response.read(MAX_BYTES + 1)
        final_url = response.geturl()
        content_type = response.headers.get("Content-Type", "")
    rows = inspect_payload(raw, source["kind"])
    digest = hashlib.sha256(raw).hexdigest()
    root = Path(out) / source["id"]
    path = root / (digest + ".json")
    if path.exists():
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("Existing content-addressed artifact corrupted")
    else:
        write_atomic(path, raw)
    manifest = {
        "schema_version": 1,
        "source_id": source["id"],
        "request_url": source["url"],
        "response_url": final_url,
        "retrieved_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "http_status": status,
        "content_type": content_type,
        "sha256": digest,
        "bytes": len(raw),
        "shape_checked_rows": rows,
        "artifact": path.name,
        "validation": "JSON and basic shape only; semantic validation pending",
        "redistribution": "unreviewed; local only",
    }
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    write_atomic(root / (stamp + "." + digest + ".manifest.json"),
                 (json.dumps(manifest, indent=2) + "\n").encode())
    return manifest

def main():
    sources = json.loads(REGISTRY.read_text(encoding="utf-8"))["sources"]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=["all"] + [s["id"] for s in sources],
                        default="all")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()
    failed = False
    for source in sources:
        if args.source not in ("all", source["id"]):
            continue
        try:
            print(json.dumps(capture(source, args.out), ensure_ascii=False))
        except Exception as exc:
            failed = True
            print(json.dumps({"source_id": source["id"], "status": "failed",
                              "error_type": type(exc).__name__, "error": str(exc)}))
    return int(failed)

if __name__ == "__main__":
    raise SystemExit(main())
