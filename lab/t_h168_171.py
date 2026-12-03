"""12/3 가설 연구원 — 장부 168~171 (56-10 문서).
자료: 야후 일봉 ^SOX(1994-05~) · SOXX(2001-07~) · SOXL(2010-03~), 2026-12-02 종가까지(분할 조정 종가·시가).
실행: python3 -I t_h168_171.py <자료 폴더>   (파일: SOX_y.csv · SOXX_y.csv · SOXL_y.csv)
"""
import sys, numpy as np, pandas as pd
D = sys.argv[1] if len(sys.argv) > 1 else '.'
rng = np.random.default_rng(11); B = 10000

def load(s):
    d = pd.read_csv(f'{D}/{s}_y.csv', parse_dates=['datetime']).set_index('datetime')
    return d[['open', 'high', 'low', 'close']].astype(float)

def boot(x, base_mean, clusters=None):
    x = np.asarray(x); n = len(x)
    if clusters is None:
        m = x[rng.integers(0, n, (B, n))].mean(1)
    else:
        cl = pd.Series(x).groupby(np.asarray(clusters)).apply(list).tolist(); k = len(cl); m = np.empty(B)
        for b in range(B):
            m[b] = np.concatenate([cl[i] for i in rng.integers(0, k, k)]).mean()
    return np.percentile(m - base_mean, [5, 95])

def rep(name, x, base, dates=None, clusters=None):
    x = np.asarray(x, float); base = np.asarray(base, float)
    if len(x) == 0: print(f'  {name}: 0건'); return
    lo, hi = boot(x, base.mean(), clusters)
    s = (f'  {name}: n={len(x)} 평균 {x.mean()*100:+.2f}% 중앙 {np.median(x)*100:+.2f}% 상승 {np.mean(x>0)*100:.0f}% 최악 {x.min()*100:+.1f}%'
         f' | 기준 {base.mean()*100:+.2f}%({np.mean(base>0)*100:.0f}%) | 차이 90% [{lo*100:+.2f},{hi*100:+.2f}]')
    if dates is not None and len(x) >= 5:
        o = np.argsort(np.asarray(dates)); k = max(1, int(len(x) * .3))
        s += f' | 최근30% {x[o][-k:].mean()*100:+.2f}% | 좋은2개뺀 {np.sort(x)[:-2].mean()*100:+.2f}%'
    print(s)

def episodes(mask, gap_days):
    idx = list(mask[mask].index); keep = []; last = None; pos = {t: i for i, t in enumerate(mask.index)}
    for t in idx:
        i = pos[t]
        if last is None or i - last > gap_days: keep.append(t)
        last = i
    return keep

# ---------- 168: 167을 ^SOX 1994~ (표본 밖 1994~2006) + 실제 SOXL ----------
print('=== 168 ===')
def h167(d, up=0.04, g=-0.015, lo=None, hi=None):
    c, o = d.close, d.open
    ret = c / c.shift(1) - 1; gap = o / c.shift(1) - 1
    oc = c / o - 1; o5 = c.shift(-4) / o - 1
    ok = o5.notna() & gap.notna() & ret.shift(1).notna() & (gap.abs() < 0.5)
    if lo: ok &= d.index >= pd.Timestamp(lo)
    if hi: ok &= d.index <= pd.Timestamp(hi)
    ks = episodes((ret.shift(1) >= up) & (gap <= g) & ok, 5)
    gd = ok & (gap <= g)
    return ks, oc, o5, gd
sox = load('SOX')
for lab, lo, hi in [('표본 밖 1994~2006', None, '2006-12-31'), ('전체 1994~', None, None), ('2007~(167 기간)', '2007-01-01', None)]:
    ks, oc, o5, gd = h167(sox, lo=lo, hi=hi)
    print(f' ^SOX {lab}: {len(ks)}국면')
    rep('시가→그날 종가 vs 갭하락', oc[ks], oc[gd], dates=ks)
    rep('시가→5일째 vs 갭하락', o5[ks], o5[gd], dates=ks)
    if lab.startswith('표본 밖'): print('   국면:', [(str(t.date()), round(o5[t]*100, 1)) for t in ks])
ks, oc, o5, gd = h167(sox, g=-0.01, hi='2006-12-31'); print(' ^SOX 표본 밖 갭 ≤−1%:', len(ks)); rep('시가→5일째 vs 갭하락', o5[ks], o5[gd], dates=ks)
# 실제 SOXL: 신호는 SOXX, 진입 SOXL 시가
soxx = load('SOXX'); soxl = load('SOXL')
ks, _, _, gd = h167(soxx, lo='2010-03-15')
lc, lo_ = soxl.close, soxl.open; l5 = lc.shift(-4) / lo_ - 1; loc = lc / lo_ - 1
ks2 = [t for t in ks if t in l5.index and pd.notna(l5[t])]
gdl = [t for t in gd[gd].index if t in l5.index and pd.notna(l5[t])]
print(f' 실제 SOXL(신호 SOXX) {len(ks2)}국면')
rep('SOXL 시가→그날 종가 vs SOXX 갭하락 날 SOXL', loc[ks2], loc[gdl], dates=ks2)
rep('SOXL 시가→5일째 vs SOXX 갭하락 날 SOXL', l5[ks2], l5[gdl], dates=ks2)
print('   국면:', [(str(t.date()), round(l5[t]*100, 1)) for t in ks2])
print(' 오늘 진행 중: ^SOX 12/1 %+.2f%% · 12/2 갭 %+.2f%% · 12/2 시가→종가 %+.2f%%' % (
    (sox.close.iloc[-2]/sox.close.iloc[-3]-1)*100, (sox.open.iloc[-1]/sox.close.iloc[-2]-1)*100, (sox.close.iloc[-1]/sox.open.iloc[-1]-1)*100))
