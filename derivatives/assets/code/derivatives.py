"""衍生商品教學：連續利率、年化波動率、時間以年計；無市場資料依賴。"""
from dataclasses import dataclass, asdict
import math
import numpy as np
from scipy.special import ndtr


def _inputs(S, K, r, sigma, T, dividend=0):
    if not all(np.isfinite(x) for x in (S, K, r, sigma, T, dividend)):
        raise ValueError('參數必須有限')
    if S < 0 or K <= 0 or sigma < 0 or T < 0:
        raise ValueError('需要 S>=0、K>0、sigma>=0、T>=0')


def _kind(kind):
    if kind not in ('call', 'put'):
        raise ValueError('kind 必須是 call 或 put')


def payoff(s, K, kind='call'):
    _kind(kind)
    s = np.asarray(s)
    return np.maximum(s-K if kind == 'call' else K-s, 0)


def bs_price(S, K, r, sigma, T, kind='call', dividend=0):
    """歐式 BSM，含零時間、零波動及零股價邊界。"""
    _inputs(S, K, r, sigma, T, dividend)
    _kind(kind)
    A, B = S*np.exp(-dividend*T), K*np.exp(-r*T)
    if T == 0 or sigma == 0 or S == 0:
        return float(max(A-B, 0) if kind == 'call' else max(B-A, 0))
    d1 = (np.log(S/K)+(r-dividend+sigma*sigma/2)*T)/(sigma*np.sqrt(T))
    d2 = d1-sigma*np.sqrt(T)
    return float(A*ndtr(d1)-B*ndtr(d2) if kind == 'call'
                 else B*ndtr(-d2)-A*ndtr(-d1))


def greeks(S, K, r, sigma, T, kind='call', dividend=0):
    """Theta 為日曆時間年度值；Vega/Rho 為參數增加 1 的單位。"""
    _inputs(S,K,r,sigma,T,dividend); _kind(kind)
    if min(S, sigma, T) <= 0:
        raise ValueError('平滑 Greeks 需要 S、sigma、T > 0')
    root = np.sqrt(T)
    d1=(np.log(S/K)+(r-dividend+sigma*sigma/2)*T)/(sigma*root)
    d2=d1-sigma*root
    A=S*np.exp(-dividend*T); B=K*np.exp(-r*T)
    phi=np.exp(-d1*d1/2)/np.sqrt(2*np.pi)
    gamma=np.exp(-dividend*T)*phi/(S*sigma*root)
    vega=A*phi*root
    common=-A*phi*sigma/(2*root)
    if kind=='call':
        delta=np.exp(-dividend*T)*ndtr(d1)
        theta=common+dividend*A*ndtr(d1)-r*B*ndtr(d2)
        rho=T*B*ndtr(d2)
    else:
        delta=np.exp(-dividend*T)*(ndtr(d1)-1)
        theta=common-dividend*A*ndtr(-d1)+r*B*ndtr(-d2)
        rho=-T*B*ndtr(-d2)
    return dict(delta=float(delta),gamma=float(gamma),vega=float(vega),
                theta=float(theta),rho=float(rho))


def binomial(S,K,r,sigma,T,steps=200,kind='call',american=False,dividend=0):
    """CRR 倒推；只保存下一欄。零波動美式在指定網格比較確定履約值。"""
    _inputs(S,K,r,sigma,T,dividend); _kind(kind)
    if not isinstance(steps,(int,np.integer)) or steps<1:
        raise ValueError('steps 必須是正整數')
    if T==0: return float(payoff(S,K,kind))
    if sigma==0 or S==0:
        times=np.linspace(0,T,steps+1) if american else np.array([T])
        return float(np.max(np.exp(-r*times)*payoff(S*np.exp((r-dividend)*times),K,kind)))
    h=T/steps; u=np.exp(sigma*np.sqrt(h)); d=1/u
    q=(np.exp((r-dividend)*h)-d)/(u-d)
    if not 0<q<1: raise ValueError('此網格不滿足無套利條件，請增加步數')
    i=np.arange(steps+1)
    values=payoff(S*np.exp((steps-2*i)*np.log(u)),K,kind)
    for j in range(steps-1,-1,-1):
        values=np.exp(-r*h)*(q*values[:-1]+(1-q)*values[1:])
        if american:
            prices=S*np.exp((j-2*np.arange(j+1))*np.log(u))
            values=np.maximum(values,payoff(prices,K,kind))
    return float(values[0])


