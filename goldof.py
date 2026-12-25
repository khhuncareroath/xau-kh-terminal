"""Gold OF: the MAIN SIGNAL of the owner's TradingView indicator "Gold Order Flow - Intraday", rebuilt in Python.

Same rules and default settings as the Pine script (section 6), worked out on closed 5-minute candles:
  strong candle (delta >= 1.8x and range >= 1.4x the average of 20) on the right side of the daily VWAP, the first push,
  a reaction at a demand / supply block or at VWAP within 6 candles, and 1 ATR of free room to the next opposite block.
  Wrong at = the 6-candle low / high -/+ 0.2 ATR. 1R target = the same distance the other way.
Buyer / seller volume uses the script's own "Candle shape" option (where the candle closes in its range)."""
import numpy as np
import pandas as pd

SWING, MOVE, BARS, ROOM, NEED_D, NEED_R, LEN, LATE = 6, 2.0, 6, 1.0, 1.8, 1.4, 20, 36


def _rma(x, n):
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    out[n - 1] = np.mean(x[:n])
    for i in range(n, len(x)):
        out[i] = (out[i - 1] * (n - 1) + x[i]) / n
    return out


def estimate(df):
    """Likely volume of each candle before the real one arrives (futures volume is ~10 min late): normal volume at this
    time of day x how big the candle is compared with normal."""
    r, k = (df["High"] - df["Low"]).clip(lower=.01), df.index.hour * 12 + df.index.minute // 5
    med = lambda x: x.groupby(k).transform(lambda y: y.rolling(20, min_periods=3).median().shift(1)).bfill()
    return (med(df["Volume"]) * (r / med(r)) ** .7).to_numpy()


def signals(df, exits=True, est=None, need_d=NEED_D):
    """est: volume to use for the signal candle itself (see estimate). df: closed 5m candles, any timezone-aware index. Returns [dict(i, t, buy, price, stop, target, why, r, end)]."""
    o, h, l, c, v = (df[k].to_numpy(float) for k in ("Open", "High", "Low", "Close", "Volume"))
    n = len(df)
    day = (df.index.tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize().to_numpy()
    rng = h - l
    share = np.where(rng > 0, (c - l) / np.where(rng > 0, rng, 1), .5)
    delta = v * (2 * share - 1)
    now = delta if est is None else est * (2 * share - 1)
    pc = np.r_[c[0], c[:-1]]
    atr = _rma(np.maximum(rng, np.maximum(abs(h - pc), abs(l - pc))), 14)
    avg = lambda x: pd.Series(x).rolling(LEN).mean().shift(1).to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        dr, rr = np.nan_to_num(abs(now) / avg(abs(delta)), posinf=0), np.nan_to_num(rng / avg(rng), posinf=0)
    g = pd.Series(day)
    vwap = (pd.Series((h + l + c) / 3 * v).groupby(g).cumsum() / pd.Series(v).groupby(g).cumsum()).to_numpy()
    lo6, hi6 = pd.Series(l).rolling(BARS).min().to_numpy(), pd.Series(h).rolling(BARS).max().to_numpy()
    W = 2 * SWING + 1
    ph = (pd.Series(h).rolling(W).max().to_numpy() == np.r_[[np.nan] * SWING, h[:-SWING]])
    pl = (pd.Series(l).rolling(W).min().to_numpy() == np.r_[[np.nan] * SWING, l[:-SWING]])
    blocks, out, ms = [], [], None          # block: [bull, top, bot, born]
    sh = sl = None
    arm = {True: (-10 ** 6, 0.0), False: (-10 ** 6, 0.0)}
    last = {True: -10 ** 6, False: -10 ** 6}
    for i in range(W, n):
        a = atr[i]
        if a != a:
            continue
        # new blocks: a close through a swing, block = the extreme candle of the move
        new = []
        if ph[i]:
            sh = (h[i - SWING], i - SWING)
        if pl[i]:
            sl = (l[i - SWING], i - SWING)
        if sh and c[i] > sh[0]:
            s = max(sh[1], i - 200)
            k = i - int(np.argmin(l[s:i + 1][::-1]))
            if c[i] - l[k] >= MOVE * a:
                new.append([True, min(h[k], l[k] + a), l[k], i])
            sh = None
        if sl and c[i] < sl[0]:
            s = max(sl[1], i - 200)
            k = i - int(np.argmax(h[s:i + 1][::-1]))
            if h[k] - c[i] >= MOVE * a:
                new.append([False, h[k], max(l[k], h[k] - a), i])
            sl = None
        for b in blocks[::-1]:
            if (c[i] < b[2]) if b[0] else (c[i] > b[1]):
                blocks.remove(b)
            elif (l[i] <= b[1]) if b[0] else (h[i] >= b[2]):
                arm[b[0]] = (i, b[2] if b[0] else b[1])
        for b in new:
            blocks = [x for x in blocks if not (x[0] == b[0] and x[2] <= b[1] and x[1] >= b[2])] + [b]
            blocks = blocks[-40:]
        # the open signal ends first
        if ms and exits:
            buy, e, r = ms["buy"], ms["price"], ms["risk"]
            sg = 1 if buy else -1
            lost = l[i] <= ms["stop"] if buy else h[i] >= ms["stop"]
            won = h[i] >= e + r if buy else l[i] <= e - r
            if lost or won or (c[i] < vwap[i] if buy else c[i] > vwap[i]) or i - ms["i"] >= LATE:
                ms["r"] = -1.0 if lost else 1.0 if won else sg * (c[i] - e) / r
                ms["end"] = "stop" if lost else "target" if won else "vwap" if i - ms["i"] < LATE else "time"
                ms["end_i"] = i
                ms = None
        if not (dr[i] >= need_d and rr[i] >= NEED_R):
            continue
        up = delta[i] > 0 and c[i] > o[i] and c[i] > vwap[i]
        dn = delta[i] < 0 and c[i] < o[i] and c[i] < vwap[i]
        if not (up or dn):
            continue
        late = rr[i - 1] >= NEED_R and ((c[i - 1] > o[i - 1]) == up)
        if late or i - last[up] <= 3:
            continue
        last[up] = i
        if ms:
            continue
        why = []
        ai, edge = arm[up]
        if i - ai < BARS and (c[i] > edge if up else c[i] < edge):
            why.append("Demand block" if up else "Supply block")
        w = vwap[i]
        if (lo6[i] <= w + a * .25 and 0 < c[i] - w <= a * 2.5) if up else (hi6[i] >= w - a * .25 and 0 < w - c[i] <= a * 2.5):
            why.append("VWAP")
        room = min([max(b[2] - c[i] if up else c[i] - b[1], 0) for b in blocks if b[0] != up and (c[i] <= b[1] if up else c[i] >= b[2])] or [1e9])
        if not why or room < a * ROOM:
            continue
        stop = lo6[i] - a * .2 if up else hi6[i] + a * .2
        risk = max(abs(c[i] - stop), .01)
        ms = dict(i=i, t=df.index[i], buy=bool(up), price=float(c[i]), stop=float(stop), risk=float(risk),
                  target=float(c[i] + risk if up else c[i] - risk), why=" + ".join(why), r=None, end=None)
        out.append(ms)
        if not exits:
            ms = None
    return out