print('   SOXX 12/2 시가 %.2f 종가 %.2f · SOXL 시가 %.2f 종가 %.2f' % (soxx.open.iloc[-1], soxx.close.iloc[-1], soxl.open.iloc[-1], soxl.close.iloc[-1]))

# ---------- 169: 꺾임 선 전부 vs 절반 ----------
print('\n=== 169 ===')
def trails(c, start_lo=None, start_hi=None, first=0.07, second=0.07, b2=False):
    p = c.values; idx = c.index; A, Bv, B2v, hit, years, shake = [], [], [], [], [], []
    for s in range(0, len(p) - 61, 5):
        if start_lo and idx[s] < pd.Timestamp(start_lo): continue
        e = s + 60; buy = p[s]
        mx = buy; ia = None
        for i in range(s + 1, e + 1):
            mx = max(mx, p[i])
            if p[i] < mx * (1 - first): ia = i; break
        if ia is None:
            r = p[e] / buy - 1; A.append(r); Bv.append(r); B2v.append(r); hit.append(False)
        else:
            ra = p[ia] / buy - 1; A.append(ra); hit.append(True)
            # 흔들림: 판 뒤 20일 안 판 값 +5% 넘게 회복
            shake.append(np.max(p[ia+1:min(ia+21, len(p))]) > p[ia] * 1.05 if ia + 1 < len(p) else False)
            mx2 = p[ia]; ib = e
            for i in range(ia + 1, e + 1):
                mx2 = max(mx2, p[i])
                if p[i] < mx2 * (1 - second): ib = i; break
            Bv.append(0.5 * ra + 0.5 * (p[ib] / buy - 1))
            B2v.append(0.5 * ra + 0.5 * (p[e] / buy - 1))
        years.append(idx[s].year)
    return np.array(A), np.array(Bv), np.array(B2v), np.array(hit), np.array(years), np.array(shake)
def yboot(d, years):
    ys = np.unique(years); g = {y: d[years == y] for y in ys}; m = np.empty(B)
    for b in range(B):
        m[b] = np.concatenate([g[y] for y in rng.choice(ys, len(ys))]).mean()
    return np.percentile(m, [5, 95])
c = soxx.close
for lab, kw in [('주 판정(2001~, −7%/−7%)', {}), ('2020~', {'start_lo': '2020-01-01'}), ('첫 선 −10%', {'first': 0.10}), ('둘째 선 −10%', {'second': 0.10})]:
    A, Bv, B2v, hit, yrs, sh = trails(c, **kw)
    lo, hi = yboot(A - Bv, yrs); lo2, hi2 = yboot(A - B2v, yrs)
    print(f' {lab}: 보유 {len(A)} · 선 닿음 {hit.mean()*100:.0f}% · 흔들림 {sh.mean()*100:.0f}%')
    for nm, v in [('A 전부', A), ('B 절반→다시 −7%', Bv), ('B2 절반→60일', B2v)]:
        print(f'   {nm}: 평균 {v.mean()*100:+.2f}% 중앙 {np.median(v)*100:+.2f}% 최악 {v.min()*100:+.1f}% 5%분위 {np.percentile(v,5)*100:+.1f}%')
    print(f'   A−B {np.mean(A-Bv)*100:+.2f}%p [{lo*100:+.2f},{hi*100:+.2f}] · A−B2 {np.mean(A-B2v)*100:+.2f}%p [{lo2*100:+.2f},{hi2*100:+.2f}]')

# ---------- 170: 사상 최고 −35% 처음 ----------
print('\n=== 170 ===')
c = sox.close; p = c.values; ath = c.cummax(); dd = c / ath - 1
fw = {h: c.shift(-h) / c - 1 for h in (20, 60, 120)}
for th in [-0.35, -0.30, -0.40, -0.50]:
    m = (dd <= th) & (dd.shift(1) > th)
    ks = episodes(m, 60)
    print(f' 문턱 {th:.0%}: {len(ks)}번 →', [str(t.date()) for t in ks])
    for h in (20, 60, 120):
        k = [t for t in ks if pd.notna(fw[h][t])]
        rep(f'{h}일', fw[h][k], fw[h].dropna(), dates=k)
allin = dd <= -0.35
for h in (60,):
    k = fw[h][allin].dropna(); rep('−35% 이하 모든 날 60일(겹침 — 참고)', k.values, fw[h].dropna(), clusters=k.index.year)
