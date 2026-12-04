"""DSI 20 / 30: refit the GJR + 2-state HMM on Jan-Jun by likelihood, then run the DSI 10 checks
(markout vs the model's own ceiling, spread vs confidence, net per confidence x spread x hold cell).
Usage: py -3.14 fit_and_check.py 20
"""
import sys, itertools
import numpy as np, pandas as pd
from numba import njit
from bt2 import load2
from model import _filter

tag = sys.argv[1]


@njit(cache=True)
def loglik(r, ok, u, stay, w, a, g, b):
    s2 = w / max(1e-9, 1.0 - a - g / 2 - b)
    pu = 0.5
    ll = 0.0
    for t in range(r.shape[0]):
        if not ok[t]:
            pu = 0.5
            continue
        rt = r[t]
        s = np.sqrt(s2)
        prior = pu * stay + (1 - pu) * (1 - stay)
        lu = np.exp(-0.5 * ((rt - u) / s) ** 2) / s
        ld = np.exp(-0.5 * ((rt + u) / s) ** 2) / s
        den = prior * lu + (1 - prior) * ld
        if den > 0:
            ll += np.log(den)
            pu = prior * lu / den
        neg = 1.0 if rt < 0 else 0.0
        s2 = w + (a + g * neg) * rt * rt + b * s2
    return ll


df = load2(tag)
mid = df.mid.values
r = np.r_[0.0, np.diff(mid) / mid[:-1] * 100]
ok = df.ok.values
des = (df.index < "2026-07-01")
rd, okd = r[des], ok[des]

# 1) drift size and regime length, GJR at the DSI 10 values
v = rd[okd].var()
best = None
for u, L in itertools.product([0.004, 0.006, 0.008, 0.010, 0.0126, 0.015, 0.018, 0.022],
                              [10, 15, 20, 30, 40, 60, 90]):
    stay = 1 - 1 / L
    ll = loglik(rd, okd, u, stay, 2.4e-4, 0.0, 0.171, 0.778)
    if best is None or ll > best[0]:
        best = (ll, u, L)
_, u, L = best
stay = 1 - 1 / L
# 2) GJR around a persistence grid, with w set so the long-run variance matches the data
bestg = None
for g, b in itertools.product([0.05, 0.1, 0.17, 0.25], [0.6, 0.7, 0.78, 0.85, 0.9]):
    if g / 2 + b >= 0.99:
        continue
    w = v * (1 - g / 2 - b)
    ll = loglik(rd, okd, u, stay, w, 0.0, g, b)
    if bestg is None or ll > bestg[0]:
        bestg = (ll, w, g, b)
_, w, g, b = bestg
print(f"DSI {tag} fit on Jan-Jun: drift u={u}%/min, regime {L} min (stay {stay:.4f}), "
      f"GJR w={w:.2e} g={g} b={b}")

q = _filter(r, ok, u, stay, w, 0.0, g, b)
t = df.tmin.values
sp = df.sp_bp.values
lam = 2 * stay - 1
print(f"model ceiling (perfect regime knowledge): {u * 100 / (1 - lam):.1f} bp;  median spread {np.median(sp):.1f} bp")

# 3) markout after >=80% signals
d = np.where(q > .8, 1, np.where(q < .2, -1, 0))
per = np.where(df.index < "2026-07-01", "design", "test")
line = []
for k in [5, 15, 30, 60, 120]:
    j = np.minimum(np.arange(len(t)) + k, len(t) - 1)
    m = (d != 0) & (t[j] - t == k)
    mv = d[m] * (mid[j[m]] / mid[m] - 1) * 1e4
    line.append(f"{k}m {mv.mean():+.1f}")
print("move after >=80% signal (bp):", " | ".join(line))

# 4) spread vs confidence
conf = np.abs(q - .5) + .5
cb = pd.cut(conf, [.5, .6, .7, .8, .9, 1.0])
print("spread bp by confidence:", pd.Series(sp).groupby(cb, observed=True).mean().round(1).to_dict())

# 5) net per cell: cross the spread at minute close both ways
rows = []
i = np.arange(1, len(q) - 121)
for H in [15, 30, 60, 120]:
    x = i + H
    m = t[x] - t[i] == H
    ii, xx = i[m], x[m]
    D = np.sign(q[ii] - .5)
    move = D * (mid[xx] / mid[ii] - 1) * 1e4
    rows.append(pd.DataFrame(dict(H=H, confb=pd.cut(conf[ii], [.5, .6, .7, .8, .9, 1.0]),
                                  spb=pd.cut(sp[ii], [0, 2, 4, 6, 9, 12, 20, 40]),
                                  net=move - sp[ii] / 2 - sp[xx] / 2, per=per[ii])))
E = pd.concat(rows)
tab = E.groupby(["H", "confb", "spb", "per"], observed=True).net.agg(["mean", "count"]).unstack("per")
tab = tab[tab[("count", "design")] > 300]
print("best cells by design net (bp):")
print(tab.sort_values(("mean", "design"), ascending=False).head(8).round(2).to_string())
print("cells with net > 0 in design:", int((tab[("mean", "design")] > 0).sum()), "of", len(tab),
      "| also > 0 in test:", int(((tab[("mean", "design")] > 0) & (tab[("mean", "test")] > 0)).sum()))
