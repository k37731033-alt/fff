"""H172~175 (12/4 연구원) — 야후 일봉(curl chart API: SOXX SOXL 000660.KS MU ^SOX ^VIX, 2000~2026-12-03) + Twelve Data SOXL 30분봉(2024-12~2026-12-03).
파일을 이어 붙인 것: load.py / t173_174.py(173) / t174.py(174) / t175.py(175, MU 실적일 = lab/t_earn_dates.csv SEC 8-K 2.02) / t172d.py·t172i.py(172).
"""
# ===== load.py =====
import json,pandas as pd,numpy as np
D='/tmp/claude-0/-home-claude-fff/b7fc3e7a-a445-55dc-93ac-da637de1b8cb/scratchpad/data/'
def load(n):
    j=json.load(open(D+n+'.json'))['chart']['result'][0]
    tz=j['meta']['exchangeTimezoneName']
    q=j['indicators']['quote'][0]; adj=j['indicators'].get('adjclose',[{}])[0].get('adjclose')
    idx=pd.to_datetime(j['timestamp'],unit='s',utc=True).tz_convert(tz).date
    df=pd.DataFrame({'o':q['open'],'h':q['high'],'l':q['low'],'c':q['close']},index=pd.to_datetime(idx)).dropna()
    df=df[~df.index.duplicated(keep='last')]
    return df
# ===== t173_174.py =====
from load import *
rng=np.random.default_rng(0)
def boot_diff(x,base,n=10000):
    x=np.asarray(x);b=np.asarray(base)
    d=[rng.choice(x,len(x)).mean()-rng.choice(b,len(b)).mean() for _ in range(n)]
    return np.percentile(d,[5,95])
def episodes(dates,gap=5,allidx=None):
    out=[];last=-99
    for i in dates:
        if i-last>gap: out.append(i)
        last=i
    return out
vix=load('5EVIX').c
for name in ['5ESOX','SOXX']:
    d=load(name); r=d.c.pct_change(); nxt=r.shift(-1); nxto=(d.o.shift(-1)/d.c-1); nxtoc=(d.c.shift(-1)/d.o.shift(-1)-1)
    v=vix.reindex(d.index)
    sig=(r<=-0.05)
    idx=np.where(sig.values)[0]; idx=idx[idx<len(d)-1]
    ep=episodes(idx)
    base=nxt.dropna().values
    print('====',name,'≤-5% days',len(idx),'episodes',len(ep))
    for lab,sel in [('all',idx),('VIX>=30',[i for i in idx if v.iloc[i]>=30]),('VIX<30',[i for i in idx if v.iloc[i]<30]),('2010~',[i for i in idx if d.index[i].year>=2010]),('2026',[i for i in idx if d.index[i].year==2026]),('2010~VIX<30',[i for i in idx if d.index[i].year>=2010 and v.iloc[i]<30])]:
        x=nxt.iloc[sel].values
        if len(x)<3: print(lab,len(x)); continue
        lo,hi=boot_diff(x,base)
        print(f"{lab:12s} n={len(x):3d} up={np.mean(x>0):.0%} mean={x.mean():+.2%} med={np.median(x):+.2%} worst={x.min():+.1%} | diff90=[{lo:+.2%},{hi:+.2%}] base={base.mean():+.2%} up{np.mean(base>0):.0%} | gap>0 {np.mean(nxto.iloc[sel]>0):.0%} o->c up {np.mean(nxtoc.iloc[sel]>0):.0%} mean {nxtoc.iloc[sel].mean():+.2%}")
    # episodes only
    x=nxt.iloc[ep].values; lo,hi=boot_diff(x,base)
    print(f"episodes-only n={len(x)} up={np.mean(x>0):.0%} mean={x.mean():+.2%} diff90=[{lo:+.2%},{hi:+.2%}]")
    # 2026 list
    print([ (d.index[i].date().isoformat(), round(r.iloc[i]*100,1), round(nxt.iloc[i]*100,1), round(v.iloc[i],1)) for i in idx if d.index[i].year==2026])
# ===== t174.py =====
from load import *
from math import log,sqrt,exp,erf
rng=np.random.default_rng(1)
N=lambda x:0.5*(1+erf(x/sqrt(2)))
def bsput(S,K,T,s):
    if T<=0: return max(K-S,0)
    d1=(log(S/K)+0.5*s*s*T)/(s*sqrt(T)); d2=d1-s*sqrt(T)
    return K*N(-d2)-S*N(-d1)
