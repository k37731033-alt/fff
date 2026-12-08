# 181: ORCL 실적 다음 날 반도체 반응 (야후 일봉, SEC 8-K 2.02 날짜)
import pandas as pd, numpy as np
rng=np.random.default_rng(0)
L=lambda s: pd.read_csv(s+'.csv',index_col=0,parse_dates=True)
O,S,N,A=L('ORCL'),L('SOX'),L('NVDA'),L('AVGO')
E=['2010-03-25','2010-06-24','2010-09-16','2010-12-16','2011-03-24','2011-06-23','2011-09-20','2011-12-20','2012-03-20','2012-06-18','2012-09-20','2012-12-18','2013-03-20','2013-06-20','2013-09-18','2013-12-18','2014-03-18','2014-06-19','2014-09-18','2014-12-17','2015-03-17','2015-06-17','2015-09-16','2015-12-16','2016-03-15','2016-06-16','2016-09-15','2016-12-15','2017-03-15','2017-06-21','2017-09-14','2017-12-14','2018-03-19','2018-06-19','2018-09-17','2018-12-17','2019-03-14','2019-06-19','2019-09-11','2019-12-12','2020-03-12','2020-06-16','2020-09-10','2020-12-10','2021-03-10','2021-06-15','2021-09-13','2021-12-09','2022-03-10','2022-06-13','2022-09-12','2022-12-12','2023-03-09','2023-06-12','2023-09-11','2023-12-11','2024-03-11','2024-06-11','2024-09-09','2024-12-09','2025-03-10','2025-06-11','2025-09-09','2025-12-10','2026-03-10','2026-06-10','2026-09-10']
idx=S.index
def nxt(d):
    i=idx.searchsorted(pd.Timestamp(d)); 
    if idx[i]!=pd.Timestamp(d): i=i  # 발표일이 휴장이면 다음 거래일이 '발표일'로 간주 안 함
    return i
rows=[]
for d in E:
    i=idx.searchsorted(pd.Timestamp(d))
    if i+1>=len(idx): continue
    if idx[i]!=pd.Timestamp(d): i-=1  # 마지막 종가
    t=idx[i+1]; p=idx[i]
    r=lambda X: X.close[t]/X.close[p]-1
    g=lambda X: X.open[t]/X.close[p]-1
    oc=lambda X: X.close[t]/X.open[t]-1
    rows.append(dict(d=t,orcl=r(O),og=g(O),sox=r(S),sg=g(S),soc=oc(S),nv=r(N),av=r(A)))
D=pd.DataFrame(rows).set_index('d')
ret=lambda X: X.close.pct_change().dropna()
base=pd.DataFrame({'orcl':ret(O),'sox':ret(S),'nv':ret(N),'av':ret(A)}).dropna()
def boot(x,b,n=10000):
    x=np.asarray(x); out=[rng.choice(x,len(x)).mean()-b for _ in range(n)]; return np.percentile(out,[5,95])
def rep(lab,D,B):
    n=len(D); print(f'\n== {lab} n={n}')
    for k in ['sox','nv','av']:
        ab=D[k].abs(); bb=B[k].abs().mean(); lo,hi=boot(ab,bb)
        print(f' {k}: 평균 {100*D[k].mean():+.2f}% 중앙 {100*D[k].median():+.2f}% 상승 {100*(D[k]>0).mean():.0f}% | 절대 {100*ab.mean():.2f}% vs 아무날 {100*bb:.2f}% (차 90% {100*lo:+.2f}~{100*hi:+.2f})')
    same=(np.sign(D.orcl)==np.sign(D.sox)).astype(float); bs=(np.sign(B.orcl)==np.sign(B.sox)).mean(); lo,hi=boot(same,bs)
    print(f' SOX가 ORCL 방향 따라감 {100*same.mean():.0f}% vs 아무날 {100*bs:.0f}% (차 {100*lo:+.0f}~{100*hi:+.0f}%p)')
    print(f' ORCL 다음날 평균 {100*D.orcl.mean():+.2f}% 절대 {100*D.orcl.abs().mean():.2f}% 상승 {100*(D.orcl>0).mean():.0f}%')
    # 큰 ORCL 갭
    for th in (0.07,):
        dn=D[D.og<=-th]; up=D[D.og>=th]
        print(f' ORCL 갭≤−7% {len(dn)}번: SOX 종가 {100*dn.sox.mean():+.2f}% 하락 {100*(dn.sox<0).mean():.0f}% · SOX 시가→종가 {100*dn.soc.mean():+.2f}% · NVDA {100*dn.nv.mean():+.2f}%  날짜 {[x.strftime("%y-%m-%d")+f" {100*a:+.1f}/{100*b:+.1f}" for x,a,b in zip(dn.index,dn.og,dn.sox)]}')
        print(f' ORCL 갭≥+7% {len(up)}번: SOX 종가 {100*up.sox.mean():+.2f}% 상승 {100*(up.sox>0).mean():.0f}% · SOX 시가→종가 {100*up.soc.mean():+.2f}% · NVDA {100*up.nv.mean():+.2f}%  날짜 {[x.strftime("%y-%m-%d")+f" {100*a:+.1f}/{100*b:+.1f}" for x,a,b in zip(up.index,up.og,up.sox)]}')
rep('2010~',D,base)
rep('2023~ (AI 국면)',D[D.index>='2023'],base[base.index>='2023'])
n=len(D); k=int(n*0.7); rep('최근 30%',D.iloc[k:],base[base.index>=D.index[k]])
x=D.sox.abs().sort_values(); print('\n큰 2개 뺀 SOX 절대',round(100*x.iloc[:-2].mean(),2),'최악 SOX',round(100*D.sox.min(),2))
print('최근 8번 ORCL/SOX/NVDA:',[(i.strftime('%y-%m-%d'),round(100*a,1),round(100*b,1),round(100*c,1)) for i,a,b,c in zip(D.index[-8:],D.orcl[-8:],D.sox[-8:],D.nv[-8:])])
# 상관
print('ORCL·SOX 다음날 상관 실적날',round(D.orcl.corr(D.sox),2),'아무날',round(base.orcl.corr(base.sox),2),'| 2023~',round(D[D.index>="2023"].orcl.corr(D[D.index>="2023"].sox),2),round(base[base.index>="2023"].orcl.corr(base[base.index>="2023"].sox),2))
