"""12/2 가설 연구원 — 장부 164~167 (56-10 문서).
자료: Twelve Data 일봉(분할 조정, 2026-12-01까지) · FRED NASDAQSOX/NASDAQ100/DFEDTAR/DFEDTARU · Alpha Vantage MRVL 실적일.
실행: python3 -I t_h164_167.py <자료 폴더>
"""
import sys, numpy as np, pandas as pd
D = sys.argv[1] if len(sys.argv) > 1 else '.'
rng = np.random.default_rng(7)
B = 10000

def load(sym):
    d = pd.read_csv(f'{D}/{sym}.csv', parse_dates=['datetime']).set_index('datetime')
    return d[['open', 'high', 'low', 'close']].astype(float)

def fred(s):
    d = pd.read_csv(f'{D}/{s}.csv'); d.columns = ['date', 'v']
    d['v'] = pd.to_numeric(d.v, errors='coerce'); d['date'] = pd.to_datetime(d.date)
    return d.dropna().set_index('date').v

def boot_diff(x, base_mean, clusters=None):
    x = np.asarray(x); n = len(x)
    if clusters is None:
        idx = rng.integers(0, n, (B, n)); m = x[idx].mean(1)
    else:
        cl = pd.Series(x).groupby(np.asarray(clusters)).apply(list).tolist(); k = len(cl)
        m = np.empty(B)
        for b in range(B):
            pick = rng.integers(0, k, k); v = np.concatenate([cl[i] for i in pick]); m[b] = v.mean()
    return np.percentile(m - base_mean, [5, 95])

def summ(x):
    x = np.asarray(x) * 100
    return f"n={len(x)} 평균 {x.mean():+.2f}% 중앙 {np.median(x):+.2f}% 상승 {np.mean(x>0)*100:.0f}% 최악 {x.min():+.1f}%"

def report(name, x, base, clusters=None, dates=None):
    lo, hi = boot_diff(x, base.mean(), clusters)
    print(f"  {name}: {summ(x)} | 기준 {base.mean()*100:+.2f}%(상승 {np.mean(base>0)*100:.0f}%) | 차이 90% [{lo*100:+.2f}, {hi*100:+.2f}]", end='')
    if dates is not None and len(x) >= 5:
        k = max(1, int(len(x) * 0.3)); o = np.argsort(dates)
        xs = np.asarray(x)[o]; print(f" | 최근30% {xs[-k:].mean()*100:+.2f}% | 좋은2개뺀 {np.sort(x)[:-2].mean()*100:+.2f}%", end='')
    print()

# ---------- 164: AI 반도체·광통신 갭 하락 ≤ -8% 시가 매수 ----------
print('=== 164 갭 하락 시가 매수 ===')
syms = ['CRDO','MRVL','AVGO','NVDA','AMD','MU','LITE','COHR','ANET','SMCI','CIEN','AAOI','FN']
rows, base = [], {'oc': [], 'o1': [], 'o5': []}
for s in syms:
    d = load(s); c = d.close; o = d.open
    gap = o / c.shift(1) - 1
    oc = c / o - 1; o1 = c.shift(-1) / o - 1; o5 = c.shift(-5) / o - 1
    ok = o5.notna() & gap.notna()
    base['oc'] += list(oc[ok]); base['o1'] += list(o1[ok]); base['o5'] += list(o5[ok])
    for th in [-0.08, -0.10, -0.15]:
        sig = gap[ok & (gap <= th)]
        last = None
        for t in sig.index:
            i = d.index.get_loc(t)
            if last is not None and i - last <= 5: continue
            last = i
            rows.append(dict(sym=s, date=t, th=th, gap=gap[t], oc=oc[t], o1=o1[t], o5=o5[t]))
R = pd.DataFrame(rows)
for k in base: base[k] = np.array(base[k])
for th in [-0.08, -0.10, -0.15]:
    r = R[R.th == th]
    print(f' 문턱 {th:.0%}: {len(r)}건 · 독립 날짜 {r.date.nunique()} · 종목 {r.sym.nunique()}')
    for k, nm in [('oc', '시가→그날 종가'), ('o1', '시가→다음 날 종가'), ('o5', '시가→5일 뒤 종가')]:
        report(nm, r[k].values, base[k], clusters=r.date.dt.strftime('%Y%m%d').values, dates=r.date.values)
r = R[(R.th == -0.08) & (R.date >= '2020-01-01')]
print(' 2020~ 문턱 -8%:', len(r))
for k in ['oc', 'o5']: report(k, r[k].values, base[k], clusters=r.date.dt.strftime('%Y%m%d').values, dates=r.date.values)
print(' 최근 10건(-8%):'); print(R[R.th == -0.08].sort_values('date').tail(10)[['sym','date','gap','oc','o5']].round(3).to_string(index=False))
R.to_csv(f'{D}/h164_rows.csv', index=False)

