"""Bias Flow replay, 2 years of spot XAUUSD (data/xau_5m.csv.gz): do the 👀 Get-ready and direction alerts work
better when they agree with the bigger trend (H4, Daily)?

Uses biasflow.py's own logic (3-bar swing pivots, 4H grid from 18:00 New York, killzones, previous-session POC),
computed causally: a timeframe's trend is known only after its candle has closed.

Trades (mechanical stand-in, no hindsight):
  Get ready  -> limit entry at the POC on the touch bar, SL 1 x ATR(15m,14) behind, TP 2R, close at +24h.
  Direction  -> entry at the close of the alert's 15m bar, same SL/TP.
Cost 0.30 $ per trade. Split: older 70% / newest 30%, research.judge rules.
Run: python studies/biasflow_htf.py
"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import biasflow as bf  # noqa: E402
import engine  # noqa: E402
import ict  # noqa: E402
from research import judge  # noqa: E402

COST = 0.30


def states(d):
    """State after each closed candle (same rules as biasflow.trend, computed once for the whole series)."""
    h, l, c = d["High"].to_numpy(), d["Low"].to_numpy(), d["Close"].to_numpy()
    P = bf.PIVOT
    sh = sl = None
    state = None
    out = []
    for j in range(len(d)):
        k = j - P
        if k >= P:
            if h[k] == h[k - P:k + P + 1].max():
                sh = h[k]
            if l[k] == l[k - P:k + P + 1].min():
                sl = l[k]
        state = "bull" if sh is not None and c[j] > sh else "bear" if sl is not None and c[j] < sl else state
        out.append(state)
    return out


def tf_series(df, rule, span):
    if rule == "4H":
        x = df.copy()
        x.index = x.index.tz_convert(bf.NY) + pd.Timedelta(hours=6)
        d = x.resample("4h").agg(ict.AGG).dropna()
        d.index = (d.index - pd.Timedelta(hours=6)).tz_convert("UTC")
    else:
        d = ict.resample(df, rule)
    s = pd.Series(states(d), index=d.index + span)   # known at the candle's CLOSE
    return s


def simulate(d5, t0, entry, bull, risk, limit=False):
    """Walk 5m candles from t0 for 24h. Returns R after cost, or None if a limit never filled."""
    w = d5[(d5.index >= t0) & (d5.index < t0 + pd.Timedelta(hours=24))]
    if len(w) == 0:
        return None
    sl = entry - risk if bull else entry + risk
    tp = entry + 2 * risk if bull else entry - 2 * risk
    filled = not limit
    for _, b in w.iterrows():
        if not filled:
            if b["Low"] <= entry <= b["High"]:
                filled = True
            else:
                continue
        hit_sl = b["Low"] <= sl if bull else b["High"] >= sl
        hit_tp = b["High"] >= tp if bull else b["Low"] <= tp
        if hit_sl:
            return -1 - COST / risk
        if hit_tp:
            return 2 - COST / risk
    if not filled:
        return None
    last = w["Close"].iloc[-1]
    return ((last - entry) if bull else (entry - last)) / risk - COST / risk


def main():
    df = engine._read_csv("data/xau_5m.csv.gz")
    if df.index.tz is None:
        df.index = df.index.tz_localize("UTC")
    df = df[df["Volume"] >= 0]
    d15 = ict.resample(df, "15m")
    end15 = d15.index + pd.Timedelta(minutes=15)
    st = {}
    for name, rule, span in bf.TFS:
        s = tf_series(df, rule, span)
        st[name] = s.reindex(s.index.union(end15)).ffill().reindex(end15).to_numpy()
    tr = d15["High"] - d15["Low"]
    atr = tr.rolling(14).mean().to_numpy()

    bl = bf.blocks(d15)
    # previous-session POC available at each 15m bar: POC of the last COMPLETED session block
    poc_at = np.full(len(d15), np.nan)
    pos = {t: i for i, t in enumerate(d15.index)}
    prev = np.nan
    for bi, (name, ts) in enumerate(bl):
        i0, i1 = pos[ts[0]], pos[ts[-1]]
        poc_at[i0:i1 + 1] = prev
        vp = bf.profile(d15.loc[ts]) if len(ts) >= 3 else None
        prev = vp["poc"] if vp else np.nan
    ready, direc = [], []
    seen = set()
    last_h1m15 = None
    last_dir = {}
    for i in range(50, len(d15)):
        h1, m15, h4, d = st["H1"][i], st["M15"][i], st["H4"][i], st["D"][i]
        al = "bull" if h1 == m15 == "bull" else "bear" if h1 == m15 == "bear" else None
        t_close = end15[i]
        if not np.isfinite(atr[i]) or atr[i] <= 0:
            last_h1m15 = al
            continue
        tag = ("all3" if d == h4 == al else "withH4" if h4 == al else "againstH4")
        # direction alert: H1+M15 turns aligned, 6h cooldown per direction
        if al and al != last_h1m15 and t_close.timestamp() - last_dir.get(al, 0) >= bf.COOLDOWN_H * 3600:
            last_dir[al] = t_close.timestamp()
            r = simulate(df, t_close, float(d15["Close"].iloc[i]), al == "bull", float(atr[i]))
            if r is not None:
                direc.append((t_close, r, tag, al))
        last_h1m15 = al
        # get ready: killzone, aligned, bar trades through previous-session POC, once per killzone per day
        t_open = d15.index[i].tz_convert(bf.ICT)
        kz = bf.killzone(t_open)
        poc = poc_at[i]
        if kz and al and np.isfinite(poc):
            key = (t_open.date(), kz)
            b = d15.iloc[i]
            if key not in seen and b["Low"] <= poc <= b["High"]:
                seen.add(key)
                r = simulate(df, t_close, float(poc), al == "bull", float(atr[i]), limit=True)   # alert posts after the bar closes
                if r is not None:
                    ready.append((d15.index[i], r, tag, al))
    split = d15.index[int(len(d15) * 0.7)]
    lines = [f"Data {df.index[0]:%Y-%m-%d} -> {df.index[-1]:%Y-%m-%d}", ""]
    for nm, ev in (("Get ready", ready), ("Direction", direc)):
        lines.append(f"## {nm}")
        lines.append("| Group | trades | win% | avg R | older | newest | t | +quarters | proven | buy / sell |")
        lines.append("|---|---|---|---|---|---|---|---|---|---|")
        groups = {"ALL (live now)": ev,
                  "with H4 (H4+H1+M15 agree)": [x for x in ev if x[2] in ("withH4", "all3")],
                  "all 3 pairs (D+H4+H1+M15)": [x for x in ev if x[2] == "all3"],
                  "AGAINST H4": [x for x in ev if x[2] == "againstH4"]}
        for g, x in groups.items():
            if not x:
                continue
            j = judge([(a[0], a[1], a[3]) for a in x], split)
            lines.append(f"| {g} | {j['all']['trades']} | {j['all']['win_rate_pct']} | {j['all']['avg_R']:+.2f} | "
                         f"{j['older_70pct']['avg_R']} | {j['newest_30pct']['avg_R']} | {j['t_stat']} | "
                         f"{j['positive_quarters']} | {'YES' if j['proven'] else 'no'} | "
                         + " ".join(f"{k}:{v['trades']}/{v['avg_R']:+.2f}" for k, v in j.get('by_direction', {}).items()) + " |")
        lines.append("")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
