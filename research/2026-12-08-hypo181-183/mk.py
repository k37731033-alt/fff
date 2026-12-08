import pandas as pd
L=lambda s: pd.read_csv(s+'.csv',index_col=0,parse_dates=True)
ev={'AVGO':['2024-12-12','2025-03-06','2025-06-05','2025-09-04','2025-12-11','2026-03-04','2026-06-03','2026-09-02'],
'NVDA':['2025-02-26','2025-05-28','2025-08-27','2025-11-19','2026-02-25','2026-05-20','2026-08-26'],
'MU':['2024-12-18','2025-03-20','2025-06-25','2025-09-23','2025-12-17','2026-03-18','2026-06-24','2026-09-30'],
'AMD':['2025-02-04','2025-05-06','2025-08-05','2025-11-04','2026-02-03','2026-05-05','2026-08-04','2026-11-03']}
out=[]
for s,ds in ev.items():
    d=L(s)
    for x in ds:
        t=pd.Timestamp(x); i=d.index.get_loc(t); t1=d.index[i+1]
        S=d.close.iloc[i]; inc=5 if S>150 else (2.5 if S>50 else 1)
        K=round(S/inc)*inc
        # 첫 금요일 > t1
        f=t1+pd.Timedelta(days=1)
        while f.weekday()!=4: f+=pd.Timedelta(days=1)
        k8=f"{int(round(K*1000)):08d}"
        out.append((s,x,t1.date(),round(S,2),K,f.date(),f"O:{s}{f:%y%m%d}C{k8}",f"O:{s}{f:%y%m%d}P{k8}"))
for o in out: print(*o)
pd.DataFrame(out,columns=['s','t','t1','S','K','exp','C','P']).to_csv('ev.csv',index=False)