def boot(a,b,n=5000):
    a=np.asarray(a,float);b=np.asarray(b,float)
    d=[rng.choice(a,len(a)).mean()-rng.choice(b,len(b)).mean() for _ in range(n)]
    return np.percentile(d,[5,95])
for name,thr in [('5ESOX',0.15),('SOXX',0.15),('SOXX',0.12)]:
    d=load(name); c=d.c.values; l=d.l.values; n=len(d)
    r=np.diff(np.log(c),prepend=np.nan); rv=pd.Series(r).rolling(20).std().values*sqrt(252)
    peak=pd.Series(c).cummax().values  # all-time-high drawdown (proxy)
    pk252=pd.Series(c).rolling(252,min_periods=60).max().values
    dd=c/pk252-1
    ret5=np.r_[np.full(5,np.nan),c[5:]/c[:-5]-1]
    rows=[]
    for i in range(25,n-11):
        dip5=(l[i+1:i+11].min()/c[i]-1)
        # model put 10 trading days ATM, IV=RV20, +40% TP else exit day9
        s=rv[i]; 
        if not s>0: continue
        p0=bsput(c[i],c[i],10/252,s); out=None
        for k in range(1,10):
            # check TP using low intraday price approx
            pl=bsput(l[i+k],c[i],(10-k)/252,s)
            if pl>=1.4*p0: out=0.40; break
        if out is None: out=bsput(c[i+9],c[i],1/252,s)/p0-1
        rows.append((i,ret5[i],dd[i],rv[i],dip5<=-0.05,dip5<=-0.10,c[i+10]/c[i]-1,out-0.08))
    R=pd.DataFrame(rows,columns=['i','r5','dd','rv','d5','d10','f10','put'])
    sig=R[(R.r5>=thr)&(R.dd<=-0.25)]
    # episodes: drop within 10 days
    keep=[];last=-99
    for i in sig.i:
        if i-last>10: keep.append(i)
        last=i
    E=R[R.i.isin(keep)]
    regime=R[(R.dd<=-0.25)]
    lo,hi=np.nanpercentile(sig.rv,[10,90]) if len(sig) else (0,9)
    reg2=regime[(regime.rv>=lo)&(regime.rv<=hi)]
    print('====',name,'5d>=',thr,'signal days',len(sig),'episodes',len(E),'rv band',round(lo,2),round(hi,2))
    for lab,X in [('episodes',E),('all sig days',sig),('regime dd<=-25%',regime),('regime+rv band',reg2),('all days',R)]:
        print(f"{lab:16s} n={len(X):5d} dip5%={X.d5.mean():.0%} dip10%={X.d10.mean():.0%} f10 up={np.mean(X.f10>0):.0%} med={X.f10.median():+.1%} put mean={X.put.mean():+.1%} med={X.put.median():+.1%} win={np.mean(X.put>0):.0%}")
    for col in ['d5','d10','put']:
        a,b=boot(E[col].astype(float),reg2[col].astype(float)); print(f"  episodes vs regime+rv {col}: diff90 [{a:+.2f},{b:+.2f}]")
    print('  recent eps:',[(load(name).index[i].date().isoformat(), bool(R.set_index('i').loc[i,'d5']), round(R.set_index('i').loc[i,'put'],2)) for i in keep[-6:]])
# ===== t175.py =====
from load import *
rng=np.random.default_rng(2)
dates="""2010-03-31 2010-06-28 2010-10-07 2010-12-22 2011-03-23 2011-06-23 2011-09-29 2011-12-21 2012-03-29 2012-06-20 2012-09-27 2012-12-20 2013-03-21 2013-06-19 2013-10-10 2014-01-07 2014-04-03 2014-06-23 2014-09-25 2015-01-06 2015-04-01 2015-06-25 2015-10-01 2015-12-22 2016-03-30 2016-06-30 2016-10-04 2016-12-21 2017-03-23 2017-06-29 2017-09-26 2017-12-19 2018-03-22 2018-06-20 2018-09-20 2018-12-18 2019-03-20 2019-06-25 2019-09-26 2019-12-18 2020-03-25 2020-06-29 2020-09-29 2021-01-07 2021-03-31 2021-06-30 2021-09-28 2021-12-20 2022-03-29 2022-06-30 2022-09-29 2022-12-21 2023-03-28 2023-06-28 2023-09-27 2023-12-20 2024-03-20 2024-06-26 2024-09-25 2024-12-18 2025-03-20 2025-06-25 2025-09-23 2025-12-17 2026-03-18 2026-06-24 2026-09-30""".split()
d=load('MU'); c=d.c; idx=d.index
def boot(a,b,n=10000):
    a=np.asarray(a);b=np.asarray(b);return np.percentile([rng.choice(a,len(a)).mean()-rng.choice(b,len(b)).mean() for _ in range(n)],[5,95])
