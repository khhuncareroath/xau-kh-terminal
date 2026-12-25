"""🧭 Bias Flow · Alerts (owner, 27 Nov 2026: "follow ZENN28's model"). Reminders only: no entries, no signals.

Every 15 minutes, after each 15m candle closes (loop.py runs this every 5-minute cycle; it acts once per new 15m candle):
 1. Structure trend for D, H4, H1, M15 from CLOSED candles. Swing pivots: 3 bars each side (confirmed 3 bars later).
    A close above the last swing high = ▲ Bull, a close below the last swing low = ▼ Bear (otherwise unchanged).
 2. Bias (owner, 7 Dec 2026, winner of studies/bias_compare.py): D + H4 + H1 all agree -> 🟢/🔴 bias post.
    When it ends: ⏸ paused (D + H4 still hold: an H1 pullback, never the other way) or ⛔ no bias. 6h cooldown.
 3. 👀 Setup watch: bias on + inside a killzone (UTC+7: London 13:30-16:00, NY 19:30-22:30, by the 15m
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
ALERTS = os.environ.get("BIAS_ALERTS", "off") == "on"   # owner, 24 Dec 2026: only the 2 Compass cards a day

GUIDE = """📌 <b>Bias Flow · how it works</b>

🧭 <b>2 cards a day</b>, 15 minutes before London (13:15) and New York (19:15). Nothing else is posted here.

📐 <b>Bias</b> · Daily + H4 + H1 all agree → BUY only or SELL only. Not all agree → wait or stay out.
🏛 <b>News</b> · the next big US release, dollar and yields
😨 <b>Crowd</b> · retail traders and big funds
✅ / ⏸ / ⛔ · trade that side, wait, or stay out

⏰ Cambodia time: London 13:30–16:00 · New York 19:30–22:30
📊 2-year test: the bias was right 56% of the time. It helps you stay on the right side. It is not a signal.

🇰🇭 ថ្ងៃមួយ 2 កាត មុន London និង New York។ D + H4 + H1 ដូចគ្នា = រកតែទិសនោះ។ មិនដូចគ្នា = រង់ចាំ។