def implied_vol(price,S,K,r,T,kind='call',dividend=0,tol=1e-10):
    """有括根保護的 Newton 法。邊界價格的解為零或無有限解。"""
    _inputs(S,K,r,0,T,dividend); _kind(kind)
    if not np.isfinite(price) or S<=0 or T<=0:
        raise ValueError('反解需要有限價格與 S,T>0')
    A=S*np.exp(-dividend*T); B=K*np.exp(-r*T)
    lower=max(A-B,0) if kind=='call' else max(B-A,0)
    upper=A if kind=='call' else B
    if price<lower or price>=upper: raise ValueError('價格不在有限隱含波動率範圍')
    if price==lower: return 0.0
    lo=0.; hi=0.5
    while bs_price(S,K,r,hi,T,kind,dividend)<price:
        hi*=2
        if hi>1024: raise ValueError('未能括住根')
    x=(lo+hi)/2
    for _ in range(200):
        f=bs_price(S,K,r,x,T,kind,dividend)-price
        if abs(f)<tol: return float(x)
        if f>0: hi=x
        else: lo=x
        v=greeks(S,K,r,x,T,kind,dividend)['vega']
        candidate=x-f/v if v>1e-14 else math.nan
        x=candidate if lo<candidate<hi else (lo+hi)/2
    raise RuntimeError('求根未收斂')


@dataclass
class Estimate:
    value: float
    se: float
    independent_units: int
    @property
    def ci95(self): return (self.value-1.96*self.se,self.value+1.96*self.se)


def estimate(y):
    y=np.asarray(y,dtype=float)
    if y.ndim!=1 or len(y)<2 or not np.isfinite(y).all():
        raise ValueError('需要至少兩個有限的一維獨立估計單位')
    return Estimate(float(y.mean()),float(y.std(ddof=1)/np.sqrt(len(y))),len(y))


def terminal(S,r,sigma,T,z,dividend=0):
    return S*np.exp((r-dividend-sigma*sigma/2)*T+sigma*np.sqrt(T)*np.asarray(z))


def gbm_paths(S,r,sigma,T,z,dividend=0):
    """z.shape=(路徑數,時間步數)，輸出另含 S0 欄。"""
    _inputs(S,1,r,sigma,T,dividend)
    z=np.asarray(z,dtype=float)
    if z.ndim!=2 or z.shape[1]<1 or not np.isfinite(z).all():
        raise ValueError('z 必須是有限的二維陣列')
    h=T/z.shape[1]
    increments=(r-dividend-sigma*sigma/2)*h+sigma*np.sqrt(h)*z
    return np.column_stack((np.full(len(z),S),S*np.exp(np.cumsum(increments,axis=1))))


