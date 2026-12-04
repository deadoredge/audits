"""Design grid on Jan-Jun ONLY. Prints the top configs and the robustness of each knob.
Jul-Nov is not touched here."""
import itertools, sys
import pandas as pd
from bt2 import load2, run2, stats

tag = sys.argv[1] if len(sys.argv) > 1 else "10"
df = load2(tag)
des = df[:"2026-06-30 23:59"]
days = (des.index[-1] - des.index[0]).days
rows = []
for thr, ce, we, (xmode, hold), cx in itertools.product(
        [0.8, 0.85, 0.9], [2, 3, 4], [5, 15],
        [("time", 15), ("time", 30), ("time", 60), ("sig", 180)], [2, 3, 4]):
    s = stats(run2(des, thr=thr, ce=ce, we=we, hold=hold, xmode=xmode, cx=cx), days)
    rows.append(dict(thr=thr, ce=ce, we=we, exit=f"{xmode}{hold}", cx=cx, **s))
g = pd.DataFrame(rows)
g.to_csv(Path := f"../out/grid_{tag}_design.csv", index=False)
pd.set_option("display.width", 200)
print(g.sort_values("bp_day", ascending=False).head(15).round(2).to_string(index=False))
for k in ["thr", "ce", "we", "exit", "cx"]:
    print(g.groupby(k)[["net", "bp_day", "t"]].median().round(2).T.to_string(), "\n")
print("share of configs with net>0:", (g.net > 0).mean().round(2))
