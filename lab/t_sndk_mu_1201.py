# 가설: SNDK가 30분에 -2% 이상 빠지는데 MU는 버티면(-0.5% 이상) -> MU 다음 30/60분이 빠지나?
import json,sys,pandas as pd,io
def load(p):
    s=json.load(open(p))['result']
    d=pd.read_csv(io.StringIO(s),sep=';',parse_dates=['datetime']).set_index('datetime').sort_index()
    return d['close']
mu=load(sys.argv[1]); sn=load(sys.argv[2])
df=pd.concat({'mu':mu,'sn':sn},axis=1).dropna()
df['day']=df.index.date
rows=[]
for day,g in df.groupby('day'):
    g=g.copy()
    for k in (6,): 
        g['sn30']=g.sn/g.sn.shift(k)-1; g['mu30']=g.mu/g.mu.shift(k)-1
    g['f30']=g.mu.shift(-6)/g.mu-1; g['f60']=g.mu.shift(-12)/g.mu-1
    g['day']=day; rows.append(g)
d=pd.concat(rows).dropna(subset=['sn30','mu30','f30'])
print('기간',d.index.min(),'~',d.index.max(),'거래일',d.day.nunique())
base=d
print('기준선(아무 5분봉): MU 다음30분 하락 %.0f%% 평균 %+.2f%% / 60분 하락 %.0f%% 평균 %+.2f%% (n=%d)'%(
 (base.f30<0).mean()*100,base.f30.mean()*100,(base.f60.dropna()<0).mean()*100,base.f60.mean()*100,len(base)))
for th in (-0.02,-0.03):
    c=d[(d.sn30<=th)&(d.mu30>=-0.005)]
    c1=c.groupby('day').head(1)   # 하루 첫 신호만
    f60=c1.f60.dropna()
    print(f'SNDK30분<={th*100:.0f}% & MU버팀: 날 n={len(c1)} | MU 다음30분 하락 {(c1.f30<0).mean()*100:.0f}% 평균 {c1.f30.mean()*100:+.2f}% 중앙 {c1.f30.median()*100:+.2f}% | 60분 하락 {(f60<0).mean()*100:.0f}% 평균 {f60.mean()*100:+.2f}% (n={len(f60)})')
    print(c1[['sn30','mu30','f30','f60']].tail(8).round(4).to_string())
