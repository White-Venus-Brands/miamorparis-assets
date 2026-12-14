import sys, json, math, re
import numpy as np
sys.path.insert(0, ".")
from seg import chunks
import importlib
sys.path.insert(0, "/home/claude/miamorparis-assets/posts/2026-12-08-story-part1")
import os
M = importlib.import_module(os.environ['MOD'])
PL_ = M.PL
if os.environ.get('ALT0'): PL_ = [(PL_[0][0], PL_[0][1], [(PL_[0][2][0][0], os.environ['ALT0'])] + list(PL_[0][2][1:]))] + list(PL_[1:])
LINES = [t.replace('*', '') for (_, _, segs) in PL_ for (_, t) in segs] + [os.environ["ANCHOR_LINE"]]
def w(s):
    n = len(s.replace('"', '').replace('…', '').replace('“', '').replace('”', ''))
    n += 14 * s.count('1.5') + 10 * s.count('127') + 12 * s.count('1 in 100')
    return n
fn = sys.argv[1]
C, T = chunks(fn); M_ = len(C); K = len(LINES)
ch = [w(l) for l in LINES]; tot = C[-1][1] - C[0][0]; rate = tot / sum(ch)
INF = 1e18; dp = np.full((K + 1, M_ + 1), INF); bk = np.zeros((K + 1, M_ + 1), int); dp[0][0] = 0
for k in range(K):
    for s in range(M_):
        if dp[k][s] >= INF: continue
        for e in range(s + 1, M_ + 1):
            if K - k - 1 > M_ - e: break
            if k == K - 1 and e != M_: continue
            d = C[e - 1][1] - C[s][0]; exp = rate * ch[k]; gap = (C[e][0] - C[e - 1][1]) if e < M_ else 0.5
            cost = math.log(max(d, 0.05) / exp) ** 2 - 0.15 * min(gap, 0.8)
            if dp[k][s] + cost < dp[k + 1][e]: dp[k + 1][e] = dp[k][s] + cost; bk[k + 1][e] = s
e = M_; res = []
for k in range(K, 0, -1):
    s = bk[k][e]; res.append((C[s][0], C[e - 1][1])); e = s
res = res[::-1]
for l, (s, e) in zip(LINES, res): print(f"{s:6.2f}-{e:6.2f} ({e-s:4.2f}s, {w(l)/(e-s):4.1f}c/s) {l}")
json.dump(dict(T=T, lines=[(l, s, e) for l, (s, e) in zip(LINES, res)]), open(os.environ["ALIGN"], "w"), ensure_ascii=False)
