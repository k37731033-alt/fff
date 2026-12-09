# 12/9 가설 연구원 — 184(실적 전날 종가 → 실적일 종가, 실제 옵션) · 185(AI 고객사 실적 큰 갭 → 반도체 시가→종가) · 186(CPI 날 갭 이어짐)
# 실행: 같은 폴더에 야후 일봉 CSV · ev.csv·opt.csv(183) · prev.csv(Massive 전날 종가) · ../t_earn_dates.csv
import pandas as pd, numpy as np, io
rng=np.random.default_rng(7)
L=lambda s: pd.read_csv(s+'.csv',index_col=0,parse_dates=True)
def bs(x,n=10000):
    x=np.asarray(x,float); m=[rng.choice(x,len(x)).mean() for _ in range(n)]; return np.percentile(m,[5,95])
def bsd(a,b,n=10000):
    a=np.asarray(a,float); b=np.asarray(b,float)
    m=[rng.choice(a,len(a)).mean()-rng.choice(b,len(b)).mean() for _ in range(n)]; return np.percentile(m,[5,95])
P=lambda v: f"{100*v:+.1f}%"

print('='*20,'184 실적 전날 종가 → 실적일 종가 (실제 옵션)')
e=pd.read_csv('ev.csv'); o=pd.read_csv('opt.csv').set_index('tk'); pv=pd.read_csv('prev.csv').set_index('tk').cprev
half={'AVGO':.03,'MU':.014,'AMD':.0225,'NVDA':.015}; fee=1.99/100
px={s:L(s) for s in half}
R=[]
for _,x in e.iterrows():
    if x.C not in pv.index or x.P not in pv.index: print('빠짐',x.C); continue
    h=half[x.s]; d=px[x.s]; t=pd.Timestamp(x.t); i=d.index.get_loc(t); Sp=d.close.iloc[i-1]; St=d.close.iloc[i]
    cb,pb=pv[x.C],pv[x.P]; cs,ps=o.loc[x.C,'c0'],o.loc[x.P,'c0']
    cost=(cb+pb)*(1+h)+2*fee; out=(cs+ps)*(1-h)-2*fee
    call=(cs*(1-h)-fee)/(cb*(1+h)+fee)-1; put=(ps*(1-h)-fee)/(pb*(1+h)+fee)-1
    R.append(dict(s=x.s,t=x.t,K=x.K,Sp=Sp,mny=x.K/Sp-1,move=St/Sp-1,st=out/cost-1,st_raw=(cs+ps)/(cb+pb)-1,call=call,put=put,
                  impl_prev=(cb+pb)/Sp,impl_t=(cs+ps)/St))
R=pd.DataFrame(R)
pd.set_option('display.width',220)
print(R.assign(**{k:(100*R[k]).round(1) for k in ['mny','move','st','st_raw','call','put','impl_prev','impl_t']}).drop(columns=['Sp']).to_string(index=False))
def rep(lab,X):
    print(f'\n== {lab} n={len(X)} · 주가 전날→실적일 절대 {100*X.move.abs().mean():.1f}% · 매김(스트래들÷주가) 전날 {100*X.impl_prev.mean():.1f}% → 실적일 {100*X.impl_t.mean():.1f}%')
    for k in ['st','st_raw','call','put']:
        lo,hi=bs(X[k]); xs=X[k].sort_values()
        print(f' {k}: 평균 {P(X[k].mean())} 중앙 {P(X[k].median())} 이김 {100*(X[k]>0).mean():.0f}% 최악 {P(X[k].min())} 최고 {P(X[k].max())} 90% {100*lo:+.1f}~{100*hi:+.1f} · 큰2 뺀 평균 {P(xs.iloc[:-2].mean())}')
rep('4종목 합',R)
for s in half: rep(s,R[R.s==s])
rep('최근 30%',R.sort_values('t').iloc[int(len(R)*0.7):])
# 주가가 조금만 움직인 날(|move|<2%) — 순수 IV 몫
q=R[R.move.abs()<0.02]; rep('주가 ±2% 안(IV 몫에 가까움)',q)
q=R[R.mny.abs()<0.02]; rep('전날 기준으로도 등가(행사가−전날 종가 ±2% 안)',q)
R.to_csv('t_h184_out.csv',index=False)

print('\n'+'='*20,'185 AI 고객사(MSFT·GOOGL·AMZN·META·ORCL) 실적 큰 갭 → 반도체 시가→종가')
E=pd.read_csv('../2026-12-09-hypo184-186/t_earn_dates.csv') if False else pd.read_csv('t_earn_dates.csv')
E=E[E.t.isin(['MSFT','GOOGL','AMZN','META','ORCL'])&(E.tm=='post-market')]
E=E[~((E.t=='ORCL')&(E.d=='2022-07-11'))]
S,SX,NV,Q=L('SOX'),L('SOXL'),L('NVDA'),L('QQQ'); C={t:L(t) for t in ['MSFT','GOOGL','AMZN','META','ORCL']}
idx=S.index; rows=[]
for _,x in E.iterrows():
    d=C[x.t]; i=d.index.searchsorted(pd.Timestamp(x.d))
    if i+1>=len(d) or d.index[i]!=pd.Timestamp(x.d): continue
    n=d.index[i+1]; g=d.open[n]/d.close.iloc[i]-1
    if n not in idx: continue
    j=idx.get_loc(n)
    r=dict(tk=x.t,d=n,gap=g,sox_oc=S.close[n]/S.open[n]-1,sox_cc=S.close[n]/S.close.iloc[j-1]-1,sox_gap=S.open[n]/S.close.iloc[j-1]-1,
           nv_oc=NV.close[n]/NV.open[n]-1,q_oc=Q.close[n]/Q.open[n]-1)
    r['soxl_oc']=SX.close[n]/SX.open[n]-1 if n in SX.index else np.nan
    rows.append(r)
