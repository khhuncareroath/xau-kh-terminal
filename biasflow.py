"""🧭 Bias Flow · Alerts (owner, 27 Nov 2026: "follow ZENN28's model"). Reminders only: no entries, no signals.

Every 15 minutes, after each 15m candle closes (loop.py runs this every 5-minute cycle; it acts once per new 15m candle):
 1. Structure trend for D, H4, H1, M15 from CLOSED candles. Swing pivots: 3 bars each side (confirmed 3 bars later).
    A close above the last swing high = ▲ Bull, a close below the last swing low = ▼ Bear (otherwise unchanged).
 2. Flow (owner, 7 Dec 2026: follow the big trend): D + H4 pick the side. H1 + M15 turning aligned WITH that side
    -> 🟢/🔴 direction post (🔥 all 3 pairs) · turning AGAINST it -> ⏸ "pullback, wait" · D + H4 mixed -> no post.
    6h cooldown per kind. (A 2-year replay showed direction posts against H4 were the worst group, 0 of 9 quarters.)
 3. 👀 Setup watch: H1+M15 aligned WITH D+H4 + inside a killzone (UTC+7: London 13:30-16:00, NY 19:30-22:30, by the 15m
    candle's open time) + that 15m candle traded through the POC of the session BEFORE the current one.
    At most one per killzone per day.
 Ported from the owner's reference bias_flow_alerts.py (27 Nov 2026): same pivots, sessions, profile, messages and
 guide; data = the bot's own closed spot candles instead of Twelve Data calls.
 4. 🧭 Compass (compass.py) 15 min before each killzone.
 5. When the topic is first used: posts and pins the SELL / BUY 5-check guide.
State in biasflow_state.json (committed by loop.py), so a restart never repeats an alert. BIAS_FLOW=off stops it.
Run: python biasflow.py   ·   python biasflow.py --dry  (prints what it would post, sends nothing)
"""
import json
import os
import sys
import time
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

TITLE = "bias flow"           # tg.section_for -> the 🧭 Bias Flow · Alerts topic
STATE = "biasflow_state.json"
ICT = ZoneInfo("Asia/Phnom_Penh")
NY = ZoneInfo("America/New_York")
PIVOT = 3
TFS = [("D", "D", pd.Timedelta(days=1)), ("H4", "4H", pd.Timedelta(hours=4)),
       ("H1", "1H", pd.Timedelta(hours=1)), ("M15", "15m", pd.Timedelta(minutes=15))]
PAIRS = [("Daily + H4", "D", "H4"), ("H4 + H1", "H4", "H1"), ("H1 + M15", "H1", "M15")]
SESSIONS = [("Asia", 18, 2), ("London", 2, 8), ("New York", 8, 17)]       # New York wall clock, start -> end
KILLZONES = [("London", (13, 30), (16, 0), "Asia"), ("New York", (19, 30), (22, 30), "London")]   # UTC+7, prev session
ROWS, VA = 24, 0.70

GUIDE = """📌 <b>Bias Flow · how it works (easy)</b>

<b>3 steps (ZENN28):</b>
1️⃣ <b>Side</b> = Daily + H4. Both ▲ → BUY only · both ▼ → SELL only · mixed → stay out.
2️⃣ <b>Wait</b>: H1 + M15 against the side = a pullback, not a trade (⏸ alert).
3️⃣ <b>Time</b>: H1 + M15 turn back with the side (🟢/🔴) → price at the level (POC) in a killzone → 👀 <b>Get ready</b>.

🧭 <b>Compass</b> before each killzone (13:15 · 19:15): big trend · news · crowd · right side today.

<b>On the 5m chart (only after 👀):</b>
• Price takes a low (BUY) or a high (SELL) = $ swept
• A strong candle turns back = CISD
• Enter on the pullback into the FVG · SL beyond the sweep · TP at least 2R
❌ No reaction, big news within 30 min, or SL too big = <b>no trade</b>

⏰ Killzones (Cambodia time): London 13:30–16:00 · New York 19:30–22:30

🇰🇭 <b>ងាយៗ</b>
D + H4 = ទិសធំ · រកតែទិសនោះ
⏸ = ធ្លាក់/ឡើងបណ្ដោះអាសន្ន · កុំចូលផ្ទុយ · រង់ចាំ
👀 = តម្លៃមកដល់ POC ក្នុង killzone → បើក 5m: $ swept → CISD → FVG

<i>Alert = reminder, not a signal. The decision is yours · ការអប់រំ មិនមែនដំបូន្មាន</i>"""


