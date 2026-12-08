import json, unittest
from quality import replay, bitstamp_quality, stablecoin_quality

class QualityTests(unittest.TestCase):
 def test_replay_independent_hash_and_size(self):
  raw=b'{"data":{"ohlc":[]}}'; import hashlib
  digest=hashlib.sha256(raw).hexdigest(); m={'bytes':len(raw),'sha256':digest,'artifact':digest+'.json'}
  self.assertEqual(replay(raw,m)['rows'],0)
  m['bytes']+=1
  with self.assertRaises(ValueError): replay(raw,m)
 def test_ohlc_bounds_and_midnight_alignment(self):
  p={'data':{'pair':'BTC/USD','ohlc':[{'timestamp':'86400','open':'2','high':'3','low':'1','close':'2','volume':'0'}]}}
  self.assertEqual(bitstamp_quality(p)['errors'],[])
  p['data']['ohlc'][0]['high']='1'
  self.assertTrue(bitstamp_quality(p)['errors'])
 def test_stablecoin_negative_rejected(self):
  self.assertTrue(stablecoin_quality([{'date':'0','totalCirculating':{'peggedUSD':-1}}])['errors'])

if __name__=='__main__': unittest.main()