def mc_call(S,K,r,sigma,T,samples=100000,seed=8,method='plain',dividend=0):
    """antithetic 的 samples 指配對數，每對做兩次 payoff 評估。"""
    _inputs(S,K,r,sigma,T,dividend)
    rng=np.random.default_rng(seed)
    z=rng.standard_normal(samples)
    def y(z): return np.exp(-r*T)*payoff(terminal(S,r,sigma,T,z,dividend),K)
    if method=='plain': return estimate(y(z))
    if method=='antithetic': return estimate((y(z)+y(-z))/2)
    if method=='control':
        pilot=rng.standard_normal(max(1000,samples//10))
        xp=np.exp(-r*T)*terminal(S,r,sigma,T,pilot,dividend)
        yp=y(pilot)
        variance=xp.var(ddof=1)
        b=np.cov(xp,yp,ddof=1)[0,1]/variance if variance>0 else 0.
        x=np.exp(-r*T)*terminal(S,r,sigma,T,z,dividend)
        return estimate(y(z)-b*(x-S*np.exp(-dividend*T)))
    raise ValueError('method 必須是 plain、antithetic 或 control')


def mc_greeks(S,K,r,sigma,T,samples=100000,seed=8,bump=1e-4,dividend=0):
    _inputs(S,K,r,sigma,T,dividend)
    if S<=bump or sigma<=bump or T<=0 or bump<=0:
        raise ValueError('需要 S、sigma > bump > 0 且 T > 0')
    z=np.random.default_rng(seed).standard_normal(samples)
    disc=np.exp(-r*T)
    def y(s,v): return disc*payoff(terminal(s,r,v,T,z,dividend),K)
    st=terminal(S,r,sigma,T,z,dividend)
    return {
        'delta_crn':estimate((y(S+bump,sigma)-y(S-bump,sigma))/(2*bump)),
        'vega_crn':estimate((y(S,sigma+bump)-y(S,sigma-bump))/(2*bump)),
        'delta_pathwise':estimate(disc*(st>K)*st/S),
        'vega_pathwise':estimate(disc*(st>K)*st*(-sigma*T+np.sqrt(T)*z)),
        'delta_likelihood':estimate(disc*payoff(st,K)*z/(S*sigma*np.sqrt(T)))
    }


def exotic_payoffs(paths,K,barrier=None):
    """算術平均不含 S0；極值含 S0；所有契約採輸入網格的離散監控。"""
    paths=np.asarray(paths)
    if paths.ndim!=2 or paths.shape[1]<2: raise ValueError('需要含 S0 的路徑矩陣')
    avg=paths[:,1:].mean(axis=1); st=paths[:,-1]
    low=paths.min(axis=1); high=paths.max(axis=1)
    result={'asian_price_call':np.maximum(avg-K,0),
            'asian_price_put':np.maximum(K-avg,0),
            'asian_strike_call':np.maximum(st-avg,0),
            'asian_strike_put':np.maximum(avg-st,0),
            'lookback_float_call':st-low,'lookback_float_put':high-st,
            'lookback_fixed_call':np.maximum(high-K,0),
            'lookback_fixed_put':np.maximum(K-low,0)}
    if barrier is not None:
        result['up_out_discrete_call']=np.maximum(st-K,0)*(high<barrier)
    return result


def strategies(s, strikes=(80,90,100,110)):
    """到期報酬，未扣初始成本；蝶式使用前三個等距履約價。"""
    s=np.asarray(s); k1,k2,k3,k4=strikes
    if not k1<k2<k3<k4: raise ValueError('履約價需遞增')
    if not np.allclose(np.diff(strikes),k2-k1): raise ValueError('此策略組的蝶式與禿鷹式需要等距履約價')
    c=[payoff(s,k) for k in strikes]; p=[payoff(s,k,'put') for k in strikes]
    return {'covered_call':s-c[1],'protective_put':s+p[1],
            'bull_call':c[0]-c[2],'bull_put':p[0]-p[2],
            'bear_put':p[2]-p[0],'straddle':c[1]+p[1],
            'strangle':p[0]+c[2],'strip':c[1]+2*p[1],
            'strap':2*c[1]+p[1],'collar_stock':s+p[0]-c[2],
            'butterfly':c[0]-2*c[1]+c[2],
            'condor':c[0]-c[1]-c[2]+c[3],
            'box':c[0]-p[0]-c[2]+p[2],'ratio':c[0]-2*c[2]}


def digital_call(S,K,r,sigma,T,dividend=0):
    _inputs(S,K,r,sigma,T,dividend)
    if T==0 or sigma==0 or S==0:
        return float(np.exp(-r*T)*(S*np.exp((r-dividend)*T)>K))
    d2=(np.log(S/K)+(r-dividend-sigma*sigma/2)*T)/(sigma*np.sqrt(T))
    return float(np.exp(-r*T)*ndtr(d2))


def stairway(s,low,high,n):
    if high<=low or not isinstance(n,int) or n<1: raise ValueError('無效階梯參數')
    h=(high-low)/n; strikes=low+h*np.arange(1,n+1)
    return h*np.sum(np.asarray(s)[...,None]>strikes,axis=-1)


def stairway_price(S,low,high,r,sigma,T,n,dividend=0):
    if high<=low or not isinstance(n,int) or n<1: raise ValueError('無效階梯參數')
    h=(high-low)/n
    return h*sum(digital_call(S,low+i*h,r,sigma,T,dividend) for i in range(1,n+1))


if __name__=='__main__':
    print('BSM:',bs_price(100,100,.05,.2,1))
    print('Greeks:',greeks(100,100,.05,.2,1))
    print('CRR:',binomial(100,100,.05,.2,1,steps=1000))
    for method in ('plain','antithetic','control'):
        result=mc_call(100,100,.05,.2,1,method=method)
        print(method,asdict(result),'95% CI:',result.ci95)
