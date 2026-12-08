"""Small Decimal reference statistics. Population/sample conventions are explicit."""
from decimal import Decimal, localcontext
from math import prod

def _xs(values):
    x=[v if isinstance(v,Decimal) else Decimal(str(v)) for v in values]
    if not x: raise ValueError('at least one observation required')
    if any(not v.is_finite() for v in x): raise ValueError('finite observations required')
    return x

def mean(values):
    x=_xs(values); return sum(x,Decimal(0))/len(x)

def median(values):
    x=sorted(_xs(values)); n=len(x); m=n//2
    return x[m] if n%2 else (x[m-1]+x[m])/2

def quantile(values, probability):
    """Linear interpolation at h=(n-1)p (Hyndman-Fan type 7)."""
    x=sorted(_xs(values)); p=Decimal(str(probability))
    if not 0<=p<=1: raise ValueError('probability must be in [0,1]')
    h=(len(x)-1)*p; lo=int(h); hi=min(lo+1,len(x)-1)
    return x[lo]+(h-lo)*(x[hi]-x[lo])

def variance(values, sample=False):
    x=_xs(values); n=len(x)-(1 if sample else 0)
    if n<=0: raise ValueError('insufficient observations for sample variance')
    m=mean(x)
    return sum(((v-m)**2 for v in x),Decimal(0))/n

def stdev(values, sample=False):
    return variance(values,sample).sqrt()

def simple_returns(prices):
    x=_xs(prices)
    if any(v<=0 for v in x): raise ValueError('prices must be positive')
    return [b/a-1 for a,b in zip(x,x[1:])]

def cumulative_return(returns):
    x=_xs(returns)
    if any(v < -1 for v in x): raise ValueError('return cannot be below -100%')
    wealth=Decimal(1)
    for r in x: wealth*=1+r
    return wealth-1

def drawdowns(prices):
    x=_xs(prices)
    if any(v<=0 for v in x): raise ValueError('prices must be positive')
    peak=x[0]; out=[]
    for p in x:
        peak=max(peak,p); out.append(p/peak-1)
    return out