# ------------------------------------------------------------------ logic
def closed_tf(df, rule, span, now):
    """Candles of this timeframe that have fully closed by `now` (5m data must be closed candles already)."""
    import ict
    if rule == "4H":   # like TradingView / ZENN28: 4H candles start at 18:00 New York (06:00 / 10:00 / 14:00 ... UTC+7 in winter)
        x = df.copy()
        x.index = x.index.tz_convert(NY) + pd.Timedelta(hours=6)
        d = x.resample("4h").agg(ict.AGG).dropna()
        d.index = (d.index - pd.Timedelta(hours=6)).tz_convert("UTC")
    else:
        d = ict.resample(df, rule)
    return d[d.index + span <= now]


def trend(d):
    """(state 'bull'/'bear'/None, time the state began = close time of the breaking candle) from closed candles."""
    h, l, c = d["High"].to_numpy(), d["Low"].to_numpy(), d["Close"].to_numpy()
    sh = sl = None
    state, since = None, None
    for j in range(len(d)):
        k = j - PIVOT                       # the pivot at k is confirmed once bar k+3 has closed
        if k >= PIVOT:
            if h[k] == h[k - PIVOT:k + PIVOT + 1].max():
                sh = h[k]
            if l[k] == l[k - PIVOT:k + PIVOT + 1].min():
                sl = l[k]
        new = "bull" if sh is not None and c[j] > sh else "bear" if sl is not None and c[j] < sl else state
        if new != state:
            state, since = new, j
    return state, since


def trends(df, now):
    out = {}
    for name, rule, span in TFS:
        d = closed_tf(df, rule, span, now)
        st, j = trend(d)
        out[name] = {"state": st, "since": float(d.index[j].timestamp()) if j is not None else None}
    return out


def pairs(tr):
    res = []
    for label, hi, lo in PAIRS:
        a, b = tr[hi], tr[lo]
        status = ("ALIGNED BULLISH" if a["state"] == "bull" == b["state"] else
                  "ALIGNED BEARISH" if a["state"] == "bear" == b["state"] else "MIXED")
        since = max([x for x in (a["since"], b["since"]) if x is not None], default=None)
        res.append({"pair": label, "hi": hi, "lo": lo, "status": status, "since": since})
    return res


def profile(d):
    """VAH, POC, VAL of 15m candles: 24 rows from the low to the high, each candle's volume spread evenly over the
    rows it traded through, value area 70% grown from the POC towards the bigger neighbour."""
    if len(d) == 0:
        return None
    lo, hi = float(d["Low"].min()), float(d["High"].max())
    if hi <= lo:
        return None
    step = (hi - lo) / ROWS
    vol = np.zeros(ROWS)
    for h_, l_, v in zip(d["High"], d["Low"], d["Volume"].fillna(0)):
        a, b = int((l_ - lo) / step), int(min(ROWS - 1, (h_ - lo) / step))
        vol[a:b + 1] += (v if v > 0 else 1.0) / (b - a + 1)
    p = int(vol.argmax())
    top = bot = p
    acc, total = vol[p], vol.sum()
    while acc < VA * total and (top < ROWS - 1 or bot > 0):
        up = vol[top + 1] if top < ROWS - 1 else -1
        dn = vol[bot - 1] if bot > 0 else -1
        if up >= dn:
            top += 1; acc += up
        else:
            bot -= 1; acc += dn
    return {"vah": lo + (top + 1) * step, "poc": lo + (p + 0.5) * step, "val": lo + bot * step}


def session_of(t):
    h = t.astimezone(NY).hour
    return "Asia" if (h >= 18 or h < 2) else "London" if h < 8 else "New York" if h < 17 else None


