# SEC 8-K·6-K·424B·Form 4 최근 공시 — SEC 공식 data.sec.gov(무료, 키 없음). 연락처는 환경변수 SEC_ID("이름 이메일")로만 받는다(문서에 적지 않음).
# 사용: SEC_ID="이름 메일" python3 sec_8k.py 2026-11-18 [종목 ...]   → 그 날짜 이후 공시 + 8-K는 항목 번호와 본문 앞부분
import os,sys,json,time,re,urllib.request,html
UA={'User-Agent':os.environ['SEC_ID'],'Accept-Encoding':'identity'}
def get(u):
    for i in range(3):
        try:
            time.sleep(0.15); return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read()
        except Exception as e:
            if i==2: raise
            time.sleep(2)
T52="MU SNDK LITE COHR AAOI MRVL CRDO ALAB SMTC ASML AMAT LRCX KLAC NVDA AMD INTC QCOM ARM AVGO TSM DELL SMCI ANET VRT CRWV IREN APLD ORCL AAPL MSFT GOOGL AMZN META TSLA PLTR PANW DDOG NOW CEG OKLO IONQ RGTI ASTS RKLB SPCX COIN MSTR HOOD LLY MRNA SKHY".split()
since=sys.argv[1]; tks=sys.argv[2:] or T52
m={v['ticker']:str(v['cik_str']).zfill(10) for v in json.loads(get("https://www.sec.gov/files/company_tickers.json")).values()}
ITEM={'1.01':'중요 계약','1.02':'계약 해지','2.01':'인수·매각 완료','2.02':'실적','2.03':'채무 발생','2.05':'구조조정 비용','2.06':'자산 손상','3.02':'주식 발행(희석)','5.02':'임원 변동','5.07':'주총 결과','7.01':'공정공시(IR 자료)','8.01':'기타 중요 사건','9.01':'첨부 서류'}
for t in tks:
    cik=m.get(t)
    if not cik: print(f'{t}: CIK 없음(외국 상장·신규 상장일 수 있음)'); continue
    r=json.loads(get(f"https://data.sec.gov/submissions/CIK{cik}.json"))['filings']['recent']
    for i,f in enumerate(r['form']):
        if r['filingDate'][i]<since: break
        if f in('8-K','6-K','8-K/A') or f.startswith('424B') or f in('4','SC 13D','SC 13G','S-3','S-1'):
            its=r['items'][i]; desc=' · '.join(ITEM.get(x,x) for x in its.split(',') if x) if its else ''
            line=f"{t} {r['filingDate'][i]} {f} {its} {desc}"
            if f.startswith('8-K'):
                acc=r['accessionNumber'][i].replace('-',''); doc=r['primaryDocument'][i]
                try:
                    txt=html.unescape(re.sub(r'<[^>]+>',' ',get(f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc}/{doc}").decode('utf-8','ignore')))
                    txt=re.sub(r'\s+',' ',txt); k=txt.find('Item'); line+=' | '+txt[k:k+300]
                except Exception as e: line+=f' | 본문 못 읽음({e.__class__.__name__})'
            print(line)
