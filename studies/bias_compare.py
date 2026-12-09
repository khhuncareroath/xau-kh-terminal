"""Which bias definition points the right way most often at killzone starts (13:30 / 19:30 UTC+7)?
Each timeframe's trend = biasflow's 3-bar swing structure, causal. Weekly = weeks of daily candles (Mon-Fri).
Outcome: move over the next 4h / 24h in the bias direction, in ATR(15m). Also counts how often the bias flips
(a flip = the side changed between consecutive killzones), because a flip-flopping bias is what hurts members.
Run: python studies/bias_compare.py"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import biasflow as bf  # noqa: E402
import engine  # noqa: E402
import ict  # noqa: E402
from studies.biasflow_htf import states, tf_series  # noqa: E402

df = engine._read_csv("data/xau_5m.csv.gz")
if df.index.tz is None:
    df.index = df.index.tz_localize("UTC")
d15 = ict.resample(df, "15m")
end15 = d15.index + pd.Timedelta(minutes=15)
st = {}
for name, rule, span in bf.TFS:
    s = tf_series(df, rule, span)
    st[name] = s.reindex(s.index.union(end15)).ffill().reindex(end15)
# live H1: a 15m close beyond the last CONFIRMED H1 swing flips H1 before the hour closes (biasflow.trend live=)
h1 = ict.resample(df, "1H")
hh, hl = h1["High"].to_numpy(), h1["Low"].to_numpy()
P = bf.PIVOT
shs, sls, sh, sl = [], [], np.nan, np.nan
for j in range(len(h1)):
    k = j - P
    if k >= P:
        if hh[k] == hh[k - P:k + P + 1].max():
            sh = hh[k]
        if hl[k] == hl[k - P:k + P + 1].min():
            sl = hl[k]
    shs.append(sh); sls.append(sl)
known = h1.index + pd.Timedelta(hours=1)
SH = pd.Series(shs, index=known).reindex(known.union(end15)).ffill().reindex(end15)
SL = pd.Series(sls, index=known).reindex(known.union(end15)).ffill().reindex(end15)
c15 = pd.Series(d15["Close"].to_numpy(), index=end15)
st["H1L"] = pd.Series(np.where(c15 > SH, "bull", np.where(c15 < SL, "bear", st["H1"].astype(object))), index=end15)
dd = ict.resample(df, "D")
wk = dd.resample("W-FRI").agg(ict.AGG).dropna()          # week ends Friday; known after Friday's daily close
ws = pd.Series(states(wk), index=dd.resample("W-FRI").apply(lambda x: x.index[-1] if len(x) else pd.NaT)["Close"].reindex(wk.index).values)
ws.index = pd.DatetimeIndex(ws.index) + pd.Timedelta(days=1)
st["W"] = ws[~ws.index.isna()].reindex(ws.index.union(end15)).ffill().reindex(end15)
atr = (d15["High"] - d15["Low"]).rolling(14).mean()
close = d15["Close"]
DEFS = {"D+H4 (live now)": ["D", "H4"], "H4+H1 (your idea)": ["H4", "H1"], "W+D+H4": ["W", "D", "H4"],
        "D+H4+H1": ["D", "H4", "H1"], "D+H4+H1 live (new)": ["D", "H4", "H1L"], "W+D": ["W", "D"], "H4 only": ["H4"]}
rows = []
for t in end15:
    lt = t.tz_convert(bf.ICT)
    if (lt.hour, lt.minute) not in ((13, 30), (19, 30)) or lt.weekday() >= 5:
        continue
    i = end15.get_loc(t)
    a = atr.iloc[i]
    j4 = end15.searchsorted(t + pd.Timedelta(hours=4)) - 1
    j24 = end15.searchsorted(t + pd.Timedelta(hours=24)) - 1
    if not np.isfinite(a) or a <= 0 or j24 >= len(close):
        continue
    row = {"t": t, "m4": (close.iloc[j4] - close.iloc[i]) / a, "m24": (close.iloc[j24] - close.iloc[i]) / a}
    for k, tfs in DEFS.items():
        v = {st[x].get(t) for x in tfs}
        row[k] = 1 if v == {"bull"} else -1 if v == {"bear"} else 0
    rows.append(row)
r = pd.DataFrame(rows)
split = r.t.iloc[int(len(r) * 0.7)]
print(f"{len(r)} killzone starts {r.t.iloc[0]:%Y-%m-%d} -> {r.t.iloc[-1]:%Y-%m-%d}\n")
print("| Bias | has a side | right 4h | right 24h | avg 24h ATR (older/newest) | BUY right / SELL right | flips per week |")
print("|---|---|---|---|---|---|---|")
for k in DEFS:
    g = r[r[k] != 0]
    m4, m24 = g.m4 * g[k], g.m24 * g[k]
    b, s_ = g[g[k] == 1], g[g[k] == -1]
    side = r[k].replace(0, np.nan).ffill()
    flips = (side.diff().abs() > 0).sum() / (len(r) / 10)
    print(f"| {k} | {100 * len(g) / len(r):.0f}% | {100 * (m4 > 0).mean():.0f}% | {100 * (m24 > 0).mean():.0f}% | "
          f"{m24.mean():+.2f} ({m24[g.t < split].mean():+.2f}/{m24[g.t >= split].mean():+.2f}) | "
          f"{100 * (b.m24 > 0).mean():.0f}% / {100 * (s_.m24 < 0).mean():.0f}% | {flips:.1f} |")