<i>The decision is yours · ការអប់រំ មិនមែនដំបូន្មាន</i>"""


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


def trend(d, live=None):
    """(state 'bull'/'bear'/None, index the state began, swing level that was broken) from closed candles.
    live = the newest 15m close: owner, 9 Dec 2026 "flexible, not late" -> a 15m close beyond the last confirmed swing
    flips the state before the bigger candle closes (index -1 = flipped now, on the live close)."""
    h, l, c = d["High"].to_numpy(), d["Low"].to_numpy(), d["Close"].to_numpy()
    sh = sl = None
    state, since, lvl = None, None, None
    for j in range(len(d)):
        k = j - PIVOT                       # the pivot at k is confirmed once bar k+3 has closed
        if k >= PIVOT:
            if h[k] == h[k - PIVOT:k + PIVOT + 1].max():
                sh = h[k]
            if l[k] == l[k - PIVOT:k + PIVOT + 1].min():
                sl = l[k]
        new = "bull" if sh is not None and c[j] > sh else "bear" if sl is not None and c[j] < sl else state
        if new != state:
            state, since, lvl = new, j, sh if new == "bull" else sl
    if live is not None:
        new = "bull" if sh is not None and live > sh else "bear" if sl is not None and live < sl else state
        if new != state:
            state, since, lvl = new, -1, sh if new == "bull" else sl
    return state, since, lvl


def trends(df, now, live_h1=True):
    out = {}
    d15 = closed_tf(df, "15m", pd.Timedelta(minutes=15), now)
    for name, rule, span in TFS:
        d = closed_tf(df, rule, span, now)
        live = float(d15["Close"].iloc[-1]) if (live_h1 and name == "H1" and len(d15)) else None
        st, j, lvl = trend(d, live)
        t = (float((d15.index[-1] + pd.Timedelta(minutes=15)).timestamp()) if j == -1 else
             float(d.index[j].timestamp()) if j is not None else None)
        out[name] = {"state": st, "since": t, "level": float(lvl) if lvl is not None else None}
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


def bias_of(tr):
    """Owner, 7 Dec 2026 (2-year test winner, studies/bias_compare.py): bias = Daily + H4 + H1 all agree."""
    v = {tr[k]["state"] for k in ("D", "H4", "H1")}
    return "BUY" if v == {"bull"} else "SELL" if v == {"bear"} else None


def big_line(tr):
    b = bias_of(tr)
    return b, (f"📐 Bias: <b>{b or 'NONE'}</b> (D {arrow(tr['D']['state'])} · H4 {arrow(tr['H4']['state'])} · "
               f"H1 {arrow(tr['H1']['state'])})")


def key_line(side, vp, pnm):
    """15m key levels of the previous session: POC, and the value-area edge on the bias side."""
    if not vp:
        return None
    deep = vp["val"] if side == "BUY" else vp["vah"]
    return f"🎯 Key (15m): <b>{vp['poc']:,.2f}</b> {pnm} POC · deep {deep:,.2f} {'VAL' if side == 'BUY' else 'VAH'}"


def late_line(side, tr, price, atr_h1):
    """Owner, 9 Dec 2026: no alert that arrives after the move. If price is already more than 1 x ATR(H1) past the
    H1 swing that turned, say so: don't chase, wait for the pullback."""
    lvl = tr["H1"].get("level")
    if not lvl or not atr_h1:
        return None
    moved = (price - lvl) if side == "BUY" else (lvl - price)
    if moved <= atr_h1:
        return None
    return (f"🏃 <b>Late:</b> already {moved:,.2f} $ ({moved * 10:,.0f} pips) past the turn {lvl:,.2f} · don't chase · "
            f"wait for the pullback to the key · 🇰🇭 យឺតហើយ កុំដេញ · រង់ចាំថយមកវិញ")


def bias_post(side, tr, price, vp, pnm, atr_h1=None):
    other = "SELL" if side == "BUY" else "BUY"
    lines = [f"{'🟢' if side == 'BUY' else '🔴'} <b>BIAS {side} · D + H4 + H1 agree</b>", big_line(tr)[1],
             f"Look only for {side} at the key level · never {other} today.",
             f"🇰🇭 ទិស {'ឡើង' if side == 'BUY' else 'ចុះ'} · រកតែ {side} នៅកម្រិតសំខាន់ · កុំ {other}",
             f"💰 Price <b>{price:,.2f}</b>"]
    k = key_line(side, vp, pnm)
    if k:
        lines.append(k)
    late = late_line(side, tr, price, atr_h1)
    if late:
        lines.append(late)
    lines += ["⛔ Don't chase. In a killzone at the level → 👀 Get ready → 5m.",
              "<i>Reminder, not a signal · you decide</i>"]
    return "\n".join(lines)


def pause_post(was, tr, price):
    """The bias ended. If D + H4 still hold the old side it is only an H1 pullback: wait, never flip."""
    d, h4 = tr["D"]["state"], tr["H4"]["state"]
    hold = (was == "BUY" and d == h4 == "bull") or (was == "SELL" and d == h4 == "bear")
    other = "SELL" if was == "BUY" else "BUY"
    if hold:
        lines = [f"⏸ <b>Bias paused · H1 pullback · still no {other}</b>", big_line(tr)[1],
                 f"Wait for H1 to turn back {'up' if was == 'BUY' else 'down'}. No trades the other way.",
                 f"🇰🇭 H1 ថយក្រោយបណ្ដោះអាសន្ន · កុំ {other} · រង់ចាំ"]
    else:
        lines = ["⛔ <b>No bias · the big trend changed</b>", big_line(tr)[1],
                 "Stay out until D + H4 + H1 agree again.", "🇰🇭 គ្មានទិសច្បាស់ · នៅក្រៅសិន"]
    lines += [f"💰 Price <b>{price:,.2f}</b>", "<i>Reminder, not a signal · you decide</i>"]
    return "\n".join(lines)


