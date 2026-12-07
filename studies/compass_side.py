"""Does the Compass side (D + H4 structure agree) point the right way? At each killzone start (13:30 / 19:30 UTC+7),
side = D+H4 (causal). Outcome: price move over the next 4h / 24h in the side's direction, in ATR(15m) units, and how
often it is positive. Compared with 'no side' times. Run: python studies/compass_side.py"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import biasflow as bf  # noqa: E402
import engine  # noqa: E402
import ict  # noqa: E402
from studies.biasflow_htf import tf_series  # noqa: E402

df = engine._read_csv("data/xau_5m.csv.gz")
if df.index.tz is None:
    df.index = df.index.tz_localize("UTC")
d15 = ict.resample(df, "15m")
end15 = d15.index + pd.Timedelta(minutes=15)
st = {}
for name, rule, span in bf.TFS[:2]:
    s = tf_series(df, rule, span)
    st[name] = s.reindex(s.index.union(end15)).ffill().reindex(end15)
atr = (d15["High"] - d15["Low"]).rolling(14).mean()
close = d15["Close"]
rows = []
for t in end15:
    lt = t.tz_convert(bf.ICT)
    if (lt.hour, lt.minute) not in ((13, 30), (19, 30)) or lt.weekday() >= 5:
        continue
    d, h4 = st["D"].get(t), st["H4"].get(t)
    side = 1 if d == h4 == "bull" else -1 if d == h4 == "bear" else 0
    i = end15.get_loc(t)
    a = atr.iloc[i]
    if not np.isfinite(a) or a <= 0:
        continue
    out = {}
    for hrs in (4, 24):
        j = end15.searchsorted(t + pd.Timedelta(hours=hrs)) - 1
        if j <= i or j >= len(close):
            break
        out[hrs] = (close.iloc[j] - close.iloc[i]) / a
    if len(out) == 2:
        rows.append((t, side, out[4], out[24]))
r = pd.DataFrame(rows, columns=["t", "side", "m4", "m24"])
split = r["t"].iloc[int(len(r) * 0.7)]
print(f"{len(r)} killzone starts, {r.t.iloc[0]:%Y-%m-%d} -> {r.t.iloc[-1]:%Y-%m-%d}")
for lab, g in (("BUY side", r[r.side == 1]), ("SELL side", r[r.side == -1]), ("with side (both)", r[r.side != 0])):
    m4, m24 = g.m4 * g.side, g.m24 * g.side
    old, new = g.t < split, g.t >= split
    t24 = m24.mean() / m24.std(ddof=1) * np.sqrt(len(m24))
    print(f"{lab:18} n={len(g):3}  4h: right {100 * (m4 > 0).mean():.0f}%  avg {m4.mean():+.2f} ATR · "
          f"24h: right {100 * (m24 > 0).mean():.0f}%  avg {m24.mean():+.2f} ATR (older {m24[old].mean():+.2f} / newest "
          f"{m24[new].mean():+.2f}) t={t24:.2f}")
g = r[r.side == 0]
print(f"no side (mixed)    n={len(g):3}  24h abs move {g.m24.abs().mean():.2f} ATR vs with side {r[r.side != 0].m24.abs().mean():.2f}")
