"""Small Decimal reference statistics. Population/sample conventions are explicit."""
from decimal import Decimal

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

def log_returns(prices):
    """Natural log price ratios; Decimal.ln rounds under the active context."""
    x=_xs(prices)
    if any(v<=0 for v in x): raise ValueError('prices must be positive')
    return [(b/a).ln() for a,b in zip(x,x[1:])]

def rolling_mean(values, window):
    x=_xs(values)
    if not isinstance(window,int) or window<=0 or window>len(x): raise ValueError('window must be integer in [1,n]')
    return [mean(x[i:i+window]) for i in range(len(x)-window+1)]

def covariance(x, y, sample=False):
    a,b=_xs(x),_xs(y)
    if len(a)!=len(b): raise ValueError('paired series must have equal length')
    n=len(a)-(1 if sample else 0)
    if n<=0: raise ValueError('insufficient observations')
    ma,mb=mean(a),mean(b)
    return sum(((u-ma)*(v-mb) for u,v in zip(a,b)),Decimal(0))/n

def correlation(x,y):
    c=covariance(x,y)
    denom=stdev(x)*stdev(y)
    if denom==0: raise ValueError('correlation undefined for constant series')
    return c/denom

def annualized_volatility(returns, periods_per_year, sample=True):
    if not isinstance(periods_per_year,int) or periods_per_year<=0: raise ValueError('positive integer periods_per_year required')
    return stdev(returns,sample)*Decimal(periods_per_year).sqrt()