# ---------- 165: MRVL 실적 다음 날 ----------
print('\n=== 165 MRVL 실적 반응 ===')
post = ['2007-08-23','2007-11-27','2008-03-06','2008-05-29','2008-08-28','2008-12-02','2009-03-05','2009-05-28','2009-08-27','2009-12-03',
 '2010-03-04','2010-05-20','2010-08-19','2010-11-18','2011-03-03','2011-05-26','2011-08-18','2011-11-17','2012-02-23','2012-05-17','2012-08-16','2012-11-15',
 '2013-02-21','2013-05-23','2013-08-22','2013-11-21','2014-02-20','2014-05-22','2014-08-21','2014-11-20','2015-02-19','2015-05-21',
 '2016-11-17','2017-03-02','2017-05-25','2017-08-24','2017-11-28','2018-03-08','2018-05-31','2018-09-06','2018-12-04','2019-03-07','2019-05-30','2019-08-29','2019-12-03',
 '2020-03-04','2020-05-28','2020-08-27','2020-12-03','2021-03-03','2021-06-07','2021-08-26','2021-12-02','2022-03-03','2022-05-26','2022-08-25','2022-12-01',
 '2023-03-02','2023-05-25','2023-08-24','2023-11-30','2024-03-07','2024-05-30','2024-08-29','2024-12-03','2025-03-05','2025-05-29','2025-08-28','2025-12-02',
 '2026-03-05','2026-05-27','2026-08-27']
d = load('MRVL'); c = d.close; o = d.open
r1 = c.shift(-1) / c - 1; gapn = o.shift(-1) / c - 1; o5 = c.shift(-6) / o.shift(-1) - 1
ev = []
for s in post:
    t = pd.Timestamp(s)
    if t not in d.index: print('  없음', s); continue
    ev.append(dict(date=t, r1=r1[t], gap=gapn[t], o5=o5[t]))
E = pd.DataFrame(ev).dropna(subset=['r1'])
allr1 = r1.dropna().values
report('다음 날(종가→종가)', E.r1.values, allr1, dates=E.date.values)
eo5 = E.dropna(subset=['o5'])
allo5 = (c.shift(-5) / o - 1).dropna().values
report('다음 날 시가→5일', eo5.o5.values, allo5, dates=eo5.date.values)
s = np.sign(E.r1.values); prev = s[:-1]; cur = s[1:]
pd_ = cur[prev < 0]; pu = cur[prev > 0]
print(f'  직전 하락 뒤 하락 {np.mean(pd_<0)*100:.0f}% (n={len(pd_)}) · 직전 상승 뒤 하락 {np.mean(pu<0)*100:.0f}% (n={len(pu)})')
streak = 0
for v in s[::-1]:
    if v < 0: streak += 1
    else: break
print('  최근 연속 하락 수(12/1 발표 전까지):', streak, '· 최근 8번:', np.round(E.r1.values[-8:] * 100, 1))
E2 = E[E.date >= '2016-01-01']; report('2016~ 다음 날', E2.r1.values, allr1, dates=E2.date.values)
print('  실적 다음 날 |움직임| 평균 %.1f%% vs 아무 날 %.1f%%' % (np.abs(E.r1).mean() * 100, np.abs(allr1).mean() * 100))

# ---------- 166: 연준 인상 ----------
print('\n=== 166 연준 인상 주변 ===')
t1 = fred('DFEDTAR'); t2 = fred('DFEDTARU')
ch = pd.concat([t1.diff()[t1.diff() != 0].dropna(), t2.diff()[t2.diff() != 0].dropna()])
hikes = ch[(ch > 0)]
hikes = hikes[hikes.index >= '1986-01-01']
for nm, ser, start in [('SOX', fred('NASDAQSOX'), '2004-09-01'), ('NDX', fred('NASDAQ100'), '1986-01-01')]:
    ser = ser[ser.index >= start]; idx = ser.index
    out = []
    for t, sz in hikes.items():
        if t < idx[0] or t > idx[-1]: continue
        i = idx.searchsorted(t)
        if i - 7 < 0 or i + 6 >= len(idx): continue
        p = ser.values
        out.append(dict(date=t, sz=sz, pre=p[i-2]/p[i-7]-1, win=p[i+1]/p[i-2]-1, post=p[i+6]/p[i+1]-1,
                        below200=p[i-2] < ser.rolling(200).mean().values[i-2]))
    H = pd.DataFrame(out)
    p = ser.values
    b5 = p[5:] / p[:-5] - 1; b3 = p[3:] / p[:-3] - 1
    print(f' {nm}: 인상 {len(H)}번 ({H.date.min().date()}~{H.date.max().date()})')
    report('앞 5일(D-7→D-2)', H.pre.values, b5, dates=H.date.values)
    report('결정 창(D-2→D+1)', H.win.values, b3, dates=H.date.values)
    report('뒤 5일(D+1→D+6)', H.post.values, b5, dates=H.date.values)
    for lab, sub in [('2015~', H[H.date >= '2015-01-01']), ('200일선 아래', H[H.below200]), ('0.5%p 이상', H[H.sz >= 0.5])]:
        if len(sub) >= 3:
            print(f'  [{lab}] n={len(sub)} 결정 창 {sub.win.mean()*100:+.2f}%(상승 {np.mean(sub.win>0)*100:.0f}%) · 뒤 5일 {sub.post.mean()*100:+.2f}%(상승 {np.mean(sub.post>0)*100:.0f}%)', end='')
            lo, hi = boot_diff(sub.win.values, b3.mean()); print(f' · 창 차이 90% [{lo*100:+.2f},{hi*100:+.2f}]')
    if nm == 'SOX': print('  2026-09 인상:', H[H.date >= '2026-01-01'][['date','pre','win','post']].round(4).to_string(index=False))

