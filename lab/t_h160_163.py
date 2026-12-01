# 장부 160~163 (12/1 가설 연구원) — FRED NASDAQSOX + Twelve Data SOXX/SOXL/MU 일봉
import json, numpy as np, pandas as pd, io, sys
W='/home/claude/fff/work/'
rng=np.random.default_rng(160)
def td(f):
    s=json.load(open(W+f+'.json'))['result']
    d=pd.read_csv(io.StringIO(s),sep=';',parse_dates=['datetime']).sort_values('datetime').set_index('datetime')
    return d.astype(float)
soxx,soxl,mu=td('soxx'),td('soxl'),td('mu')
for n,d in [('SOXX',soxx),('SOXL',soxl),('MU',mu)]:
    r=d.close.pct_change(); print(n,d.index[0].date(),d.index[-1].date(),len(d),'max|r|',round(r.abs().max(),3),r.abs().idxmax().date())
sox=pd.read_csv(W+'sox.csv',parse_dates=[0]); sox.columns=['d','c']; sox['c']=pd.to_numeric(sox.c,errors='coerce')
sox=sox.dropna().set_index('d').c
gap=sox.index.to_series().diff().dt.days>6
r=sox.pct_change(); r[gap]=np.nan
def boot(x,groups,B=10000):
    x=np.asarray(x); g=np.asarray(groups); ug=np.unique(g); idx={u:np.where(g==u)[0] for u in ug}
    m=[]
    for _ in range(B):
        s=rng.choice(ug,len(ug)); v=np.concatenate([x[idx[u]] for u in s]); m.append(v.mean())
    return np.percentile(m,[5,95])
def episodes(dates,pos,gapn):
    g=[];k=-1;last=-999
    for p in pos:
        if p-last>gapn: k+=1
        g.append(k); last=p
    return np.array(g)
# ---------- 160 ----------
print('\n=== 160: 깊은 하락장 20일선 위 N일 연속 → 합성 SOXL')
lev=3*r-0.01/252
L=np.log1p(lev.fillna(0)).cumsum()  # 합성 3배 누적(빈칸 뒤 첫 수익 0)
ma20=sox.rolling(20).mean(); ma200=sox.rolling(200).mean(); hi=sox.rolling(252).max()
deep=(sox<ma200)&(sox<=hi*0.75)
above=sox>ma20
def run160(N,H,start='2004',extra=None,label=''):
    cnt=above.astype(int).groupby((~above).cumsum()).cumsum()
    sig=(cnt==N)&deep
    if extra is not None: sig&=extra
    pos=np.where(sig.values)[0]; pos=[p for p in pos if p+H<len(sox) and sox.index[p]>=pd.Timestamp(start)]
    # 앞 10거래일 안 같은 신호 제외
    keep=[];last=-999
    for p in pos:
        if p-last>10: keep.append(p)
        last=p
    pos=keep
    fw=np.array([np.expm1(L.iloc[p+H]-L.iloc[p]) for p in pos])
    # 중간 최저
    mn=np.array([np.expm1((L.iloc[p:p+H+1]-L.iloc[p]).min()) for p in pos])
    basepos=[p for p in np.where(deep.values)[0] if p+H<len(sox) and sox.index[p]>=pd.Timestamp(start)]
    base=np.array([np.expm1(L.iloc[p+H]-L.iloc[p]) for p in basepos])
    g=episodes(None,pos,20)
    if len(fw)==0: print(label,'n=0'); return
    lo,hi_=boot(fw-base.mean(),g)
    rec=fw[-max(1,int(len(fw)*0.3)):]
    top2=np.sort(fw)[:-2].mean() if len(fw)>2 else np.nan
    print(f"{label} N={N} H={H} n={len(fw)} 국면={len(set(g))} 평균={fw.mean():+.2%} 중앙={np.median(fw):+.2%} 상승={np.mean(fw>0):.0%} 최악={fw.min():+.2%} 중간최저중앙={np.median(mn):+.2%} | 기준(깊은하락장 아무날 n={len(base)}) {base.mean():+.2%} 상승={np.mean(base>0):.0%} | 차이90% {lo:+.2%}~{hi_:+.2%} | 최근30% {rec.mean():+.2%} | 좋은2개뺀 {top2:+.2%}")
    return pos,fw
