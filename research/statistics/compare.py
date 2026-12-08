"""Compare matching UTC daily closes; venue differences are not assumed to be errors."""
from decimal import Decimal
import json, hashlib
from pathlib import Path
from core import mean, median, simple_returns, annualized_volatility, drawdowns

PINNED={'bitstamp':'e26cad0f5699c45ff36ad5baa2b0f4979d9bfdb08e19f24953ff3054b8ef7dc8','coinbase':'8bc3a5b632d4dcebee3f612a9a86aa207609accdcb89f30d5acb5991da519eba'}

def compare(bitstamp_path, coinbase_path):
    bp,cp=Path(bitstamp_path),Path(coinbase_path)
    br,cr=bp.read_bytes(),cp.read_bytes()
    bh,ch=hashlib.sha256(br).hexdigest(),hashlib.sha256(cr).hexdigest()
    if bh!=PINNED['bitstamp'] or ch!=PINNED['coinbase']: raise ValueError('input hash differs from pinned evidence')
    b=json.loads(br,parse_float=Decimal,parse_int=Decimal)['data']['ohlc']
    c=json.loads(cr,parse_float=Decimal,parse_int=Decimal)
    if not b or not c: raise ValueError('nonempty source series required')
    if len({int(r['timestamp']) for r in b})!=len(b): raise ValueError('duplicate Bitstamp timestamp')
    if len({int(r[0]) for r in c})!=len(c): raise ValueError('duplicate Coinbase timestamp')
    left={int(r['timestamp']):Decimal(r['close']) for r in b}
    right={int(r[0]):Decimal(r[4]) for r in c}
    common=sorted(left.keys() & right.keys())
    if not common: raise ValueError('no overlapping observations')
    d=[left[t]-right[t] for t in common]; absolute=[abs(x) for x in d]
    rel=[abs(x)/right[t] for t,x in zip(common,d)]
    mae=mean(absolute); rmse=(mean([x*x for x in d])).sqrt()
    lb=[left[t] for t in common]; rb=[right[t] for t in common]
    lr,rr=simple_returns(lb),simple_returns(rb)
    return {'method':'Bitstamp close minus Coinbase close; exact UTC daily timestamps; sample SD of simple returns annualized by sqrt(365)', 'rows':len(common), 'first_utc':common[0], 'last_utc':common[-1], 'mae_usd':str(mae), 'rmse_usd':str(rmse), 'median_absolute_deviation_usd':str(median(absolute)), 'maximum_absolute_deviation_usd':str(max(absolute)), 'mean_absolute_relative_difference':str(mean(rel)), 'p95_absolute_deviation_usd_type7':str(_q(absolute,Decimal('.95'))), 'bitstamp_annualized_volatility':str(annualized_volatility(lr,365)), 'coinbase_annualized_volatility':str(annualized_volatility(rr,365)), 'volatility_relative_difference':str(annualized_volatility(lr,365)/annualized_volatility(rr,365)-1), 'bitstamp_max_drawdown':str(min(drawdowns(lb))), 'coinbase_max_drawdown':str(min(drawdowns(rb))), 'source_sha256':{'bitstamp':bh,'coinbase':ch}, 'source_bytes':{'bitstamp':len(br),'coinbase':len(cr)}, 'limitations':'Different venues and candle construction; close-to-close is not a factual error metric; short sample cannot establish general provider sensitivity; no contemporaneous revision snapshot.'}

def _q(xs,p):
    x=sorted(xs); h=(len(x)-1)*p; lo=int(h); hi=min(lo+1,len(x)-1); return x[lo]+(h-lo)*(x[hi]-x[lo])

if __name__=='__main__':
    root=Path(__file__).resolve().parents[2]/'.local-data/json-pilot'
    b=next((root/'bitstamp-btcusd-2018-01').glob('*.json'))
    c=root/'coinbase-btcusd-2018-01/coinbase.json'
    print(json.dumps(compare(b,c),indent=2))
