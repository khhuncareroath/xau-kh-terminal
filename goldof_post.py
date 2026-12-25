"""5m signals in their own topic (owner, 25 Dec 2026): the main signal of his "Gold Order Flow - Intraday" indicator.
goldof.py holds the rules. One post per signal when the 5m candle closes, one open signal at a time, nothing repeated.
Every signal and its result is kept in goldof_state.json, so the real record can be checked later.
Two-year test (studies/RESULTS.md, 25 Dec 2026): 1,281 signals, 51% win, about break-even before costs, -0.04R after them. NOT a proven
edge, and the intro in the topic says so.  GOLDOF=off stops it.  Run every cycle:  python goldof_post.py"""
import json
import os
import time

import pandas as pd

import goldof
from tg import _api, fmt, group_id, send

STATE, TITLE = "goldof_state.json", "gold 5m"
FRESH_S = 330            # only the candle that just closed
LIVE_NEED_D = 2.2        # with estimated volume this gives the same number of signals as the indicator (70% are the same ones)

INTRO = """📌 <b>5m signals · សញ្ញា 5m</b>

Main signals from the Gold OF indicator, sent when the 5-minute candle closes.
សញ្ញាសំខាន់ៗពី indicator Gold OF ផ្ញើពេល candle 5 នាទីបិទ។

🟢 ទិញ = buy · 🔴 លក់ = sell
<b>Wrong at</b> = the idea is wrong there · <b>1R</b> = the same distance the other way
<b>Trend</b> = Daily, 4H and 1H. All three with the signal is better.

⚠️ Tested on 2 years: 51% won, but −0.04R a trade after costs. This is for learning, use demo or a very small lot.
⚠️ សាកល្បង 2 ឆ្នាំ៖ ឈ្នះ 51% តែខាតបន្តិចក្រោយគិតថ្លៃ។ សម្រាប់រៀនប៉ុណ្ណោះ ប្រើ demo ឬ lot តូចបំផុត។

<i>A few signals will differ from TradingView: the price feed is not the same.</i>"""


def jl(n, d):
    try:
        return json.load(open(n))
    except Exception:
        return d


def save(st):
    json.dump(st, open(STATE, "w"), indent=1, ensure_ascii=False)


def trend_line(buy):
    b = jl("biasflow_state.json", {})
    tr = b.get("trends", {})
    got = [(n, (tr.get(k) or {}).get("state")) for n, k in (("D", "D"), ("4H", "H4"), ("1H", "H1"))]
    if time.time() - b.get("t", 0) > 2700 or not all(s for _, s in got):
        return ""
    ok = sum(s == ("bull" if buy else "bear") for _, s in got)
    word = "with the trend" if ok == 3 else "against the trend" if ok == 0 else "mixed"
    return f"\nTrend: {' '.join(n + ('↑' if s == 'bull' else '↓') for n, s in got)} · {word}"


def text(s, extra=""):
    return (f"{'🟢 ទិញ' if s['buy'] else '🔴 លក់'} <b>XAUUSD 5m</b>\n\nPrice: <b>{fmt(s['price'])}</b>\nWhy: {s['why']}\n"
            f"Wrong at: <b>{fmt(s['stop'])}</b>\n1R target: <b>{fmt(s['target'])}</b>{extra}")


def settle(st, df):
    """Closes the open signal in the record: 1R target, wrong level (first if both), or 3 hours."""
    s = st.get("open")
    if not s:
        return
    later = df[df.index > pd.Timestamp(s["t"])].head(goldof.LATE)
    sg, risk, r = (1 if s["buy"] else -1), abs(s["price"] - s["stop"]), None
    for h, l in zip(later["High"], later["Low"]):
        if (l <= s["stop"]) if s["buy"] else (h >= s["stop"]):
            r = -1.0
        elif (h >= s["target"]) if s["buy"] else (l <= s["target"]):
            r = 1.0
        if r is not None:
            break
    if r is None and len(later) >= goldof.LATE:
        r = round(sg * (float(later["Close"].iloc[-1]) - s["price"]) / risk, 2)
    if r is None and time.time() - pd.Timestamp(s["t"]).timestamp() > 4 * 86400:
        r = 0.0              # feed gap: do not block new signals forever
    if r is not None:
        st.setdefault("log", []).append(dict(s, r=r))
        st["log"], st["open"] = st["log"][-500:], None


def candles():
    from engine import closed, load
    want = pd.Timestamp((int(time.time()) // 300) * 300 - 300, unit="s", tz="UTC")
    for attempt in range(3):
        df = load("5m", "20d")
        if df.index.tz is None:
            df.index = df.index.tz_localize("UTC")
        df = closed(df)
        if df.index[-1] >= want or attempt == 2:
            return df
        try:
            os.remove("data/cache/twelvedata.json")
        except OSError:
            pass
        time.sleep(15)


def find(df):
    """The signal on the newest closed candle, or None. The last 3 candles use estimated volume (the real one is late)."""
    d = df.copy()
    est = goldof.estimate(d)
    d.iloc[-3:, d.columns.get_loc("Volume")] = est[-3:]
    got = goldof.signals(d, exits=False, est=est, need_d=LIVE_NEED_D)
    return got[-1] if got and got[-1]["i"] == len(d) - 1 else None


def main():
    if os.environ.get("GOLDOF", "on") == "off" or not (os.environ.get("TELEGRAM_TOKEN") and group_id()):
        print("gold 5m: off"); return
    st = jl(STATE, {})
    if not st.get("intro"):
        mid = send(INTRO, TITLE, silent=True)
        if mid:
            st["intro"] = mid
            save(st)
            try:
                _api("pinChatMessage", {"chat_id": group_id(), "message_id": mid, "disable_notification": "true"})
            except Exception as e:
                print("gold 5m: pin failed:", type(e).__name__)
    now_ny = pd.Timestamp.now(tz="America/New_York")
    if now_ny.weekday() == 5 or (now_ny.weekday() == 4 and now_ny.hour >= 17) or (now_ny.weekday() == 6 and now_ny.hour < 18):
        print("gold 5m: market closed"); return
    df = candles()
    from engine import live_source
    age = time.time() - (df.index[-1].timestamp() + 300)
    if live_source() != "spot" or age > FRESH_S:
        print(f"gold 5m: no fresh spot candle ({live_source()}, {age:.0f} s old)"); return
    settle(st, df)
    s = None if st.get("open") else find(df)
    t = str(df.index[-1])
    if s and st.get("last") != t:
        extra = trend_line(s["buy"])
        try:
            from notify import news_soon
            n = news_soon(jl("news.json", {}), mins=30)
            extra += f"\n⚠️ Big news: {n}" if n else ""
        except Exception as e:
            print("gold 5m: news check failed:", type(e).__name__)
        mid = send(text(s, extra), TITLE)
        if mid:
            st["last"] = t
            st["open"] = {"t": t, "buy": s["buy"], "price": round(s["price"], 2), "stop": round(s["stop"], 2),
                          "target": round(s["target"], 2), "why": s["why"], "mid": mid}
            print("gold 5m: sent", "BUY" if s["buy"] else "SELL")
    else:
        print("gold 5m:", "one is still open" if st.get("open") else "no signal")
    save(st)


if __name__ == "__main__":
    main()
