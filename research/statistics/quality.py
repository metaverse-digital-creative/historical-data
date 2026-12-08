"""Independent structural and arithmetic checks for the first JSON pilot."""
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import hashlib
import json


def replay(raw: bytes, manifest: dict) -> dict:
    """Verify content-addressed evidence; byte length and SHA-256 are exact."""
    digest = hashlib.sha256(raw).hexdigest()
    if not isinstance(manifest, dict) or not {"bytes", "sha256", "artifact"} <= manifest.keys():
        raise ValueError("incomplete manifest")
    payload = json.loads(raw, parse_float=Decimal, parse_int=Decimal,
                         parse_constant=lambda x: (_ for _ in ()).throw(ValueError("nonstandard JSON number")),
                         object_pairs_hook=_unique_pairs)
    if len(raw) != manifest["bytes"] or digest != manifest["sha256"]:
        raise ValueError("artifact differs from manifest")
    if manifest["artifact"] != digest + ".json": raise ValueError("artifact name does not match content hash")
    rows = payload.get("data", {}).get("ohlc") if isinstance(payload, dict) else payload
    if not isinstance(rows, list): raise ValueError("unexpected payload shape")
    return {"sha256": digest, "bytes": len(raw), "rows": len(rows)}

def _unique_pairs(pairs):
    result={}
    for key,value in pairs:
        if key in result: raise ValueError("duplicate JSON key")
        result[key]=value
    return result


def bitstamp_quality(payload: dict) -> dict:
    rows = payload.get("data",{}).get("ohlc")
    if not isinstance(rows,list) or not rows: raise ValueError("nonempty OHLC list required")
    errors, timestamps = [], []
    for i, row in enumerate(rows):
        try:
            if not isinstance(row,dict): raise ValueError("row must be object")
            ts = int(row["timestamp"])
            if str(ts) != str(row["timestamp"]): raise ValueError("timestamp must be integer seconds")
            values = {k: Decimal(row[k]) for k in ("open", "high", "low", "close", "volume")}
            if ts % 86400: errors.append(f"row {i}: timestamp not UTC-day aligned")
            if values["low"] > min(values["open"], values["close"]) or values["high"] < max(values["open"], values["close"]) or values["low"] > values["high"]: errors.append(f"row {i}: OHLC bounds")
            if any(not v.is_finite() or v < 0 for v in values.values()): errors.append(f"row {i}: non-finite or negative value")
            if ts in timestamps: errors.append(f"row {i}: duplicate timestamp")
            timestamps.append(ts)
        except (KeyError, ValueError, InvalidOperation): errors.append(f"row {i}: malformed field")
    gaps = [((b-a)//86400) for a,b in zip(timestamps,timestamps[1:]) if b-a != 86400]
    if timestamps != sorted(timestamps): errors.append("timestamps not strictly increasing")
    return {"pair": payload["data"].get("pair"), "rows": len(rows), "first_utc": datetime.fromtimestamp(min(timestamps), timezone.utc).isoformat(), "last_utc": datetime.fromtimestamp(max(timestamps), timezone.utc).isoformat(), "duplicate_timestamps": len(timestamps)-len(set(timestamps)), "non_daily_steps_days": gaps, "errors": errors, "complete_candle_proven": False}


def stablecoin_quality(rows: list) -> dict:
    if not isinstance(rows,list) or not rows: raise ValueError("nonempty rows required")
    dates, errors = [], []
    for i,row in enumerate(rows):
        try:
            if not isinstance(row,dict): raise ValueError("row must be object")
            date=int(row["date"])
            if str(date)!=str(row["date"]): raise ValueError("date must be integer seconds")
            if date in dates: errors.append(f"row {i}: duplicate date")
            dates.append(date)
            for metric in ("totalCirculating", "totalCirculatingUSD"):
                for key,value in row.get(metric,{}).items():
                    v=Decimal(str(value))
                    if not v.is_finite() or v < 0: errors.append(f"row {i}: invalid {metric}.{key}")
        except (KeyError, ValueError, InvalidOperation): errors.append(f"row {i}: invalid date or value")
    return {"rows":len(rows),"first_utc":datetime.fromtimestamp(min(dates),timezone.utc).isoformat(),"last_utc":datetime.fromtimestamp(max(dates),timezone.utc).isoformat(),"duplicate_dates":len(dates)-len(set(dates)),"non_increasing_dates":sum(b<=a for a,b in zip(dates,dates[1:])),"errors":errors,"daily_completeness_assumed":False}
