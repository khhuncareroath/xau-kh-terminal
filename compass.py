"""🧭 Compass: one short card 15 minutes before each killzone (UTC+7: 13:15 London · 19:15 New York), in the
🧭 Bias Flow · Alerts topic. Owner, 7 Dec 2026: "quick, short, easy, before killzone: stay on the right side".

Lines (SOP order: Technical side, Fundamental, Sentiment -> verdict):
  📐 Bias        D + H4 + H1 agree (biasflow.bias_of)          -> BUY / SELL · D+H4 only -> WAIT · else none
  🏛 News        next high-impact USD event (news.json) + dollar/yield lean (macro.json)
  😨 Crowd       retail long/short % (Myfxbook community outlook, read contrarian) + big money (CFTC COT, cot.json)
  ✅ / ⚠️ / ⛔   right side today, size, stay out
  🎯 Level       the POC the Get-ready alert will watch in this killzone

Verdict rules (simple, stated, not optimised):
  no big side (D/H4 mixed)                        -> ⛔ stay out
  count "against": macro lean opposite the side · crowd >= 70% on our side · COT >= 85% of 1y range on our side
  2+ against -> ⛔ stay out · 1 -> ✅ side, small size · 0 -> ✅ side
  high-impact news inside the killzone (or 30 min before) -> ⏰ no trade 30 min before/after it
Only the D + H4 part was replayed (studies/biasflow_htf.py); news and crowd are context, not tested edges.
Called from biasflow.main (once per closed 15m candle); state key "compass" in biasflow_state.json.
COMPASS=off stops it.
"""
import json
import os
import re
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

import pandas as pd

KZ = [("London", 13, 30, 16, 0, "Asia"), ("New York", 19, 30, 22, 30, "London")]   # UTC+7, level = this session's POC
MYFX = "https://www.myfxbook.com/community/outlook/XAUUSD"


def _jl(n):
    try:
        return json.load(open(n))
    except Exception:
        return {}


def crowd(st):
    """Retail long % for XAUUSD from Myfxbook (cached in st: 1 hour, or 30 min after a
    failure; the free API allows about 100 requests a day and one reading takes 3). None if unavailable.
    st["crowd"]["why"] says what went wrong, in fixed words only (this repo is public)."""
    c = st.get("crowd") or {}
    em, pw = os.environ.get("MYFXBOOK_EMAIL"), os.environ.get("MYFXBOOK_PASSWORD")
    login = bool(em and pw)
    if c.get("login", False) == login and time.time() - c.get("t", 0) < (3500 if c.get("long") is not None else 1800):
        return c.get("long")
    long_, why = None, "no login" if not login else "gold not in the answer"
    if em and pw:   # official free API (a free Myfxbook account, GitHub secrets); the session is never stored
        try:
            q = urllib.parse.urlencode({"email": em, "password": pw})
            r = json.load(urllib.request.urlopen(f"https://www.myfxbook.com/api/login.json?{q}", timeout=15))
            if not r.get("error") and r.get("session"):
                sess = urllib.parse.urlencode({"session": r["session"]})
                o = json.load(urllib.request.urlopen(f"https://www.myfxbook.com/api/get-community-outlook.json?{sess}", timeout=15))
                for sy in o.get("symbols", []):
                    if str(sy.get("name", "")).upper() == "XAUUSD":
                        long_ = round(float(sy["longPercentage"]))
                try:
                    urllib.request.urlopen(f"https://www.myfxbook.com/api/logout.json?{sess}", timeout=10)
                except Exception:
                    pass
            else:
                why = "login refused"
                print("compass: myfxbook login failed:", str(r.get("message", ""))[:80])
        except Exception as e:
            why = "site not reachable"
            print("compass: myfxbook api unavailable:", type(e).__name__)
        if long_ is not None:
            st["crowd"] = {"t": time.time(), "long": long_, "login": login}
            return long_
    try:
        req = urllib.request.Request(MYFX, headers={"User-Agent": "Mozilla/5.0 (xau-kh-bot)"})
        html = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", "ignore")
        txt = re.sub(r"<[^>]+>", " ", html)
        txt = re.sub(r"\s+", " ", txt)
        s = re.search(r"Short\s+(\d{1,3}(?:\.\d+)?)\s*%", txt)
        l_ = re.search(r"Long\s+(\d{1,3}(?:\.\d+)?)\s*%", txt)
        if s and l_ and 95 <= float(s.group(1)) + float(l_.group(1)) <= 105:
            long_ = round(float(l_.group(1)))
        else:
            print("compass: crowd numbers not found on the page")
    except Exception as e:
        print("compass: crowd unavailable:", e)
    st["crowd"] = dict({"t": time.time(), "long": long_, "login": login}, **({"why": why} if long_ is None else {}))
    return long_