# ---------- 167: SOXX 급등 다음 날 갭 하락 ----------
print('\n=== 167 SOXX 급등 다음 날 갭 하락 ===')
d = load('SOXX'); c = d.close; o = d.open
ret = c / c.shift(1) - 1; gap = o / c.shift(1) - 1
oc = c / o - 1; o5 = c.shift(4) * 0 + c.shift(-4) / o - 1  # 시가 → 그날 포함 5거래일째 종가
ok = o5.notna() & gap.notna() & ret.shift(1).notna()
def sigset(up, g):
    s = (ret.shift(1) >= up) & (gap <= g) & ok
    ds = list(s[s].index); keep = []; last = None
    for t in ds:
        i = d.index.get_loc(t)
        if last is None or i - last > 5: keep.append(t)
        last = i
    return keep
for up, g in [(0.04, -0.015), (0.04, -0.01), (0.04, -0.025), (0.03, -0.015)]:
    ks = sigset(up, g); gd = ok & (gap <= g)
    print(f' 전날 ≥{up:+.0%} & 갭 ≤{g:+.1%}: {len(ks)}국면')
    if len(ks) == 0: continue
    report('  시가→그날 종가 vs 그냥 갭하락', oc[ks].values, oc[gd].values, dates=np.array(ks))
    report('  시가→그날 종가 vs 아무 날', oc[ks].values, oc[ok].values, dates=np.array(ks))
    report('  시가→5일째 종가 vs 그냥 갭하락', o5[ks].values, o5[gd].values, dates=np.array(ks))
    if up == 0.04 and g == -0.015:
        print('   날짜:', [str(t.date()) for t in ks])
        k2 = [t for t in ks if t >= pd.Timestamp('2020-01-01')]
        if k2: report('  2020~ 시가→그날 종가 vs 갭하락', oc[k2].values, oc[gd].values)
print('\n오늘 기준: SOXX 12/1 종가 %.2f, 12/1 수익 %+.2f%%' % (c.iloc[-1], ret.iloc[-1] * 100))

# ---------- 견고성(결과 본 뒤 추가 — 변형 수에 셈) ----------
print('\n=== 견고성 ===')
d = load('SOXX'); c = d.close; o = d.open
ret = c / c.shift(1) - 1; gap = o / c.shift(1) - 1; o5 = c.shift(-4) / o - 1; oc = c / o - 1
ma200 = c.rolling(200).mean(); ok = o5.notna() & gap.notna()
ks = sigset(0.04, -0.015)
k_ex = [t for t in ks if not (pd.Timestamp('2008-01-01') <= t < pd.Timestamp('2010-01-01'))]
gd = ok & (gap <= -0.015)
report('167 2008~09 뺀 시가→5일 vs 갭하락', o5[k_ex].values, o5[gd].values, dates=np.array(k_ex))
gd200 = gd & (c.shift(1) < ma200.shift(1))
k200 = [t for t in ks if c.shift(1)[t] < ma200.shift(1)[t]]
report('167 200일선 아래만 vs 200일선 아래 갭하락', o5[k200].values, o5[gd200].values, dates=np.array(k200))
# 다음 날 시가 기준(갭 날 종가에 판단 → 다음 날 시가 진입) 반대 검사: 갭 날 종가 → 4일 뒤 종가
c4 = c.shift(-4) / c - 1
report('167 갭 날 종가→4일 뒤 vs 갭하락 날 종가→4일', c4[ks].dropna().values, c4[gd].dropna().values)
print('  국면별 시가→5일:', [(str(t.date()), round(o5[t]*100,1)) for t in ks])
for nm, ser, start in [('SOX', fred('NASDAQSOX'), '2004-09-01'), ('NDX', fred('NASDAQ100'), '1986-01-01')]:
    ser = ser[ser.index >= start]; idx = ser.index; p = ser.values; b5 = p[5:] / p[:-5] - 1
    for lab, lo_ in [('2015~', '2015-01-01'), ('2004~', '2004-01-01')]:
        pre = []
        for t in hikes.index:
            if t < pd.Timestamp(lo_) or t < idx[0]: continue
            i = idx.searchsorted(t)
            if i - 7 < 0 or i + 6 >= len(idx): continue
            pre.append(p[i-2] / p[i-7] - 1)
        report(f'166 {nm} {lab} 앞 5일', np.array(pre), b5)
