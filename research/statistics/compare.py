"""Compare matching UTC daily closes; venue differences are not assumed to be errors."""
from decimal import Decimal
import json, hashlib
from pathlib import Path
from core import mean, median

def compare(bitstamp_path, coinbase_path):
    b=json.loads(Path(bitstamp_path).read_bytes(),parse_float=Decimal,parse_int=Decimal)['data']['ohlc']
    c=json.loads(Path(coinbase_path).read_bytes(),parse_float=Decimal,parse_int=Decimal)
    left={int(r['timestamp']):Decimal(r['close']) for r in b}
    right={int(r[0]):Decimal(r[4]) for r in c}
    common=sorted(left.keys() & right.keys())
    d=[left[t]-right[t] for t in common]; absolute=[abs(x) for x in d]
    rel=[abs(x)/right[t] for t,x in zip(common,d)]
    mae=mean(absolute); rmse=(mean([x*x for x in d])).sqrt()
    return {'method':'Bitstamp close minus Coinbase close; matched exact UTC daily open timestamps', 'rows':len(common), 'first_utc':common[0], 'last_utc':common[-1], 'mae_usd':str(mae), 'rmse_usd':str(rmse), 'median_absolute_deviation_usd':str(median(absolute)), 'maximum_absolute_deviation_usd':str(max(absolute)), 'mean_absolute_relative_difference':str(mean(rel)), 'p95_absolute_deviation_usd_type7':str(_q(absolute,Decimal('.95'))), 'source_sha256':hashlib.sha256(Path(coinbase_path).read_bytes()).hexdigest(), 'source_bytes':Path(coinbase_path).stat().st_size, 'limitations':'Different venues and candle construction; close-to-close is not a factual error metric; no contemporaneous revision snapshot.'}

def _q(xs,p):
    x=sorted(xs); h=(len(x)-1)*p; lo=int(h); hi=min(lo+1,len(x)-1); return x[lo]+(h-lo)*(x[hi]-x[lo])

if __name__=='__main__':
    root=Path(__file__).resolve().parents[2]/'.local-data/json-pilot'
    b=next((root/'bitstamp-btcusd-2018-01').glob('*.json'))
    c=root/'coinbase-btcusd-2018-01/coinbase.json'
    print(json.dumps(compare(b,c),indent=2))
