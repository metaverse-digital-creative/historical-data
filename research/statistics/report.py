import json
from pathlib import Path
from quality import replay, bitstamp_quality, stablecoin_quality

ROOT=Path(__file__).resolve().parents[2]
DATA=ROOT/'.local-data/json-pilot'
def report():
    results={}
    for source in ('bitstamp-btcusd-2018-01','defillama-stablecoin-history'):
        folder=DATA/source
        manifests=sorted(folder.glob('*.manifest.json'))
        m=json.loads(manifests[-1].read_text())
        raw=(folder/m['artifact']).read_bytes()
        results[source]={'evidence':replay(raw,m)}
        obj=json.loads(raw)
        results[source]['quality']=bitstamp_quality(obj) if source.startswith('bitstamp') else stablecoin_quality(obj)
    return results
if __name__=='__main__':
    out=report(); print(json.dumps(out,indent=2))
