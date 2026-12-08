# 182·183: 실적일 종가 등가 스트래들(실제 Massive 옵션 일봉) → 다음 날 종가/시가 매도
import pandas as pd, numpy as np
rng=np.random.default_rng(1)
e=pd.read_csv('ev.csv'); o=pd.read_csv('opt.csv').set_index('tk')
half={'AVGO':.03,'MU':.014,'AMD':.0225,'NVDA':.015}   # 반 호가(106·101 · NVDA 추정)
px={s:pd.read_csv(s+'.csv',index_col=0,parse_dates=True) for s in half}
R=[]
for _,x in e.iterrows():
    if x.C not in o.index or x.P not in o.index: print('빠짐',x.C); continue
    c,p=o.loc[x.C],o.loc[x.P]; h=half[x.s]; fee=1.99/100
    cost=(c.c0+p.c0)*(1+h)+2*fee
    d=px[x.s]; S0=x.S; S1=d.close[pd.Timestamp(x.t1)]; O1=d.open[pd.Timestamp(x.t1)]
    out_c=(c.c1+p.c1)*(1-h)-2*fee; out_o=(c.o1+p.o1)*(1-h)-2*fee
    cc=(c.c1*(1-h)-fee)/(c.c0*(1+h)+fee)-1; pp=(p.c1*(1-h)-fee)/(p.c0*(1+h)+fee)-1
    R.append(dict(s=x.s,t=x.t,implied=(c.c0+p.c0)/S0,real=abs(S1/S0-1),gap=abs(O1/S0-1),move=S1/S0-1,
                  st_close=out_c/cost-1,st_open=out_o/cost-1,call=cc,put=pp))
R=pd.DataFrame(R)
pd.set_option('display.width',200)
print(R.assign(**{k:(100*R[k]).round(1) for k in ['implied','real','gap','move','st_close','st_open','call','put']}).to_string(index=False))
def b(x):
    x=np.asarray(x); m=[rng.choice(x,len(x)).mean() for _ in range(10000)]; return np.percentile(m,[5,95])
def rep(lab,X):
    print(f'\n== {lab} n={len(X)}')
    print(f' 매김 움직임 평균 {100*X.implied.mean():.1f}% vs 실제 다음날 절대 {100*X.real.mean():.1f}% (중앙 {100*X.implied.median():.1f} vs {100*X.real.median():.1f}) · 실제>매김 {100*(X.real>X.implied).mean():.0f}% · 시가 갭 절대 {100*X.gap.mean():.1f}%')
    for k in ['st_close','st_open','call','put']:
        lo,hi=b(X[k]); xs=X[k].sort_values()
        print(f' {k}: 평균 {100*X[k].mean():+.0f}% 중앙 {100*X[k].median():+.0f}% 이김 {100*(X[k]>0).mean():.0f}% 최악 {100*X[k].min():+.0f}% 90% {100*lo:+.0f}~{100*hi:+.0f} · 큰2 뺀 평균 {100*xs.iloc[:-2].mean():+.0f}%')
rep('AVGO(182)',R[R.s=='AVGO'])
for s in ['NVDA','MU','AMD']: rep(s,R[R.s==s])
rep('4종목 합(183)',R)
rep('4종목 최근 30%',R.sort_values('t').iloc[int(len(R)*0.7):])
R.to_csv('t_h182_183_out.csv',index=False)