def news_in(now_utc, start_utc, end_utc):
    """(next high-impact USD event in [start-30min, end], next one within 72h) as (title, utc time)."""
    ev = []
    for e in _jl("news.json").get("events", []):
        if str(e.get("impact", "")).lower() != "high":
            continue
        try:
            t = datetime.fromisoformat(e["time"].replace("Z", "+00:00"))
        except Exception:
            continue
        if t >= now_utc - timedelta(minutes=30):
            ev.append((t, e.get("title", "news")))
    ev.sort()
    inside = next(((n, t) for t, n in ev if start_utc - timedelta(minutes=30) <= t <= end_utc), None)
    soon = next(((n, t) for t, n in ev if t <= now_utc + timedelta(hours=72)), None)
    return inside, soon


def card(kz, tr, price, level, lname, now_utc, kz_start, kz_end, crowd_long, macro, cot, ict):
    import biasflow as bf
    d, h4, h1 = tr["D"]["state"], tr["H4"]["state"], tr["H1"]["state"]
    side = bf.bias_of(tr)                                   # D + H4 + H1 agree (2-year test winner)
    hold = "BUY" if d == h4 == "bull" else "SELL" if d == h4 == "bear" else None   # H1 only pulling back
    ar = lambda x: "▲" if x == "bull" else "▼" if x == "bear" else "–"
    hm = lambda t: t.astimezone(ict).strftime("%a %H:%M")
    lines = [f"🧭 <b>Before {kz} · {kz_start.astimezone(ict):%H:%M}</b>",
             f"📐 Bias: <b>{side or ('WAIT' if hold else 'NONE')}</b> (D {ar(d)} · H4 {ar(h4)} · H1 {ar(h1)})"]
    against, notes = 0, []
    # fundamental: dollar + yield lean (macro.json, fresh within 12h)
    lean = None
    try:
        mt = datetime.strptime(macro["time"], "%Y-%m-%d %H:%M UTC").replace(tzinfo=timezone.utc)
        if now_utc - mt < timedelta(hours=12):
            lean = "up" if macro.get("score", 0) > 0 else "down" if macro.get("score", 0) < 0 else None
    except Exception:
        pass
    inside, soon = news_in(now_utc, kz_start, kz_end)
    nl = "🏛 News: "
    if soon:
        nl += f"{soon[0]} {hm(soon[1])}" + (" ⚠️" if soon[1] - now_utc < timedelta(hours=24) else "")
    else:
        nl += "no big US news soon"
    if lean:
        nl += f" · dollar/yields {'help gold ▲' if lean == 'up' else 'weigh on gold ▼'}"
        if side and (lean == "up") != (side == "BUY"):
            against += 1
            notes.append("news/dollar against")
    lines.append(nl)
    # sentiment: crowd (contrarian) + big money
    cl = "😨 Crowd: "
    if crowd_long is not None:
        if crowd_long >= 70:
            cl += f"{crowd_long}% long · crowded BUY ⚠️"
        elif crowd_long <= 30:
            cl += f"{100 - crowd_long}% short · crowded SELL ⚠️"
        else:
            cl += f"{crowd_long}% long · undecided"
        if side and ((side == "BUY" and crowd_long >= 70) or (side == "SELL" and crowd_long <= 30)):
            against += 1
            notes.append("crowd on our side")
    else:
        cl = "😨 "
    rp = cot.get("range_pct") if cot.get("v") == 2 else None
    if rp is not None:
        net = cot.get("net", 0)
        big = ("most long in a year" if rp >= 85 and net > 0 else "least short in a year" if rp >= 85 else
               "least long in a year" if rp <= 15 and net > 0 else "most short in a year" if rp <= 15 else
               "long" if net > 0 else "short")
        cl += ("Big money: " if cl == "😨 " else " · big money ") + big
        if side and ((side == "BUY" and rp >= 85) or (side == "SELL" and rp <= 15)):
            against += 1
            notes.append("big money crowded")
    if cl != "😨 ":
        lines.append(cl)
    # verdict
    if not side and hold:
        other = "SELL" if hold == "BUY" else "BUY"
        lines.append(f"⏸ <b>Wait · H1 pullback · never {other}</b>")
        km = f"🇰🇭 H1 ថយក្រោយ · កុំ {other} · រង់ចាំ H1 ត្រឡប់"
    elif not side:
        lines.append("⛔ <b>Stay out · no clear trend</b>")
        km = "🇰🇭 ទិសមិនច្បាស់ · នៅក្រៅសិន"
    elif against >= 2:
        lines.append(f"⛔ <b>Stay out · trend and data disagree</b> ({', '.join(notes)})")
        km = "🇰🇭 ទិន្នន័យផ្ទុយគ្នា · នៅក្រៅសិន"
    else:
        dip = "dips" if side == "BUY" else "rallies"
        other = "SELL" if side == "BUY" else "BUY"
        lines.append(f"✅ <b>Right side: {side} {dip} only · don't {other}</b>" + (f" · ⚠️ small size ({notes[0]})" if against else ""))
        km = (f"🇰🇭 ទិសធំ {'ឡើង' if side == 'BUY' else 'ចុះ'} · រកតែ {side} ពេល{'ធ្លាក់' if side == 'BUY' else 'ឡើង'} · កុំ {other}"
              + (" · Lot តូច" if against else ""))
    if inside:
        lines.append(f"⏰ {inside[0]} {inside[1].astimezone(ict):%H:%M}: no trade 30 min before/after")
        km += f" · ព័ត៌មាន {inside[1].astimezone(ict):%H:%M} កុំចូលមុន/ក្រោយ 30 នាទី"
    if level and side:
        k = bf.key_line(side, level, lname)
        if k:
            lines.append(k + f" · now {price:,.2f}")
    lines += [km, "<i>Help tool, not a signal · you decide</i>"]
    ok = side if side and against < 2 else None        # the killzone's verdict: Get ready only fires for this side
    return "\n".join(lines), ok


