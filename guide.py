"""Posts the 'how to use this channel' guide ONCE and pins it (the bot needs the 'Pin messages' admin right; if it
does not have it, the guide is still posted and the owner can pin it by hand). Bump VERSION to update the text:
the pinned message is EDITED in place (silent, no new post). A new post happens only if there is no saved guide."""
import json
import os
import urllib.parse
import urllib.request

from tg import group_id, send, setup_sections

VERSION = "2026-12-25a"
STATE = "guide_state.json"

GUIDE = """📌 <b>HOW TO USE XAU.KH · របៀបប្រើ</b>

The group is simple now: only what helps you decide.
ក្រុមងាយជាងមុន៖ មានតែអ្វីដែលជួយអ្នកសម្រេចចិត្ត។

📰 <b>Fundamentals &amp; Sentiment</b>: one report a day, plus a card before and after big US news · របាយការណ៍ 1 ក្នុងមួយថ្ងៃ
🧠 <b>Macro Outlook</b>: the big picture, 1 week to 12 months · ទិដ្ឋភាពធំ 1 សប្ដាហ៍ ដល់ 12 ខែ
🧭 <b>Bias Flow</b>: 2 cards a day, before London and New York · 2 កាតក្នុងមួយថ្ងៃ
📈 <b>5m Signals</b>: from the Gold OF indicator, for learning, not a proven edge · សញ្ញា 5m សម្រាប់រៀន
📚 <b>Education</b>: lessons · មេរៀន
📱 <b>App</b> · 📈 <b>Indicator</b> · 💬 <b>General</b> (chat)

🤖 <b>/check</b>: gold right now · មើលមាសឥឡូវ
🎓 <b>/academy</b>: all 45 lessons · <b>/lesson 5</b>: open chapter 5

💡 <b>Small loss = small lot, not a small SL.</b> No new trades 30 min before or after big news.
កុំចូល 30 នាទី មុន និងក្រោយព័ត៌មានធំ។ មិនមែនដំបូន្មានហិរញ្ញវត្ថុទេ។"""


RULES_VERSION = "rules-2026-12-24"   # change ONLY when the rules text changes: the Rules post is then EDITED in place
                                    # (silent). Different prefix from VERSION so a guide update can never touch it.
RULES = """❗ <b>RULES · ច្បាប់ក្រុម</b>

1. Be respectful. No insults, no politics. · គោរពគ្នា
2. No ads, no links to other groups or brokers. · ហាមផ្សាយពាណិជ្ជកម្ម
3. ⚠️ Admins <b>never</b> DM you first and never ask for money, passwords or your account. Anyone who does is a scammer. · Admin មិនដែល DM មុនទេ
4. Everything here is education, not financial advice. Risk 0.5–1% per trade, always use SL. · មិនមែនដំបូន្មានហិរញ្ញវត្ថុ
5. Chat in 💬 General. The other sections are read-only. · ជជែកនៅ General

Breaking the rules = removed. · បំពានច្បាប់ = ដកចេញ"""


def post_rules():
    """Posts the rules once in the Rules section (sectioned group only)."""
    if not group_id():
        return
    try:
        st = json.load(open("rules_state.json"))
    except Exception:
        st = {}
    if st.get("chat") == group_id() and st.get("msg_id"):
        if st.get("version") == RULES_VERSION or str(st.get("version", "")).startswith("2026-"):
            if st.get("version") != RULES_VERSION:   # old shared version numbers: adopt, never re-post
                st["version"] = RULES_VERSION
                json.dump(st, open("rules_state.json", "w"))
            return
        tok = os.environ.get("TELEGRAM_TOKEN")
        try:   # rules text changed: edit the existing post, no new message, no alert
            body = urllib.parse.urlencode({"chat_id": group_id(), "message_id": st["msg_id"], "text": RULES,
                                           "parse_mode": "HTML"}).encode()
            urllib.request.urlopen(urllib.request.Request(f"https://api.telegram.org/bot{tok}/editMessageText", data=body), timeout=20)
            print("rules edited in place")
        except Exception as e:
            print("rules edit failed (kept the old post, no new one):", e)
        st["version"] = RULES_VERSION
        json.dump(st, open("rules_state.json", "w"))
        return
    mid = send(RULES, "Rules", silent=True)   # first time in this group only
    if mid:
        json.dump({"version": RULES_VERSION, "chat": group_id(), "msg_id": mid}, open("rules_state.json", "w"))


def main():
    setup_sections()
    post_rules()
    try:
        st = json.load(open(STATE))
    except Exception:
        st = {}
    tok = os.environ.get("TELEGRAM_TOKEN")
    chat = group_id() or os.environ.get("TELEGRAM_CHAT_ID")
    if st.get("msg_id") and st.get("chat", os.environ.get("TELEGRAM_CHAT_ID")) != chat:
        st = {}   # moved to the sectioned group: post the guide there once
    if st.get("version") == VERSION:
        return
    if st.get("msg_id") and tok and chat:   # already posted: edit the pinned guide, never post it again
        try:
            body = urllib.parse.urlencode({"chat_id": chat, "message_id": st["msg_id"], "text": GUIDE, "parse_mode": "HTML",
                                           "disable_web_page_preview": "true"}).encode()
            urllib.request.urlopen(urllib.request.Request(f"https://api.telegram.org/bot{tok}/editMessageText", data=body), timeout=20)
            print("guide edited in place")
        except Exception as e:
            print("guide edit failed (kept the old text, no new post):", e)
        st["version"] = VERSION
        json.dump(st, open(STATE, "w"))
        return
    mid = send(GUIDE, "Guide", silent=True)
    if not mid:
        return
    st = {"version": VERSION, "msg_id": mid if isinstance(mid, int) else None, "chat": chat}
    if tok and chat and isinstance(mid, int):
        try:
            body = urllib.parse.urlencode({"chat_id": chat, "message_id": mid, "disable_notification": "true"}).encode()
            urllib.request.urlopen(urllib.request.Request(f"https://api.telegram.org/bot{tok}/pinChatMessage", data=body), timeout=20)
            st["pinned"] = True
        except Exception as e:
            print("pin failed (give the bot the 'Pin messages' right, or pin it by hand):", e)
            st["pinned"] = False
    json.dump(st, open(STATE, "w"))
    print("guide posted", st)


if __name__ == "__main__":
    main()
