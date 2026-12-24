"""📰 Daily brief + topic clean-up (owner, 24 Dec 2026: "only fundamentals and sentiment, remove the rest").

1. Clean-up, once: deletes the retired topics (tg.RETIRED) and renames the News topic. Each delete is tried at most
   3 times; errors are kept in brief_state.json ("topic_errors"), e.g. when the bot lacks 'Delete messages'.
2. Brief: a daily Claude task researches the market and pushes brief.json {"id", "created", "messages": [HTML, ...]}.
   Each message is posted once in the Fundamentals & Sentiment topic, only while it is under 10 hours old.
3. Outlook: outlook.json {"id", "created", "scores": {...}, "messages": [HTML, ...]} works the same way for the Macro
   Outlook topic, with a scorecard picture first (macro_card.py does the weighting). Good for 72 hours.
Called from biasflow.py every cycle. BRIEF=off stops the posting."""
import json
import os
from datetime import datetime, timezone

import tg

STATE, MAX_AGE_H, TRIES = "brief_state.json", 10, 3


def jl(n):
    try:
        return json.load(open(n))
    except Exception:
        return {}


def save(st):
    json.dump(st, open(STATE, "w"), indent=1, ensure_ascii=False)


def clean_topics(st):
    d = tg._topics()
    tries, err = st.setdefault("topic_tries", {}), st.setdefault("topic_errors", {})
    for key in sorted(tg.RETIRED & set(d["topics"])):
        if tries.get(key, 0) >= TRIES:
            continue
        tries[key] = tries.get(key, 0) + 1
        try:
            tg._api("deleteForumTopic", {"chat_id": d["chat"], "message_thread_id": d["topics"][key]})
            d["topics"].pop(key)
            err.pop(key, None)
            st.setdefault("deleted", []).append(key)
            json.dump(d, open(tg.TOPICS_FILE, "w"), indent=1, ensure_ascii=False)
            print("brief: deleted topic", key)
        except Exception as e:
            err[key] = _why(e)
            print("brief: could not delete", key, err[key])
        save(st)
    name = tg.SECTIONS["news"][0]
    if d["topics"].get("news") and st.get("news_name") != name and tries.get("rename", 0) < TRIES:
        tries["rename"] = tries.get("rename", 0) + 1
        try:
            tg._api("editForumTopic", {"chat_id": d["chat"], "message_thread_id": d["topics"]["news"], "name": name})
            st["news_name"] = name
            err.pop("rename", None)
        except Exception as e:
            err["rename"] = _why(e)
        save(st)


OLD_IDS = {"signals": 6, "analysis": 8, "proof": 12, "setups": 19, "fun": 41, "crypto": 166}


def recheck(st):
    """Once (24 Dec 2026): the owner still saw deleted topics. Asks Telegram about each old topic, deletes again, asks
    again. "topic_check" keeps Telegram's own answers. An edit that changes nothing is the only silent way to ask."""
    if st.get("topic_check") or tg.group_id() != "-1004467399176":
        return
    out = {}
    for key, th in OLD_IDS.items():
        f = {"chat_id": tg.group_id(), "message_thread_id": th}
        row = []
        for method, extra in (("editForumTopic", {"name": tg.SECTIONS[key][0]}), ("deleteForumTopic", {}),
                              ("editForumTopic", {"name": tg.SECTIONS[key][0]})):
            try:
                row.append(f"{method}: {tg._api(method, dict(f, **extra))}")
            except Exception as e:
                row.append(f"{method}: {_why(e)}")
        out[key] = row
    st["topic_check"] = out
    save(st)
    print("brief: topics rechecked")


def _why(e):
    """Telegram's own reason. Never the request address: it holds the bot token and this repo is public."""
    try:
        return str(json.loads(e.read().decode()).get("description"))[:150]
    except Exception:
        return type(e).__name__


def post(st):
    b = jl("brief.json")
    if os.environ.get("BRIEF", "on") == "off" or not b.get("id") or not b.get("messages"):
        return
    age = (datetime.now(timezone.utc) - datetime.fromisoformat(b["created"].replace("Z", "+00:00"))).total_seconds() / 3600
    done = st["sent"] if st.get("id") == b["id"] else []
    if len(done) >= len(b["messages"]) or not -0.5 <= age <= MAX_AGE_H:
        return
    for m in b["messages"][len(done):]:
        mid = tg.send(m, "Daily brief")
        if not mid:
            print("brief: post failed, will retry next cycle"); return
        done = done + [mid]
        st.update(id=b["id"], sent=done)
        save(st)
    print("brief: posted", b["id"])


def outlook(st):
    o, s = jl("outlook.json"), st.setdefault("outlook", {})
    if os.environ.get("BRIEF", "on") == "off" or not o.get("id") or not o.get("messages"):
        return
    age = (datetime.now(timezone.utc) - datetime.fromisoformat(o["created"].replace("Z", "+00:00"))).total_seconds() / 3600
    if s.get("id") != o["id"]:
        s = st["outlook"] = {"id": o["id"], "sent": []}
    if len(s["sent"]) > len(o["messages"]) or not -0.5 <= age <= 72:
        return
    import macro_card
    for i in range(len(s["sent"]), len(o["messages"]) + 1):
        mid = (tg.send_photo(macro_card.make(o, "macro_card.png"), macro_card.caption(o), "Macro Outlook") if i == 0
               else tg.send(o["messages"][i - 1], "Macro Outlook"))
        if not mid:
            print("outlook: post failed, will retry next cycle"); return
        s["sent"].append(mid)
        save(st)
    print("outlook: posted", o["id"])


def main():
    if not (os.environ.get("TELEGRAM_TOKEN") and tg.group_id()):
        print("brief: no Telegram group/secrets"); return
    st = jl(STATE)
    clean_topics(st)
    recheck(st)
    post(st)
    outlook(st)


if __name__ == "__main__":
    main()