out=run160(2,20,label='주')
for d,v in zip([sox.index[p].date() for p in out[0]],out[1]): print('  ',d,f'{v:+.1%}')
for N in (1,3): run160(N,20,label='변형')
for H in (5,60): run160(2,H,label='변형')
# 마지막 반등 고점 돌파: 종가가 최근 20일 최고 종가(전날까지) 위
brk=sox>sox.shift(1).rolling(20).max()
run160(2,20,extra=brk,label='+20일 고점 돌파')
run160(2,20,start='2010',label='2010~')
# 실제 SOXL 견고성
sx=soxl.close
def real160(N=2,H=20):
    res=[]
    for p in out[0]:
        d=sox.index[p]
        if d<sx.index[0]: continue
        i=sx.index.searchsorted(d)
        if i+H<len(sx) and sx.index[i]==d: res.append((d.date(),sx.iloc[i+H]/sx.iloc[i]-1))
    v=np.array([x[1] for x in res])
    if len(v): print('실제 SOXL(2010~) n=',len(v),f'평균 {v.mean():+.2%} 중앙 {np.median(v):+.2%} 상승 {np.mean(v>0):.0%}')
real160()
# 지금 상태
print('지금 SOX',sox.iloc[-1],'20일선',round(ma20.iloc[-1],1),'200일선',round(ma200.iloc[-1],1),'고점대비',round(sox.iloc[-1]/hi.iloc[-1]-1,3),'deep',deep.iloc[-1])
s20=soxx.close.rolling(20).mean(); print('SOXX 종가',soxx.close.iloc[-1],'20일선',round(s20.iloc[-1],2),'(12/1 종가 기준 20일선은 ',round((soxx.close.iloc[-19:].sum()+soxx.close.iloc[-1])/20,2),'근사)')

# ---------- 161 ----------
print('\n=== 161: SOXX 꺾임 선 고점 −7% vs 고점 − k×ATR14 (5일마다 진입, 최대 60일)')
d=soxx.copy()
tr=pd.concat([d.high-d.low,(d.high-d.close.shift()).abs(),(d.low-d.close.shift()).abs()],axis=1).max(axis=1)
atr=tr.rolling(14).mean()
c=d.close.values; a=atr.values; idx=d.index
vol20=d.close.pct_change().rolling(20).std().values
def sim(rule,k,H=60,start='2007-03',only_hv=False,start2=None):
    rows=[]
    for p in range(20,len(c)-1,5):
        if idx[p]<pd.Timestamp(start) or (start2 and idx[p]<pd.Timestamp(start2)): continue
        if only_hv and not vol20[p]>0.03: continue
        pk=c[p]; ex=None
        for q in range(p+1,min(p+H,len(c)-1)+1):
            pk=max(pk,c[q])
            stop = pk*(1-k) if rule=='pct' else (pk-k*a[q] if rule=='atr' else -1)
            if c[q]<stop: ex=q;break
        if ex is None:
            ex=min(p+H,len(c)-1); stopped=False
        else: stopped=True
        ret=c[ex]/c[p]-1
        whip=False
        if stopped:
            fut=c[ex+1:ex+21]
            whip=len(fut)>0 and fut.max()>c[ex]*1.05
        rows.append((idx[p].year,ret,stopped,whip,ex-p))
    return pd.DataFrame(rows,columns=['y','ret','st','whip','days'])
def blockboot(diff,years,B=10000):
    df=pd.DataFrame({'d':diff,'y':years}); ys=df.y.unique(); g={y:df.d[df.y==y].values for y in ys}
    m=[np.concatenate([g[y] for y in rng.choice(ys,len(ys))]).mean() for _ in range(B)]
    return np.percentile(m,[5,95])
def cmp(ka,kb,rb='atr',**kw):
    A=sim('pct',ka,**kw); Bd=sim(rb,kb,**kw); H=sim('hold',0,**kw)
    lo,hi_=blockboot(A.ret.values-Bd.ret.values,A.y.values)
    f=lambda X:f"평균 {X.ret.mean():+.2%} 중앙 {X.ret.median():+.2%} 최악 {X.ret.min():+.1%} 손절 {X.st.mean():.0%} 흔들림(손절중) {X.whip[X.st].mean() if X.st.any() else 0:.0%} 평균보유 {X.days.mean():.0f}일"
    print(f"{kw} n={len(A)}\n  A 고점−{ka:.0%}: {f(A)}\n  B 고점−{kb}×ATR: {f(Bd)}\n  보유 60일: {f(H)}\n  A−B {np.mean(A.ret-Bd.ret):+.2%}p 90% {lo:+.2%}~{hi_:+.2%}")