ks = episodes((dd <= -0.35) & (dd.shift(1) > -0.35), 60); k = [t for t in ks if t >= pd.Timestamp('2004-01-01') and pd.notna(fw[60][t])]
rep('2004~ −35% 60일', fw[60][k], fw[60].dropna(), dates=k)
print(' 지금: ^SOX 12/2 종가 %.0f · 사상 최고 %.0f(%s) · 고점 대비 %+.1f%%' % (p[-1], ath.iloc[-1], c.idxmax().date(), dd.iloc[-1]*100))
for t in episodes((dd <= -0.35) & (dd.shift(1) > -0.35), 60):
    i = c.index.get_loc(t); mn = p[i:i+121].min() / p[i] - 1
    print(f'   {t.date()} 이후 120일 안 최저 {mn*100:+.1f}% · 60일 {fw[60][t]*100 if pd.notna(fw[60][t]) else float("nan"):+.1f}%')

# ---------- 171: N일 연속 하락 ----------
print('\n=== 171 ===')
dn = (c < c.shift(1)).astype(int)
streak = dn.groupby((dn == 0).cumsum()).cumsum()
fw5 = c.shift(-5) / c - 1
for n in [6, 5, 7, 8]:
    ks = list(streak[streak == n].index)
    for h, f in [(5, fw5), (20, fw[20]), (60, fw[60])]:
        k = [t for t in ks if pd.notna(f[t])]
        rep(f'{n}일 연속 → {h}일', f[k], f.dropna(), dates=k)
    if n in (8,): print('   날짜:', [str(t.date()) for t in ks])
ks = [t for t in streak[streak == 6].index if t >= pd.Timestamp('2004-01-01')]
k = [t for t in ks if pd.notna(fw[20][t])]; rep('2004~ 6일 → 20일', fw[20][k], fw[20].dropna(), dates=k)
print(' 지금 연속 하락:', int(streak.iloc[-1]))

# ---------- 견고성(결과 본 뒤 추가 — 변형 수에 셈) ----------
print('\n=== 견고성 ===')
g = sox.open / sox.close.shift(1) - 1
print(' ^SOX 갭 ≤−1.5%% 날 수: 1994~2006 %d · 2007~ %d' % (((g <= -0.015) & (sox.index < '2007-01-01')).sum(), ((g <= -0.015) & (sox.index >= '2007-01-01')).sum()))
# 169: 산 날 SOXX 200일선 아래(하락장)만
c = soxx.close; ma = c.rolling(200).mean()
A, Bv, B2v, hit, yrs, sh = trails(c)
starts = [c.index[s] for s in range(0, len(c) - 61, 5)]
below = np.array([c[t] < ma[t] if pd.notna(ma[t]) else False for t in starts])
d1 = (A - Bv)[below]; lo, hi = yboot(d1, yrs[below])
print(f' 169 200일선 아래에서 산 보유 {below.sum()}개: A {A[below].mean()*100:+.2f}% B {Bv[below].mean()*100:+.2f}% 최악 A {A[below].min()*100:+.1f}% B {Bv[below].min()*100:+.1f}% · A−B {d1.mean()*100:+.2f}%p [{lo*100:+.2f},{hi*100:+.2f}]')
# 169: 2001-2003·2008 하락 해 연도만
bear = np.isin(yrs, [2001, 2002, 2008, 2022])
d2 = (A - Bv)[bear]; print(f' 169 하락 해(2001·2002·2008·2022) {bear.sum()}개: A−B {d2.mean()*100:+.2f}%p · B 최악 {Bv[bear].min()*100:+.1f}% vs A {A[bear].min()*100:+.1f}%')
# 171: 2026-10-16 8일 연속 뒤
cs = sox.close; t = pd.Timestamp('2026-10-16'); i = cs.index.get_loc(t)
print(' 171 2026-10-16 8일 연속 뒤: 5일 %+.1f%% · 20일 %+.1f%%' % ((cs.iloc[i+5]/cs.iloc[i]-1)*100, (cs.iloc[i+20]/cs.iloc[i]-1)*100))
ks = [t for t in streak[streak == 6].index if t < pd.Timestamp('2004-01-01') and pd.notna(fw[20][t])]
rep('171 1994~2003 6일 → 20일', fw[20][ks], fw[20].dropna(), dates=ks)
# 170 견고성: 사상 최고 대신 1년(252일) 최고 — 2000년 고점이 2014~2017년 신호를 오염시키는지
hi1 = c.rolling(252, min_periods=200).max(); dd1 = c / hi1 - 1
ks = episodes((dd1 <= -0.35) & (dd1.shift(1) > -0.35), 60)
print(' 170 1년 고점 −35% 처음:', [str(t.date()) for t in ks])
for h in (20, 60, 120):
    k = [t for t in ks if pd.notna(fw[h][t])]; rep(f'{h}일', fw[h][k], fw[h].dropna(), dates=k)
ma200 = soxx.close.rolling(200).mean()
print(' 지금 SOXX 종가 %.2f · 200일선 %.2f · 50일선 %.2f' % (soxx.close.iloc[-1], ma200.iloc[-1], soxx.close.rolling(50).mean().iloc[-1]))
