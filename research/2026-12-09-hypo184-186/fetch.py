import json,urllib.request,sys,pandas as pd,time
def get(sym,fn):
    u=f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1=946684800&period2=1765411200&interval=1d&events=split"
    u=u.replace("1765411200",str(int(time.time())))
    r=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'})
    j=json.load(urllib.request.urlopen(r))['chart']['result'][0]
    q=j['indicators']['quote'][0]
    d=pd.DataFrame({'open':q['open'],'high':q['high'],'low':q['low'],'close':q['close']},index=pd.to_datetime(j['timestamp'],unit='s').normalize())
    # split-adjust using adjclose ratio not needed for intraday ratios; use raw but adjust splits via factor
    if 'adjclose' in j['indicators']:
        pass
    d=d.dropna(); d.index.name='date'; d.to_csv(fn+'.csv'); print(fn,len(d),d.index[0].date(),d.index[-1].date())
for s,f in [('^SOX','SOX'),('SOXL','SOXL'),('NVDA','NVDA'),('QQQ','QQQ'),('SOXX','SOXX'),('MSFT','MSFT'),('GOOGL','GOOGL'),('AMZN','AMZN'),('META','META'),('ORCL','ORCL'),('AVGO','AVGO'),('MU','MU'),('AMD','AMD')]:
    get(s,f)