def run(st, send, d15, tr, last15, price, dry=False):
    """Post the card once per killzone per day, on the 15m close that comes 15 min before it starts."""
    if os.environ.get("COMPASS", "on") == "off":
        return
    import biasflow as bf
    ict = bf.ICT
    t = datetime.fromtimestamp(last15, ict)          # close time of the newest 15m candle
    for name, h0, m0, h1, m1, prev in KZ:
        start = t.replace(hour=h0, minute=m0, second=0, microsecond=0)
        if not (start - timedelta(minutes=15) <= t < start):
            continue
        key = f"{t:%Y-%m-%d}|{name}"
        if key in st.get("compass", []) and not dry:
            return
        vp = bf.sessions(d15).get(prev) or {}
        text, ok = card(name, tr, price, vp or None, prev, datetime.now(timezone.utc) if not dry else t.astimezone(timezone.utc),
                    start.astimezone(timezone.utc), t.replace(hour=h1, minute=m1).astimezone(timezone.utc),
                    crowd(st), _jl("macro.json"), _jl("cot.json"), ict)
        mid = send(text)
        if mid or dry:
            st["compass"] = (st.get("compass", []) + [key])[-10:]
            st["kz_ok"] = dict(list((st.get("kz_ok") or {}).items())[-9:], **{key: ok})
            print("compass: posted", key)
        return
