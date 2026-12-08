import unittest
from decimal import Decimal as D
from core import mean,median,quantile,variance,stdev,simple_returns,cumulative_return,drawdowns,log_returns,rolling_mean,covariance,correlation,annualized_volatility

class ReferenceTests(unittest.TestCase):
 def test_exact_reference_values(self):
  self.assertEqual(mean([1,2,3]),D(2)); self.assertEqual(median([1,4,2,3]),D('2.5'))
  self.assertEqual(quantile([1,2,3,4],D('.25')),D('1.75'))
  self.assertEqual(variance([1,2,3]),D(2)/D(3)); self.assertEqual(variance([1,2,3],True),D(1))
  self.assertEqual(simple_returns([100,110,99]),[D('.1'),D('-.1')])
  self.assertEqual(cumulative_return([D('.1'),D('-.1')]),D('-.01'))
  self.assertEqual(drawdowns([100,120,90,130]),[D(0),D(0),D('-.25'),D(0)])
  self.assertEqual(rolling_mean([1,2,3,4],2),[D('1.5'),D('2.5'),D('3.5')])
  self.assertEqual(covariance([1,2,3],[2,4,6]),D(4)/D(3))
  self.assertEqual(correlation([1,2,3],[2,4,6]),D(1))
  self.assertAlmostEqual(float(log_returns([1,2])[0]),__import__('math').log(2),places=14)
  self.assertAlmostEqual(float(annualized_volatility([D('-.1'),D('.1')],252)),float(__import__('statistics').stdev([-.1,.1])*(252**.5)),14)
 def test_bad_boundaries(self):
  for values in ([],[D('NaN')]):
   with self.assertRaises(ValueError): mean(values)
  with self.assertRaises(ValueError): variance([1],True)
  with self.assertRaises(ValueError): quantile([1,2],1.1)
  with self.assertRaises(ValueError): simple_returns([1,0])
  with self.assertRaises(ValueError): cumulative_return([-1.01])
  with self.assertRaises(ValueError): rolling_mean([1],0)
  with self.assertRaises(ValueError): correlation([1,1],[2,3])

 def test_independent_stdlib_numpy_scipy(self):
  import statistics, numpy as np
  from scipy import stats
  xs=[D('1.1'),D('2.2'),D('5.7'),D('4.3')]
  self.assertAlmostEqual(float(mean(xs)),statistics.mean(map(float,xs)),14)
  self.assertAlmostEqual(float(variance(xs,True)),statistics.variance(map(float,xs)),13)
  self.assertAlmostEqual(float(stdev(xs)),float(np.std(list(map(float,xs)),ddof=0)),13)
  self.assertAlmostEqual(float(correlation(xs,[2,4,3,8])),float(stats.pearsonr(list(map(float,xs)),[2,4,3,8]).statistic),13)

if __name__=='__main__': unittest.main()
