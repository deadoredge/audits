"""GJR-GARCH(1,1) + 2-state drift HMM, exactly as the DSI study PDF (page 2).

r      1-min close-to-close return, in %
s2_t = w + (a + g*I[r_{t-1}<0]) * r_{t-1}^2 + b * s2_{t-1}     (forecast for r_t)
p_t  = normalise( (p_{t-1} @ P) * N(r_t; +/-u, s_t) )
q_t  = (p_t @ P)[UP]   = model's chance the NEXT minute is in the UP drift
"""
import numpy as np
from numba import njit

PDF_PARAMS = dict(u=0.0126, stay=0.9333, w=2.4e-4, a=0.0, g=0.171, b=0.778)


@njit(cache=True)
def _filter(r, ok, u, stay, w, a, g, b):
    n = r.shape[0]
    q = np.full(n, 0.5)
    s2 = w / max(1e-9, 1.0 - a - g / 2 - b)
    pu = 0.5
    for t in range(n):
        if not ok[t]:          # gap in the data: reset belief, keep vol
            pu = 0.5
            q[t] = 0.5
            continue
        rt = r[t]
        s = np.sqrt(s2)
        prior = pu * stay + (1 - pu) * (1 - stay)
        lu = np.exp(-0.5 * ((rt - u) / s) ** 2)
        ld = np.exp(-0.5 * ((rt + u) / s) ** 2)
        num = prior * lu
        den = num + (1 - prior) * ld
        pu = num / den if den > 0 else 0.5
        q[t] = pu * stay + (1 - pu) * (1 - stay)
        neg = 1.0 if rt < 0 else 0.0
        s2 = w + (a + g * neg) * rt * rt + b * s2
    return q


def chance_up(close, ok, **kw):
    """close: bid closes; ok[t] False where bar t does not follow bar t-1 by 1 min."""
    p = {**PDF_PARAMS, **kw}
    r = np.zeros_like(close)
    r[1:] = (close[1:] / close[:-1] - 1) * 100
    return _filter(r, ok, p["u"], p["stay"], p["w"], p["a"], p["g"], p["b"])