def blocks(d15):
    """Consecutive runs of 15m candles in the same session (by the candle's open time, New York clock)."""
    out, cur, name = [], [], None
    for t in d15.index:
        s_ = session_of(t)
        if s_ != name:
            if cur and name:
                out.append((name, cur))
            cur, name = [], s_
        if s_:
            cur.append(t)
    if cur and name:
        out.append((name, cur))
    return out


def sessions(d15, now=None):
    """Latest Asia / London / New York block (the current one may still be developing) -> VAH / POC / VAL."""
    bl = blocks(d15)
    cur = session_of(d15.index[-1]) if len(d15) else None
    out = {}
    for name, ts in bl:
        if len(ts) >= 3:
            vp = profile(d15.loc[ts])
            if vp:
                vp["live"] = name == cur and ts[-1] == d15.index[-1]
                out[name] = vp
    return out


def prev_session_poc(d15):
    """POC of the session BEFORE the one we are in now (Asia -> for London, London -> for New York ...)."""
    bl = blocks(d15)
    if session_of(d15.index[-1]) is not None and bl:
        bl = bl[:-1]                         # drop the current (developing) block
    if not bl:
        return None, None
    name, ts = bl[-1]
    vp = profile(d15.loc[ts]) if len(ts) >= 3 else None
    return (name, vp["poc"]) if vp else (None, None)


def killzone(t_ict):
    """Killzone of a 15m candle by its OPEN time (UTC+7), start included, end excluded."""
    hm = t_ict.strftime("%H:%M")
    for name, (h0, m0), (h1, m1), _ in KILLZONES:
        if f"{h0:02d}:{m0:02d}" <= hm < f"{h1:02d}:{m1:02d}":
            return name
    return None


# ------------------------------------------------------------------ text
ARROW = {"bull": "▲ Bull", "bear": "▼ Bear", None: "· none"}
SHORT = {"Daily + H4": "D+H4", "H4 + H1": "H4+H1", "H1 + M15": "H1+M15"}
ST_SHORT = {"ALIGNED BULLISH": "ALIGNED ▲", "ALIGNED BEARISH": "ALIGNED ▼", "MIXED": "MIXED"}


def fmt(x):
    return f"{x:,.2f}"


def when(ts):
    return datetime.fromtimestamp(ts, ICT).strftime("%d %b %H:%M") if ts else "-"


def arrow(x):
    return "▲" if x == "bull" else "▼" if x == "bear" else "–"


COOLDOWN_H = 6          # the same direction is not re-posted within 6 hours (H1+M15 often flickers)


def tf_line(tr):
    return " · ".join(f"{k} {arrow(tr[k]['state'])}" for k in ("D", "H4", "H1", "M15"))


def big_line(tr):
    d, h4 = tr["D"]["state"], tr["H4"]["state"]
    side = "BUY" if d == h4 == "bull" else "SELL" if d == h4 == "bear" else None
    return side, f"📐 Big trend: <b>{side or 'MIXED'}</b> (D {arrow(d)} · H4 {arrow(h4)})"


def direction_post(bull, tr, pr, price, pnm, poc):
    """Step 3 timing: H1 + M15 turned back WITH the big trend (D + H4). Only sent when they agree."""
    full = len({p["status"] for p in pr}) == 1
    side = "BUY" if bull else "SELL"
    head = (f"🔥 <b>{side} · all timeframes agree</b>" if full else
            f"{'🟢' if bull else '🔴'} <b>{side} · H1 + M15 back with the big trend</b>")
    lines = [head, big_line(tr)[1] + f" · H1 {arrow(tr['H1']['state'])} · M15 {arrow(tr['M15']['state'])}",
             f"🇰🇭 {'ទិសធំ ឡើង · រកតែ BUY · កុំ SELL' if bull else 'ទិសធំ ចុះ · រកតែ SELL · កុំ BUY'}",
             f"💰 Price <b>{price:,.2f}</b>"]
    if poc:
        lines.append(f"🎯 Level: <b>{poc:,.2f}</b> ({pnm} POC) · in a killzone → 👀 Get ready")
    lines += ["⛔ Don't chase. Wait for the level, then the 5m reaction.",
              "<i>Reminder, not a signal · you decide</i>"]
    return "\n".join(lines)


