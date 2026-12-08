import json,urllib.request,pandas as pd,sys,time
def y(sym,start=1262304000):
    u=f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(sym)}?period1={start}&period2=1796800000&interval=1d&events=split"
    r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'})))['chart']['result'][0]
    q=r['indicators']['quote'][0]; adj=r['indicators'].get('adjclose',[{}])[0].get('adjclose')
    d=pd.DataFrame({'open':q['open'],'high':q['high'],'low':q['low'],'close':q['close']},index=pd.to_datetime(r['timestamp'],unit='s').normalize())
    return d.dropna()
import urllib.parse
for s in ['ORCL','^SOX','NVDA','AVGO','MU','AMD']:
    d=y(s); d.to_csv(s.replace('^','')+'.csv'); print(s,d.index[0].date(),d.index[-1].date(),len(d)); time.sleep(1)