D=pd.DataFrame(rows)
base_oc=(S.close/S.open-1)['2010':]; base_l=(SX.close/SX.open-1); base_nv=(NV.close/NV.open-1)['2010':]
def rep185(lab,X,b=base_oc):
    X=X.sort_values('gap',ascending=False).drop_duplicates('d')  # 같은 날 하나로(가장 큰 갭)
    if len(X)==0: print(lab,'없음'); return
    lo,hi=bsd(X.sox_oc,b[b.index>=X.d.min()])
    print(f' {lab} {len(X)}날: SOX 시가→종가 평균 {P(X.sox_oc.mean())} 중앙 {P(X.sox_oc.median())} 상승 {100*(X.sox_oc>0).mean():.0f}% (아무 날 {P(b[b.index>=X.d.min()].mean())}, 차 90% {100*lo:+.2f}~{100*hi:+.2f}) · SOX 갭 {P(X.sox_gap.mean())} · 종가→종가 {P(X.sox_cc.mean())} · SOXL 시가→종가 {P(X.soxl_oc.mean())}(중앙 {P(X.soxl_oc.median())}) · NVDA 시가→종가 {P(X.nv_oc.mean())} · QQQ {P(X.q_oc.mean())}')
    return X
up=D[D.gap>=0.07]; X=rep185('갭 ≥ +7% 2010~',up)
print('  날짜:',[(r.d.strftime('%y-%m-%d'),r.tk,round(100*r.gap,1),round(100*r.sox_oc,2)) for r in X.sort_values('d').itertuples()])
xs=X.sox_oc.sort_values(); print('  큰2 뺀 SOX 시가→종가',P(xs.iloc[:-2].mean()),' 2020-03 뺀',P(X[~X.d.astype(str).str.startswith('2020-03')].sox_oc.mean()))
rep185('갭 ≥ +5%',D[D.gap>=0.05]); rep185('갭 ≥ +7% 2023~',up[up.d>='2023'])
rep185('갭 ≤ −7%',D[D.gap<=-0.07]); rep185('갭 ≤ −5%',D[D.gap<=-0.05])
rep185('모든 AI 고객사 실적 다음 날',D)
X=D[D.gap>=0.07].sort_values('gap',ascending=False).drop_duplicates('d'); k=int(len(X.sort_values('d'))*0.7); rep185('갭 ≥ +7% 최근 30%',X.sort_values('d').iloc[k:])
D.to_csv('t_h185_out.csv',index=False)

print('\n'+'='*20,'186 CPI 날 갭 방향 이어짐')
cpi=['2025-01-15','2025-02-12','2025-03-12','2025-04-10','2025-05-13','2025-06-11','2025-07-15','2025-08-12','2025-09-11','2025-10-24','2025-12-18',
     '2026-01-13','2026-02-13','2026-03-11','2026-04-10','2026-05-12','2026-06-10','2026-07-14','2026-08-12','2026-09-11','2026-10-14','2026-11-10']
cpi=pd.to_datetime(cpi)
for s in ['QQQ','SOXX','SOXL']:
    d=L(s)['2024-06':]; g=d.open/d.close.shift(1)-1; oc=d.close/d.open-1; cont=np.sign(g)*oc
    m=d.index.isin(cpi); a=cont[m].dropna(); b=cont[~m].dropna()
    same=(np.sign(g)==np.sign(oc)).astype(float); sa=same[m]; sb=same[~m]
    lo,hi=bsd(sa,sb); lo2,hi2=bsd(a,b)
    big=m&(g.abs()>=0.005); sab=same[big]; bb=same[(~m)&(g.abs()>=0.005)]; lo3,hi3=bsd(sab,bb)
    print(f' [{s}] CPI {m.sum()}날 · 갭 절대 {100*g[m].abs().mean():.2f}% (다른 날 {100*g[~m].abs().mean():.2f}%) · 갭 방향 이어짐 {100*sa.mean():.0f}% (다른 날 {100*sb.mean():.0f}%, 차 {100*lo:+.0f}~{100*hi:+.0f}%p) · 갭 방향 부호×시가→종가 평균 {P(a.mean())} (다른 날 {P(b.mean())}, 차 {100*lo2:+.2f}~{100*hi2:+.2f}) · 갭 ±0.5%↑ {big.sum()}날 이어짐 {100*sab.mean():.0f}% (다른 날 {100*bb.mean():.0f}%, {100*lo3:+.0f}~{100*hi3:+.0f}%p) · 갭 위 {100*(g[m]>0).mean():.0f}%')
    if s=='SOXX':
        print('   날짜(갭/시가→종가):',[(x.strftime('%y-%m-%d'),round(100*g[x],2),round(100*oc[x],2)) for x in d.index[m]])