r10=(c/c.shift(10)-1); r5=(c/c.shift(5)-1); n1=c.shift(-1)/c-1
pre5=c.shift(10)/c.shift(15)-1  # 5-day return ending at run-up start
rows=[]
for s in dates:
    t=pd.Timestamp(s)
    if t not in idx: print('missing',s); continue
    i=idx.get_loc(t)
    rows.append(dict(d=s,r10=r10.iloc[i],r5=r5.iloc[i],n1=n1.iloc[i],pre=c.iloc[i-10]/c.iloc[i-15]-1))
R=pd.DataFrame(rows)
base10=r10[idx>=pd.Timestamp('2010-01-01')].dropna(); base5=r5[idx>='2010-01-01'].dropna(); b1=n1[idx>='2010-01-01'].dropna()
for col,b in [('r10',base10),('r5',base5),('n1',b1)]:
    x=R[col].dropna(); lo,hi=boot(x,b)
    print(f"{col}: n={len(x)} mean={x.mean():+.2%} med={x.median():+.2%} up={np.mean(x>0):.0%} worst={x.min():+.1%} | base mean={b.mean():+.2%} up={np.mean(b>0):.0%} | diff90 [{lo:+.2%},{hi:+.2%}]")
    for lab,X in [('2016~',R[R.d>='2016'][col]),('last10',R[col].iloc[-10:]),('recent30%',R[col].iloc[-int(len(R)*.3):])]:
        print(f"   {lab}: n={len(X)} mean={X.mean():+.2%} up={np.mean(X>0):.0%}")
    x2=np.sort(x.values)[:-2]; print(f"   drop best2 mean={x2.mean():+.2%}")
print('last10 r10:',[round(v*100,1) for v in R.r10.iloc[-10:]])
hot=R[R.pre>=0.10]; print('pre-run start after 5d>=+10%: n',len(hot),'r10 mean',round(hot.r10.mean()*100,2),'up',np.mean(hot.r10>0)) 
hot=R[R.pre>=0.20]; print('>=+20%: n',len(hot), hot[['d','pre','r10']].round(3).values.tolist())
# condition current: MU 5d now
print('MU 5d now', round(c.iloc[-1]/c.iloc[-6]-1,3), 'close',c.iloc[-1])
# also base: any 10d window starting after 5d>=+20%
st=(c/c.shift(5)-1); fut=c.shift(-10)/c-1
m=(st>=0.20)&(idx>='2010-01-01'); print('any day after 5d>=+20% next10: n',m.sum(),'mean',round(fut[m].mean()*100,2),'up',round(np.mean(fut[m].dropna()>0),2))
R.to_csv('h175.csv',index=False)
# ===== t172d.py =====
from load import *
rng=np.random.default_rng(3)
def boot(a,b,n=10000):
    a=np.asarray(a);b=np.asarray(b);return np.percentile([rng.choice(a,len(a)).mean()-rng.choice(b,len(b)).mean() for _ in range(n)],[5,95])
h=load('000660.KS'); hr=h.c.pct_change()
for us in ['SOXX','SOXL']:
    u=load(us); u=u[u.index>='2010-03-15']
    gap=u.o/u.c.shift(1)-1; oc=u.c/u.o-1
    hh=hr.reindex(u.index)  # same calendar date (Korea closes before US opens)
    base_oc=oc.dropna()
    print('=====',us)
    for lab,m in [('hyn>=+3%',hh>=0.03),('hyn<=-3%',hh<=-0.03),('hyn>=+5%',hh>=0.05),('hyn<=-5%',hh<=-0.05)]:
        for era,em in [('2010~',u.index>='2010'),('2024-12~',u.index>='2024-12-01'),('2026H2',u.index>='2026-07-01')]:
            mm=m&em; x=oc[mm].dropna(); g=gap[mm].dropna()
            if len(x)<3: print(lab,era,len(x)); continue
            b=oc[em].dropna(); lo,hi=boot(x,b)
            print(f"{lab:9s} {era:8s} n={len(x):3d} gap same-dir={np.mean(np.sign(g)==np.sign(hh[mm].dropna().reindex(g.index))):.0%} gapmean={g.mean():+.2%} | o->c up={np.mean(x>0):.0%} mean={x.mean():+.2%} base={b.mean():+.2%} up{np.mean(b>0):.0%} diff90[{lo:+.2%},{hi:+.2%}]")