def pullback_post(bull_big, tr, price, pnm, poc):
    """H1 + M15 turned AGAINST the big trend: a pullback, not a trade the other way (step 2: wait)."""
    side = "BUY" if bull_big else "SELL"
    other = "SELL" if bull_big else "BUY"
    lines = [f"⏸ <b>Pullback {'down' if bull_big else 'up'} · big trend still {side}</b>",
             big_line(tr)[1] + f" · H1 {arrow(tr['H1']['state'])} · M15 {arrow(tr['M15']['state'])}",
             f"Don't {other}. Wait for H1 + M15 to turn back {'up' if bull_big else 'down'}.",
             f"🇰🇭 កំពុង{'ធ្លាក់' if bull_big else 'ឡើង'}បណ្ដោះអាសន្ន · ទិសធំនៅតែ {side} · កុំ {other} · រង់ចាំ",
             f"💰 Price <b>{price:,.2f}</b>" + (f" · level {poc:,.2f} ({pnm} POC)" if poc else ""),
             "<i>Reminder, not a signal · you decide</i>"]
    return "\n".join(lines)


def watch_post(kz, pnm, status, poc, price, tr=None):
    bull = "BULL" in status
    side = "BUY" if bull else "SELL"
    return "\n".join([
        f"👀 <b>GET READY · {side}</b> (with the big trend)",
        *([big_line(tr)[1]] if tr else []),
        f"Price is at the <b>{pnm} POC {poc:,.2f}</b> in the {kz} killzone (now {price:,.2f}).",
        "Open the 5m chart and wait for:",
        f"1️⃣ price takes a {'low' if bull else 'high'} ($ swept)",
        f"2️⃣ a strong candle {'up' if bull else 'down'} (CISD)",
        f"3️⃣ enter on the pullback into the FVG · SL {'below' if bull else 'above'} the sweep",
        "❌ No reaction = no trade · small size (this step is not proven yet).",
        f"🇰🇭 តម្លៃនៅ POC · បើក 5m: $ swept → CISD → ចូល FVG ({'BUY' if bull else 'SELL'}) · គ្មានប្រតិកម្ម = មិនចូល",
        "<i>Reminder, not a signal · you decide</i>",
    ])


# ------------------------------------------------------------------ run
def jl(n, d):
    try:
        return json.load(open(n))
    except Exception:
        return d


