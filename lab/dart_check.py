# 한국 메모리 공시 — OpenDART 공식 API(무료 키). 키는 환경변수 DART_KEY로만 받는다(문서에 적지 않음).
# 사용: DART_KEY=... python3 dart_check.py 20261118   → 그 날짜 이후 삼성전자·SK하이닉스(+한미반도체) 공시, 중요한 것 표시
import os,sys,json,urllib.request,urllib.parse
K=os.environ['DART_KEY']; since=sys.argv[1]
CORP={'삼성전자':'00126380','SK하이닉스':'00164779','한미반도체':'00161383'}
HOT=['잠정','영업실적','시설투자','신규시설','단일판매','공급계약','주요사항','유상증자','자기주식','합병','분할','타법인주식','IR','기업설명회','조회공시','풍문']
def get(p,**q):
    q['crtfc_key']=K; u=f"https://opendart.fss.or.kr/api/{p}.json?"+urllib.parse.urlencode(q)
    return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read())
import datetime as dt
end=dt.date.today().strftime('%Y%m%d')
for name,code in CORP.items():
    d=get('list',corp_code=code,bgn_de=since,end_de=end,page_count=100)
    if d.get('status')!='000': print(f'{name}: {d.get("status")} {d.get("message")}'); continue
    rows=d.get('list',[]); hot=[r for r in rows if any(h in r['report_nm'] for h in HOT)]
    print(f'■ {name}: 공시 {len(rows)}건 (중요 {len(hot)}건)')
    for r in hot: print(f"   ⚠️ {r['rcept_dt']} {r['report_nm'].strip()}  https://dart.fss.or.kr/dsaf001/main.do?rcpNo={r['rcept_no']}")
    rest=[r['report_nm'].strip() for r in rows if r not in hot]
    if rest:
        from collections import Counter
        print('   나머지:',' · '.join(f'{k} {v}건' for k,v in Counter(rest).most_common(6)))