cmp(0.07,2.5)
cmp(0.07,2.0); cmp(0.07,3.0); cmp(0.10,2.5)
cmp(0.07,2.5,start2='2020-01'); cmp(0.07,2.5,only_hv=True)
print('지금 SOXX ATR14',round(atr.iloc[-1],2),'= 종가의',round(atr.iloc[-1]/d.close.iloc[-1],3),' 2.5ATR=',round(2.5*atr.iloc[-1]/d.close.iloc[-1],3))

# ---------- 162 ----------
print('\n=== 162: 159 신호(깊은 하락장 SOX +4% 날) 다음 날 종가에 산 실제 SOXL 5일')
sig=(r>=0.04)&deep
sx=soxl.close; rows=[]
for d0 in sox.index[sig.values]:
    if d0<sx.index[0]: continue
    i=sx.index.searchsorted(d0)
    if i>=len(sx) or sx.index[i]!=d0 or i+6>=len(sx): continue
    real=sx.iloc[i+6]/sx.iloc[i+1]-1
    p=sox.index.get_loc(d0)
    syn=np.expm1(L.iloc[p+6]-L.iloc[p+1]) if p+6<len(sox) else np.nan
    rows.append((d0,i,real,syn))
R=pd.DataFrame(rows,columns=['d','i','real','syn'])
g=episodes(None,list(R.i),10)
allr=(sx.shift(-5)/sx-1).dropna().values
lo,hi_=boot(R.real.values-allr.mean(),g)
print(f"n={len(R)} 국면={len(set(g))} 실제 평균 {R.real.mean():+.2%} 중앙 {R.real.median():+.2%} 상승 {np.mean(R.real>0):.0%} 최악 {R.real.min():+.1%} | 아무날 실제 SOXL 5일 {allr.mean():+.2%} | 차이90% {lo:+.2%}~{hi_:+.2%} | 최근30% {R.real.iloc[-max(1,int(len(R)*.3)):].mean():+.2%} | 좋은2개뺀 {np.sort(R.real)[:-2].mean():+.2%}")
print(f"같은 날 합성 {R.syn.mean():+.2%} — 실제−합성 평균 {np.nanmean(R.real-R.syn):+.2%}p 중앙 {np.nanmedian(R.real-R.syn):+.2%}p")
print(R.assign(d=R.d.dt.date)[['d','real','syn']].round(3).to_string())

# ---------- 163 ----------
print('\n=== 163: MU 2일 누적 ≥ 문턱 → 다음 1·5·20일')
m=mu.close; mr=m.pct_change(); two=m/m.shift(2)-1
m200=m.rolling(200).mean()
def run163(th,start='2007',cond=None,label=''):
    s=(two>=th)
    if cond is not None: s&=cond
    pos=[p for p in np.where(s.values)[0] if m.index[p]>=pd.Timestamp(start) and p+20<len(m)]
    keep=[];last=-999
    for p in pos:
        if p-last>5: keep.append(p)
        last=p
    pos=keep; g=episodes(None,pos,5)
    out=[]
    for H in (1,5,20):
        fw=np.array([m.iloc[p+H]/m.iloc[p]-1 for p in pos])
        allf=(m.shift(-H)/m-1)[m.index>=pd.Timestamp(start)].dropna().values
        lo,hi_=boot(fw-allf.mean(),g,B=5000)
        out.append(f"{H}일 평균 {fw.mean():+.2%} 중앙 {np.median(fw):+.2%} 상승 {np.mean(fw>0):.0%} 최악 {fw.min():+.1%} (아무날 {allf.mean():+.2%}) 차이90% {lo:+.2%}~{hi_:+.2%}")
    rec=np.array([m.iloc[p+5]/m.iloc[p]-1 for p in pos[-max(1,int(len(pos)*.3)):]])
    print(f"{label} 문턱 {th:.0%} n={len(pos)} 국면={len(set(g))} 최근30% 5일 {rec.mean():+.2%}\n   "+"\n   ".join(out))
    return pos
pos=run163(0.12,label='주')
print('   최근 신호:',[m.index[p].date().isoformat() for p in pos[-6:]])
run163(0.10,label='변형'); run163(0.15,label='변형'); run163(0.12,start='2010',label='2010~')
run163(0.12,cond=(m<m200),label='MU 200일선 아래')
print('지금 MU 2일',round(two.iloc[-1],3),'200일선',round(m200.iloc[-1],1),'종가',m.iloc[-1])
