import json
from pathlib import Path
from quality import replay, bitstamp_quality, stablecoin_quality

ROOT=Path(__file__).resolve().parents[2]
DATA=ROOT/'.local-data/json-pilot'
def report():
    results={}
    expected={'bitstamp-btcusd-2018-01':'e26cad0f5699c45ff36ad5baa2b0f4979d9bfdb08e19f24953ff3054b8ef7dc8','defillama-stablecoin-history':'47f152c72d93732cd2bb3495ffdac41d7764851c75e7f2ba0bd05b9ea42341f0'}
    for source in expected:
        folder=DATA/source
        manifests=list(folder.glob(f'*.{expected[source]}.manifest.json'))
        if len(manifests)!=1: raise RuntimeError(f'expected exactly one pinned manifest for {source}; found {len(manifests)}')
        m=json.loads(manifests[0].read_text())
        raw=(folder/m['artifact']).read_bytes()
        results[source]={'evidence':replay(raw,m)}
        obj=json.loads(raw)
        results[source]['quality']=bitstamp_quality(obj) if source.startswith('bitstamp') else stablecoin_quality(obj)
        if results[source]['quality']['errors']: raise ValueError(f"quality gate failed for {source}: {results[source]['quality']['errors']}")
    return results
if __name__=='__main__':
    out=report(); print(json.dumps(out,indent=2))