def main(dry=False, df=None, now=None):
    if os.environ.get("BIAS_FLOW", "on") == "off":
        print("bias flow: off"); return
    import tg
    from engine import closed, load
    st = jl(STATE, {})
    send = (lambda text: print("---\n" + text) or 1) if dry else (lambda text: tg.send(text, TITLE))
    live = df is None
    if live and not dry and not (os.environ.get("TELEGRAM_TOKEN") and tg.group_id()):
        print("bias flow: no Telegram group/secrets"); return
    import hashlib
    gh = hashlib.sha1(GUIDE.encode()).hexdigest()[:10]
    if not dry and st.get("guide") and st.get("guide_hash") != gh:   # guide text changed: edit the pinned message
        try:
            chat, _ = tg.target(TITLE)
            tg._api("editMessageText", {"chat_id": chat, "message_id": st["guide"], "text": GUIDE, "parse_mode": "HTML",
                                        "disable_web_page_preview": "true"})
            st["guide_hash"] = gh
            json.dump(st, open(STATE, "w"), indent=1)
            print("bias flow: pinned guide updated")
        except Exception as e:
            print("bias flow: guide edit failed:", e)
    if not dry and not st.get("guide"):
        mid = tg.send(GUIDE, TITLE)
        if not mid:
            print("bias flow: guide post failed"); return
        st["guide"], st["guide_hash"] = mid, gh
        try:
            chat, _ = tg.target(TITLE)
            tg._api("pinChatMessage", {"chat_id": chat, "message_id": mid, "disable_notification": "true"})
            st["guide_pinned"] = True
        except Exception as e:
            print("bias flow: pin failed (give the bot 'Pin messages'):", e)
        json.dump(st, open(STATE, "w"), indent=1)
    if df is None:
        df = load("5m", "120d")
    if df.index.tz is None:
        df.index = df.index.tz_localize("UTC")
    now = pd.Timestamp(time.time() if now is None else now, unit="s", tz="UTC")
    df = closed(df, 5, now=now.timestamp())
    df = df[df["Volume"] >= 0]
    d15 = closed_tf(df, "15m", pd.Timedelta(minutes=15), now)
    if len(d15) < 50:
        print("bias flow: not enough data"); return
    last15 = float((d15.index[-1] + pd.Timedelta(minutes=15)).timestamp())
    if st.get("last15") == last15 and not dry:
        print("bias flow: waiting for the next 15m close"); return
    if now.timestamp() - last15 > 40 * 60:
        print("bias flow: data is stale (market closed?)"); st["last15"] = last15
        json.dump(st, open(STATE, "w"), indent=1); return
    tr = trends(df, now)
    pr = pairs(tr)
    price = float(d15["Close"].iloc[-1])
    vp = sessions(d15)
    old = st.get("pairs")
    status = {p["pair"]: p["status"] for p in pr}
    pnm, poc = prev_session_poc(d15)
    if old is None:
        print("bias flow: first run, flow saved; alerts start from the next change")
    else:
        # owner, 7 Dec 2026: follow the big trend. D + H4 pick the side; H1 + M15 only time it.
        # H1 + M15 with the big side -> direction post · against it -> "pullback, wait" · no big side -> nothing.
        big = pr[0]["status"]
        new = pr[2]["status"]
        full_now = len(set(status.values())) == 1 and new != "MIXED"
        full_before = len(set(old.values())) == 1 and old.get("H1 + M15") != "MIXED"
        turned = new != "MIXED" and old.get("H1 + M15") != new
        last = st.get("last_dir", {})
        if big != "MIXED" and (turned or (full_now and not full_before)):
            with_big = new == big
            key = new if with_big else "pull|" + new
            cool = last15 - last.get(key, 0) < COOLDOWN_H * 3600 and not (full_now and not full_before)
            if cool:
                print("bias flow: same alert within", COOLDOWN_H, "h: not re-posted")
            else:
                text = (direction_post(new == "ALIGNED BULLISH", tr, pr, price, pnm, poc) if with_big
                        else pullback_post(big == "ALIGNED BULLISH", tr, price, pnm, poc))
                mid = send(text)
                if not mid and not dry:
                    print("bias flow: post failed, will retry next cycle"); return
                st["last_dir"] = dict(last, **{key: last15})
                print("bias flow: posted", "direction" if with_big else "pullback", new)
        elif turned:
            print("bias flow: H1+M15", new, "but D+H4 mixed: no alert (no big trend)")
    # 👀 setup watch (ZENN28): H1+M15 aligned · killzone · this 15m candle traded through the previous session's POC
    h1m15 = pr[2]["status"]
    t_open = datetime.fromtimestamp(d15.index[-1].timestamp(), ICT)
    kz = killzone(t_open)
    if kz and h1m15 != "MIXED" and h1m15 == pr[0]["status"] and poc:   # only WITH the big trend (D + H4)
        key = f"{t_open:%Y-%m-%d}|{kz}"          # at most one per killzone per day
        bar = d15.iloc[-1]
        if key not in st.get("watch", []) and bar["Low"] <= poc <= bar["High"]:
            mid = send(watch_post(kz, pnm, h1m15, poc, price, tr))
            if mid or dry:
                st["watch"] = (st.get("watch", []) + [key])[-20:]
                print("bias flow: setup watch", key)
    try:   # 🧭 Compass: one short card 15 min before each killzone
        import compass
        compass.run(st, send, d15, tr, last15, price, dry=dry)
    except Exception as e:
        print("bias flow: compass failed:", e)
    st.update(pairs=status, last15=last15, trends=tr, t=time.time())
    if not dry:
        json.dump(st, open(STATE, "w"), indent=1)


if __name__ == "__main__":
    main(dry="--dry" in sys.argv)