def watch_post(kz, pnm, status, poc, price, tr=None):
    bull = "BULL" in status
    side = "BUY" if bull else "SELL"
    return "\n".join([
        f"👀 <b>GET READY · {side}</b> (with the bias)",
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
        st["bias"] = bias_of(tr)
    else:
        # owner, 7 Dec 2026: one bias, never a flip. Bias = D + H4 + H1 agree. Posts only when it starts or ends.
        was, cur = st.get("bias"), bias_of(tr)
        if "bias" not in st:
            was = cur                      # first run of the new bias logic: remember, don't post
        if cur != was:
            last = st.get("last_dir", {})
            key = f"on|{cur}" if cur else f"off|{was}"
            if last15 - last.get(key, 0) < 2 * 3600:     # stops flicker; a real comeback after 2h is posted
                print("bias flow: same alert within 2h: not re-posted")
            elif cur or was:
                pv = vp.get(pnm) if pnm else None
                h1c = closed_tf(df, "1H", pd.Timedelta(hours=1), now)
                atr_h1 = float((h1c["High"] - h1c["Low"]).tail(14).mean()) if len(h1c) >= 14 else None
                mid = not ALERTS or send(bias_post(cur, tr, price, pv, pnm, atr_h1) if cur else pause_post(was, tr, price))
                if not mid and not dry:
                    print("bias flow: post failed, will retry next cycle"); return
                st["last_dir"] = dict(last, **{key: last15})
                print("bias flow: posted", key)
        st["bias"] = cur
    # 👀 Get ready (ZENN28): bias on · killzone · this 15m candle traded through the previous session's POC
    bias = st["bias"]
    t_open = datetime.fromtimestamp(d15.index[-1].timestamp(), ICT)
    kz = killzone(t_open)
    if kz and bias and poc:
        key = f"{t_open:%Y-%m-%d}|{kz}"          # at most one per killzone per day
        bar = d15.iloc[-1]
        verdict = (st.get("kz_ok") or {}).get(key, bias)     # the Compass said stay out -> no Get ready
        if verdict != bias:
            print("bias flow: Compass said stay out for", key, ": no Get ready")
        elif key not in st.get("watch", []) and bar["Low"] <= poc <= bar["High"]:
            mid = not ALERTS or send(watch_post(kz, pnm, "ALIGNED BULLISH" if bias == "BUY" else "ALIGNED BEARISH", poc, price, tr))
            if mid or dry:
                st["watch"] = (st.get("watch", []) + [key])[-20:]
                print("bias flow: setup watch", key)
    try:   # 🧭 Compass: one short card 15 min before each killzone
        import compass
        if not dry:
            compass.crowd(st)      # hourly, so the app has a fresh number too, not only at the cards
        compass.run(st, send, d15, tr, last15, price, dry=dry)
    except Exception as e:
        print("bias flow: compass failed:", e)
    st.update(pairs=status, last15=last15, trends=tr, t=time.time())
    if not dry:
        json.dump(st, open(STATE, "w"), indent=1)


if __name__ == "__main__":
    if "--dry" not in sys.argv:   # 📰 daily brief + retired topics; run from here so it starts without a runner restart
        try:
            import brief
            brief.main()
        except Exception as e:
            print("brief failed:", e)
        try:   # 5m signals topic: create it now, without waiting for a runner restart (loop.py runs it after that)
            import goldof_post
            if not goldof_post.jl(goldof_post.STATE, {}).get("intro"):
                goldof_post.main()
        except Exception as e:
            print("gold 5m failed:", type(e).__name__)
    main(dry="--dry" in sys.argv)