# ===== t172i.py =====
from load import *
import io,json,glob
rng=np.random.default_rng(4)
P='/root/.claude/projects/-home-claude-fff/b7fc3e7a-a445-55dc-93ac-da637de1b8cb/tool-results/'
dfs=[]
for f in ['mcp-Twelve_Data-get_time_series-1796361431518-at7vbi.txt','mcp-Twelve_Data-get_time_series-1796361434109-y47mh9.txt']:
    r=json.load(open(P+f))['result']; dfs.append(pd.read_csv(io.StringIO(r),sep=';'))
b=pd.concat(dfs).drop_duplicates('datetime').rename(columns={'open':'o','high':'h','low':'l','close':'c'}); b['dt']=pd.to_datetime(b.datetime); b=b.sort_values('dt')
b['date']=b.dt.dt.normalize(); b['tm']=b.dt.dt.strftime('%H:%M')
b.to_csv(S_:='soxl30.csv',index=False) if False else None
h=load('000660.KS'); hr=h.c.pct_change()
rows=[]
for d,g in b.groupby('date'):
    g=g.sort_values('dt')
    if g.tm.iloc[0]!='09:30' or len(g)<10: continue
    f=g.iloc[0]; rest=g.iloc[1:]; close=g.c.iloc[-1]
    L=S=None
    for _,x in rest.iterrows():
        if L is None and x.h>f.h: L=max(f.h,x.o)
        if S is None and x.l<f.l: S=min(f.l,x.o)
    rows.append(dict(d=d,hy=hr.get(d,np.nan),open=f.o,long=(close/L-1) if L else np.nan,short=(S/close-1) if S else np.nan,oc=close/f.o-1,after1=close/f.c-1))
R=pd.DataFrame(rows); print('days',len(R),R.d.min().date(),R.d.max().date(),'hynix matched',R.hy.notna().sum())
def boot(a,b_,n=10000):
    a=np.asarray(a);b_=np.asarray(b_);return np.percentile([rng.choice(a,len(a)).mean()-rng.choice(b_,len(b_)).mean() for _ in range(n)],[5,95])
for lab,m,col in [('hy>=+3 long-break',R.hy>=0.03,'long'),('hy>=+5 long-break',R.hy>=0.05,'long'),('hy<=-3 short-break',R.hy<=-0.03,'short'),('hy<=-5 short-break',R.hy<=-0.05,'short'),('hy>=+3 short-break',R.hy>=0.03,'short'),('hy<=-3 long-break',R.hy<=-0.03,'long')]:
    x=R.loc[m,col].dropna(); base=R[col].dropna()
    lo,hi=boot(x,base)
    rec=R.loc[m&(R.d>='2026-07-01'),col].dropna()
    print(f"{lab:20s} trig {len(x)}/{m.sum()} win={np.mean(x>0):.0%} mean={x.mean():+.2%} med={x.median():+.2%} worst={x.min():+.1%} | all-days {len(base)} win={np.mean(base>0):.0%} mean={base.mean():+.2%} diff90[{lo:+.2%},{hi:+.2%}] | 2026H2 n={len(rec)} mean={rec.mean():+.2%} win={np.mean(rec>0) if len(rec) else 0:.0%}")
# after first 30 min close -> close (no breakout rule)
for lab,m in [('hy<=-3',R.hy<=-0.03),('hy>=+3',R.hy>=0.03)]:
    x=R.loc[m,'after1']; print(lab,'10:00->close SOXL n',len(x),'up',round((x>0).mean(),2),'mean',round(x.mean()*100,2),'| all up',round((R.after1>0).mean(),2),'mean',round(R.after1.mean()*100,2))
R.to_csv('h172_intraday.csv',index=False)
