import pandas as pd, numpy as np
rng=np.random.default_rng(154)
s=pd.read_csv(__import__('sys').argv[1] if len(__import__('sys').argv)>1 else 'sox.csv',parse_dates=['observation_date']).rename(columns={'observation_date':'d','NASDAQSOX':'p'})
s['p']=pd.to_numeric(s['p'],errors='coerce'); s=s.dropna().set_index('d')['p']
# remove gap 2008-05-20..10-31: mark returns across gaps >6 days as NaN
gap=s.index.to_series().diff().dt.days>6
r=s.pct_change(); r[gap]=np.nan
def boot(x,base,n=10000,groups=None):
    x=np.asarray(x); 
    if groups is None: groups=np.arange(len(x))
    ug=np.unique(groups); idx={g:np.where(groups==g)[0] for g in ug}
    m=[]
    for _ in range(n):
        g=rng.choice(ug,len(ug)); m.append(np.mean(np.concatenate([x[idx[k]] for k in g])))
    m=np.array(m)-base; return np.percentile(m,[5,95])
print('== 154 weekly')
w=s.resample('W-FRI').last()
wgap=s.index.to_series().resample('W-FRI').apply(lambda z: z.diff().dt.days.max() if len(z)>1 else 0)
wr=w.pct_change()
bad=(wgap>6)|(wgap.shift(-1)>6)
wr[wgap>6]=np.nan
nx=wr.shift(-1); nx2=(w.shift(-2)/w-1)
base=nx.dropna().mean(); base2=nx2.dropna().mean()
print('weeks',wr.notna().sum(),'base next',round(base*100,2),'base 2w',round(base2*100,2))
def run(cond,label,fwd=nx,b=base):
    c=cond & fwd.notna()
    dates=fwd[c].index; x=fwd[c].values
    if len(x)==0: print(label,'n=0');return
    # regime grouping: within 4 weeks
    g=np.cumsum(np.r_[1,np.diff(dates.values).astype('timedelta64[D]').astype(int)>28])
    lo,hi=boot(x,b,groups=g)
    print(f"{label}: n={len(x)} regimes={g.max()} mean={x.mean()*100:.2f} med={np.median(x)*100:.2f} up={np.sum(x>0)}/{len(x)} worst={x.min()*100:.1f} diff90%=[{lo*100:.2f},{hi*100:.2f}]")
    print('   dates',[str(d.date()) for d in dates])
    return x,dates
run((wr.shift(1)<=-.08)&(wr>=.08),'prev<=-8 & this>=+8')
run((wr.shift(1)<=-.08)&(wr>=.08),'  2 weeks',nx2,base2)
run((wr.shift(1)<=-.06)&(wr>=.06),'+-6')
run((wr.shift(1)<=-.10)&(wr>=.10),'+-10')
run(wr>=.08,'this>=+8 only')
print('this week', wr.tail(3))
print('== 155 jobs day (first Friday)')
d=r.dropna()
fri=d[d.index.dayofweek==4]
first=fri[fri.index.day<=7]; other=fri[fri.index.day>7]
for lab,sub in [('all',(first,other)),('2010~',(first[first.index.year>=2010],other[other.index.year>=2010]))]:
    a,b_=sub; a=a.abs(); b_=b_.abs()
    diff=[]
    for _ in range(10000):
        diff.append(rng.choice(a.values,len(a)).mean()-rng.choice(b_.values,len(b_)).mean())
    lo,hi=np.percentile(diff,[5,95])
    print(f"{lab}: first n={len(a)} mean|r|={a.mean()*100:.2f} med={a.median()*100:.2f} | other n={len(b_)} {b_.mean()*100:.2f} med={b_.median()*100:.2f} diff90=[{lo*100:.2f},{hi*100:.2f}]")
k=int(len(first)*0.7); a=first.iloc[k:].abs(); b_=other[other.index>=first.index[k]].abs()
print('recent30%',len(a),round(a.mean()*100,2),round(b_.mean()*100,2))
print('== 156 dead cross')
ma50=s.rolling(50).mean(); ma200=s.rolling(200).mean()
dc=(ma50<ma200)&(ma50.shift(1)>=ma200.shift(1))
f20=s.shift(-20)/s-1; f10=s.shift(-10)/s-1; f40=s.shift(-40)/s-1
dd=s/s.rolling(252).max()-1
for h,f in [(20,f20),(10,f10),(40,f40)]:
    b=f.dropna().mean()
    for lab,c in [('all',dc),('dd<=-25%',dc&(dd<=-.25))]:
        x=f[c].dropna()
        if len(x)<2: print(h,lab,len(x),x.values);continue
        lo,hi=boot(x.values,b)
        print(f"h{h} {lab}: n={len(x)} mean={x.mean()*100:.2f} med={x.median()*100:.2f} up={(x>0).sum()} worst={x.min()*100:.1f} base={b*100:.2f} diff90=[{lo*100:.2f},{hi*100:.2f}]")
print('DC dates',[(str(i.date()),round(dd[i]*100)) for i in dc[dc].index])
print('now ma50',ma50.iloc[-1],'ma200',ma200.iloc[-1],'last',s.iloc[-1], 'dd',dd.iloc[-1])
print('== robustness')
c=(wr.shift(1)<=-.06)&(wr>=.06)&nx.notna()
x=nx[c]; print('+-6 drop 2026-11-13:',round(x.drop(pd.Timestamp('2026-11-13')).mean()*100,2), 'drop worst2:',round(np.sort(x.values)[2:].mean()*100,2),'drop best2:',round(np.sort(x.values)[:-2].mean()*100,2))
c8=(wr.shift(1)<=-.08)&(wr>=.08)&nx.notna(); x8=nx[c8]
print('+-8 drop 2026-11-13:',round(x8.drop(pd.Timestamp('2026-11-13')).mean()*100,2),'up',(x8.drop(pd.Timestamp('2026-11-13'))>0).sum())
print('+-8 values',[round(v*100,1) for v in x8.values])
xd=f20[dc].dropna(); print('DC20 drop worst2', round(np.sort(xd.values)[2:].mean()*100,2),'recent30%',[round(v*100,1) for v in xd.values[-4:]])
# projection dead cross flat / +-10%
for m in [0.9,1.0,1.1]:
    p=s.copy(); last=s.index[-1]
    fut=pd.bdate_range(last+pd.Timedelta(days=1),periods=30)
    p=pd.concat([p,pd.Series(s.iloc[-1]*m,index=fut)])
    a=p.rolling(50).mean(); b=p.rolling(200).mean()
    cross=[d for d in fut if a[d]<b[d]]
    print('mult',m,'first cross',cross[0].date() if cross else None, 'bdays', fut.get_loc(cross[0])+1 if cross else None)
