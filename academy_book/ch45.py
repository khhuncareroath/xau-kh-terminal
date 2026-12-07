from academy_pdf import flow, bars

UP, DN, BL, OR, GR, GOLD, PU = "#34C759", "#FF3B30", "#0A84FF", "#FF9500", "#8E8E93", "#E0A100", "#AF52DE"

# A made-up 30-trade demo journal, ONLY to practise the review. Each trade: (result in R, rule break or "").
DEMO = [(2, ""), (-1, ""), (-1, ""), (2, ""), (-1, "fomo"), (-1, ""), (0.5, "early"), (2, ""), (-1, ""), (-1.5, "sl"),
        (-1, ""), (2, ""), (-1, "news"), (2, ""), (-1, ""), (-1, ""), (0.6, "early"), (2, ""), (-1, "fomo"), (-1, ""),
        (2, ""), (-1, ""), (2, ""), (-1, ""), (-1, "fomo"), (2, ""), (-1, ""), (-1, ""), (2, ""), (-1, "")]
BREAK_KM = {"fomo": "គ្មាន setup (FOMO)", "early": "បិទមុន TP", "sl": "រំកិល SL", "news": "Trade ពេល news"}


def _wrap(svg, caption):
    return '<div class="fig">' + svg + (f'<div class="cap">{caption}</div>' if caption else "") + "</div>"


def _stats(rs):
    wins = [r for r in rs if r > 0]
    loss = [r for r in rs if r <= 0]
    eq, peak, dd = 0, 0, 0
    for r in rs:
        eq += r
        peak = max(peak, eq)
        dd = max(dd, peak - eq)
    return dict(n=len(rs), wr=100 * len(wins) / len(rs), e=sum(rs) / len(rs), tot=sum(rs),
                pf=(sum(wins) / -sum(loss)) if loss else 0, dd=dd)


def f2(x):
    return f"{x:+.2f}".replace("-", "−")


ALL = _stats([r for r, _ in DEMO])
OK_ = _stats([r for r, t in DEMO if not t])
BAD = _stats([r for r, t in DEMO if t])
N_BREAK = sum(1 for _, t in DEMO if t)
BY_BREAK = {k: sum(r for r, t in DEMO if t == k) for k in BREAK_KM}
# "early" exits would have been +2R by the plan in this made-up journal; the cost is what was given up.
EARLY_GIVEN_UP = sum(2 - r for r, t in DEMO if t == "early")


def equity_two(w=420, h=190, caption=""):
    """Equity of the whole demo vs. the same journal with only rule-following trades."""
    a, b = [0], [0]
    for r, t in DEMO:
        a.append(a[-1] + r)
        b.append(b[-1] + (0 if t else r))
    lo, hi = min(a + b), max(a + b)
    X = lambda i: 34 + i * (w - 50) / (len(a) - 1)
    Y = lambda v: h - 30 - (v - lo) * (h - 58) / (hi - lo or 1)
    out = [f'<svg viewBox="0 0 {w} {h}" class="dia">',
           f'<line x1="34" x2="{w - 16}" y1="{Y(0):.1f}" y2="{Y(0):.1f}" stroke="#C7C7CC"/>',
           f'<text x="28" y="{Y(0) + 4:.1f}" text-anchor="end" fill="{GR}" class="st">0R</text>',
           f'<text x="28" y="{Y(hi) + 4:.1f}" text-anchor="end" fill="{GR}" class="st">{hi:+g}R</text>']
    for s, col, dash in ((b, UP, ' stroke-dasharray="5 4"'), (a, BL, "")):
        out.append('<path d="' + " ".join(f"{'M' if i == 0 else 'L'}{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(s))
                   + f'" fill="none" stroke="{col}" stroke-width="2.2" stroke-linejoin="round"{dash}/>')
    out.append(f'<rect x="40" y="{h - 14}" width="12" height="4" fill="{BL}"/><text x="56" y="{h - 8}" fill="{BL}" class="st">Demo ទាំងអស់ ({f2(a[-1])}R)</text>')
    out.append(f'<rect x="190" y="{h - 14}" width="12" height="4" fill="{UP}"/><text x="206" y="{h - 8}" fill="{UP}" class="st">តែ trade តាមច្បាប់ ({f2(b[-1])}R)</text>')
    out.append("</svg>")
    return _wrap("".join(out), caption)


CH = dict(
    ch=45, part="PART 11 · Final Practical Examinations",
    title_km="ការប្រឡងចុងក្រោយ: Trading Capstone 🎓", title_en="Final Capstone: Market Analysis · Trading Plan · Risk · Demo Assessment · Journal · Performance Review",
    intro="""នេះជាជំពូក<b>ចុងក្រោយ</b>នៃ XAU.KH Academy។ <span class='en-term'>Capstone</span> ភ្ជាប់អ្វីៗទាំងអស់ដែលអ្នកបានរៀនពី Chapter 1 ដល់ 44
ទៅជា<b>ការងារពិតមួយ</b>: វិភាគទីផ្សារ → សរសេរផែនការ → គណនា risk → trade demo តាមច្បាប់ → កត់ journal → ពិនិត្យលទ្ធផល ហើយកែលម្អ។
គោលដៅមិនមែនបង្ហាញថាអ្នក "ចំណេញ" ក្នុងរយៈពេលខ្លីទេ។ គោលដៅគឺបង្ហាញថាអ្នកអាច trade <b>ជាប្រព័ន្ធ មានវិន័យ និងស្មោះត្រង់</b>
ដែលជាលក្ខខណ្ឌចាំបាច់ មុនពេលប្រថុយលុយពិតច្រើន។""",
    sections=[
        ("Capstone ជាអ្វី? របៀបធ្វើ និងពេលវេលា", """
<p>Capstone មាន <b>6 ផ្នែក</b>។ ផ្នែក 1–3 ធ្វើមុនចាប់ផ្ដើម ផ្នែក 4–5 ធ្វើក្នុងរយៈពេល demo ហើយផ្នែក 6 ធ្វើនៅចុងបញ្ចប់។</p>
""" + flow([("Market Analysis", "Top-down · liquidity", BL), ("Trading Plan", "ច្បាប់ពេញលេញ", PU), ("Risk", "Lot · limits", DN),
            ("Demo 30 trades", "MT5 · តាមច្បាប់", GOLD), ("Journal", "គ្រប់ trade + រូប", OR), ("Review", "កែលម្អ 1 ចំណុច", UP)],
           caption="ផ្នែកទាំង 6 នៃ Capstone · ផ្នែកនីមួយៗប្រើលទ្ធផលពីផ្នែកមុន") + """
<table style='break-inside:avoid'><tr><th>ផ្នែក</th><th>ពេលវេលា</th><th>ពិន្ទុ</th></tr>
<tr><td>1 · Market analysis</td><td>សប្ដាហ៍ទី 1</td><td>15</td></tr>
<tr><td>2 · Trading plan</td><td>សប្ដាហ៍ទី 1</td><td>15</td></tr>
<tr><td>3 · Risk calculations</td><td>សប្ដាហ៍ទី 1</td><td>15</td></tr>
<tr><td>4 · Demo assessment (30 trades)</td><td>4–8 សប្ដាហ៍</td><td>25</td></tr>
<tr><td>5 · Trading journal</td><td>ក្នុងពេល demo</td><td>15</td></tr>
<tr><td>6 · Performance review</td><td>ចុងបញ្ចប់</td><td>15</td></tr></table>
<div class='box tip'>💡 ពិន្ទុផ្នែកទី 4 ផ្អែកលើ<b>ការគោរពច្បាប់</b> មិនមែនលើចំណេញទេ។ 30 trades តិចពេកដើម្បីវាស់ edge ប៉ុន្តែគ្រប់គ្រាន់ដើម្បីវាស់<b>វិន័យ</b>។</div>
"""),
        ("ផ្នែក 1 · Market Analysis ពេញលេញ (15 ពិន្ទុ)", """
<p>សរសេរការវិភាគមាសមួយ ពី timeframe ធំទៅតូច ដូចបានហ្វឹកក្នុង Chapter 42។ ការវិភាគល្អឆ្លើយ <b>6 សំណួរ</b> ជាលេខ:</p>
""" + flow([("Daily · 4H", "ទិស · range", BL), ("1H · 15m", "Structure · CHOCH", PU), ("Liquidity", "BSL · SSL · P/D", GOLD),
            ("FVG · OB", "តំបន់រង់ចាំ", OR), ("Volume Profile", "POC · VAH · VAL", UP), ("Macro · News", "📰 ម៉ោង 🔴", DN)],
           caption="លំដាប់ Top-down: ពីទិសធំ → តំបន់ → ភស្តុតាង → ហានិភ័យព័ត៌មាន") + """
<p>ឧទាហរណ៍ខាងក្រោមប្រើ chart ដដែលពី Chapter 42–43 (មាស 15m · 4 ធ្នូ 2026) ដែលបង្កើតដោយកូដ XAU.KH:</p>
{img:chart}
<div class='cap'>XAU.KH 15m analysis · 4 Dec 2026 · ប្រភេទរូបដូចក្នុង 📊 Analysis និង /check</div>
<div class='box ok'>✅ <b>គំរូការវិភាគ (សង្ខេប)</b><br>
<b>ទិស</b>: Daily ↔ · 4H ដល់ 5m ↑ · <b>Structure</b>: sweep SSL 3,654 → CHOCH ↑ → BOS ជាមួយ displacement<br>
<b>Liquidity</b>: BSL 3,815–3,819 ស្ទើរត្រូវយកអស់ · តម្លៃ 3,815.7 នៅ <b>premium</b> (EQ ≈ 3,737)<br>
<b>តំបន់</b>: OB + 15m FVG <b>3,775–3,790</b> · <b>VP</b>: លើ VAH ≈ 3,790 · POC 3,696 · LVN 3,710–3,745<br>
<b>Macro</b>: ថ្ងៃសុក្រយប់ · ពិនិត្យ 📰 News សម្រាប់ថ្ងៃច័ន្ទ · <b>សេចក្ដីសន្និដ្ឋាន</b>: មិន chase · រង់ចាំ pullback ឬ sweep</div>
<div class='box warn'>⚠️ ការវិភាគដែលគ្មាន<b>តម្លៃជាលេខ</b> និងគ្មាន<b>ចំណុចខុស</b> (invalidation) = ពិន្ទុពាក់កណ្ដាលអតិបរមា។</div>
"""),
        ("ផ្នែក 2 · Trading Plan ពេញលេញ (15 ពិន្ទុ)", """
<p>Trading plan ជា "កិច្ចសន្យា" ជាមួយខ្លួនឯង (Chapter 34 · 41)។ វាត្រូវពេញលេញ មុន trade demo ដំបូង ហើយ<b>មិនត្រូវកែ</b>ក្នុងរយៈពេល 30 trades។</p>
<table style='break-inside:avoid'><tr><th style='width:30%'>ផ្នែក</th><th>អ្វីដែលត្រូវសរសេរ</th></tr>
<tr><td>Market · Platform</td><td>XAUUSD · MT5 (demo) · broker ____</td></tr>
<tr><td>Setup (1–2 ប៉ុណ្ណោះ)</td><td>ឈ្មោះ · TF · លក្ខខណ្ឌវាស់បាន (ពី backtest Chapter 44)</td></tr>
<tr><td>Entry · Exit</td><td>តំបន់ + ការបញ្ជាក់ + តម្រង · SL structure · TP liquidity · time exit</td></tr>
<tr><td>Risk</td><td>% ក្នុងមួយ trade · daily / weekly limit · trade បើកអតិបរមា</td></tr>
<tr><td>ម៉ោង</td><td>Session ដែល trade · គ្មាន trade ថ្មី 00:00–06:00 ម៉ោងកម្ពុជា</td></tr>
<tr><td>No-trade rules</td><td>News 🔴 ±30 នាទី · spread ធំ · ក្រោយខាត 2 ដងជាប់ · អារម្មណ៍មិនល្អ</td></tr>
<tr><td>Routine</td><td>មុន session · ពេល trade · ក្រោយ session · ពិនិត្យថ្ងៃសៅរ៍</td></tr></table>
<div class='box tip'>💡 Plan ល្អ<b>ខ្លី</b>: 1 ទំព័រ។ បើអ្នកមិនអាចចាំច្បាប់ពេល trade បាន មានន័យថា plan ស្មុគស្មាញពេក។</div>
"""),
        ("ផ្នែក 3 · បង្ហាញការគណនា Risk (15 ពិន្ទុ)", """
<p>បង្ហាញការគណនាទាំងនេះ ជាមួយ<b>ទំហំគណនីរបស់អ្នកផ្ទាល់</b>។ ចាំ: <b>0.01 lot = 1 oz · $1 move = $1 = 10 pips</b>។</p>
<div class='box tip'>💡 <b>Lot = Risk $ ÷ (SL $ × 100)</b> · បង្គត់<b>ចុះ</b>ជានិច្ច · បើតិចជាង 0.01 = រំលង trade ឬរក SL តូចជាង (ដែលនៅតែត្រឹមត្រូវតាម structure)។</div>
<table style='break-inside:avoid'><tr><th>គណនី</th><th>Risk 1%</th><th>SL $8</th><th>Daily 3%</th><th>Weekly 6%</th></tr>
<tr><td>$500</td><td>$5</td><td>0.006 → ❌ រំលង</td><td>$15</td><td>$30</td></tr>
<tr><td>$1,000</td><td>$10</td><td>0.0125 → <b>0.01</b></td><td>$30</td><td>$60</td></tr>
<tr><td>$3,000</td><td>$30</td><td>0.0375 → <b>0.03</b></td><td>$90</td><td>$180</td></tr>
<tr><td>$10,000</td><td>$100</td><td>0.125 → <b>0.12</b></td><td>$300</td><td>$600</td></tr></table>
<p>ហេតុអ្វី risk តូចសំខាន់? ខាត <b>10 ដងជាប់គ្នា</b>កើតឡើងបានចំពោះ strategy ណាក៏ដោយ។ គណនីនៅសល់ប៉ុន្មាន?</p>
""" + bars([("Risk 1%", 9.6, GOLD), ("Risk 2%", 18.3, OR), ("Risk 5%", 40.1, DN)], unit="%", h=150,
           caption="គណនីធ្លាក់ (−%) ក្រោយខាត 10 ដងជាប់ · គណនាពី 1 − (1 − risk)^10") + """
<table style='break-inside:avoid'><tr><th>ខាត</th><th>−10%</th><th>−20%</th><th>−40%</th></tr>
<tr><td>ត្រូវចំណេញវិញ</td><td>+11.1%</td><td>+25%</td><td>+66.7%</td></tr></table>
<ol><li><b>(5)</b> គណនា risk $ · daily limit · weekly limit សម្រាប់គណនីរបស់អ្នក។</li>
<li><b>(5)</b> គណនា lot សម្រាប់ SL $5 · $10 · $15។</li>
<li><b>(5)</b> បើខាត 10 ដងជាប់ គណនីរបស់អ្នកនៅសល់ប៉ុន្មាន $? អ្នកទ្រាំបានទេ?</li></ol>
"""),
        ("ផ្នែក 4 · Demo-Trading Assessment (25 ពិន្ទុ)", """
<p>Trade <b>30 trades</b> លើគណនី demo ក្នុង <span class='en-term'>MT5</span> តាម plan ពិតប្រាកដ។ ប្រើ<b>ទំហំគណនី demo ដូចគណនីពិត</b>ដែលអ្នកនឹងប្រើ
(មិនមែន $100,000 ដែល broker ផ្ដល់ជាស្រេចទេ) ដើម្បីឱ្យ lot និងអារម្មណ៍ស្រដៀងការពិត។</p>
""" + flow([("មុន session", "Analysis · plan · news", BL), ("Setup?", "ច្បាប់ពេញ = ចូល", GOLD), ("គ្រប់គ្រង", "SL · TP មិនប្ដូរ", PU), ("ក្រោយ trade", "Journal + រូប", UP)],
           caption="Routine រាល់ trade · trade ដែលមិនតាមច្បាប់ ក៏ត្រូវកត់ និងសម្គាល់ថា 'rule break'") + """
<table style='break-inside:avoid'><tr><th>លក្ខខណ្ឌជាប់</th><th>ស្តង់ដារ</th></tr>
<tr><td>ចំនួន trade</td><td>30 trades ពេញ (មិនរំលង trade ដែលត្រូវលក្ខខណ្ឌ)</td></tr>
<tr><td>គោរពច្បាប់</td><td><b>≥ 90%</b> នៃ trade តាម plan (≤ 3 rule breaks)</td></tr>
<tr><td>Risk</td><td>គ្មាន trade លើស risk % · គ្មានការបំពាន daily / weekly limit</td></tr>
<tr><td>SL</td><td>គ្រប់ trade មាន SL ពេលចូល · មិនរំកិល SL ឱ្យឆ្ងាយ</td></tr>
<tr><td>Journal</td><td>100% នៃ trade ត្រូវបានកត់ ក្នុងថ្ងៃដដែល</td></tr></table>
<div class='box warn'>⚠️ Demo មិនអាចបង្កើតការភ័យខ្លាចពិតបានទេ ហើយ execution (spread · slippage) អាចខុសពីគណនីពិត។ Demo ល្អ ≠ live ល្អ ប៉ុន្តែ demo <b>អាក្រក់</b> ស្ទើរតែប្រាកដថា live នឹងអាក្រក់ជាង។</div>
<div class='box tip'>💡 ប្រៀបធៀប trade របស់អ្នកជាមួយ 🚨 <b>Signals</b> នៅម៉ោងដូចគ្នា: តើអ្នកឃើញ setup ដូចគ្នាទេ? ហេតុអ្វីខុសគ្នា? ការប្រៀបធៀបនេះជាមេរៀន មិនមែនការចម្លងទេ។</div>
"""),
        ("ផ្នែក 5 · ប្រគល់ Trading Journal (15 ពិន្ទុ)", """
<p>Journal គឺជា<b>ភស្តុតាង</b>នៃការងាររបស់អ្នក (Chapter 37)។ Trade នីមួយៗត្រូវមាន:</p>
<table style='break-inside:avoid;font-size:8.6pt'><tr><th>#</th><th>ថ្ងៃ · ម៉ោង</th><th>Setup</th><th>ទិស</th><th>Lot · SL $</th><th>R</th><th>តាមច្បាប់?</th><th>Grade</th><th>អារម្មណ៍</th></tr>
<tr><td>4</td><td>Tue 15:30</td><td>Sweep + CHOCH</td><td>Buy</td><td>0.01 · 8</td><td>+2</td><td>✅</td><td>A</td><td>ស្ងប់</td></tr>
<tr><td>5</td><td>Tue 21:10</td><td>គ្មាន</td><td>Sell</td><td>0.01 · 9</td><td>−1</td><td>❌ FOMO</td><td>D</td><td>ខឹង</td></tr>
<tr><td>7</td><td>Thu 16:05</td><td>Sweep + CHOCH</td><td>Buy</td><td>0.01 · 7</td><td>+0.5</td><td>❌ បិទមុន</td><td>C</td><td>ភ័យ</td></tr></table>
<ul><li><b>រូប chart</b> ពេលចូល និងពេលចេញ (សម្គាល់ entry · SL · TP)</li>
<li><b>Grade</b> A–D ផ្អែកលើការអនុវត្ត មិនមែនលើលទ្ធផល (trade ខាតតាមច្បាប់ = A)</li>
<li><b>អារម្មណ៍</b> មុន និងក្រោយ trade · កំណត់ចំណាំខ្លី "អ្វីដែលខ្ញុំរៀន"</li>
<li>Trade ដែល<b>រំលង</b>ដោយមានហេតុផល (no-trade rule) ក៏កត់ផងដែរ</li></ul>
<div class='box ok'>✅ Trade ទី 4 ខាងលើ ជា <b>Grade A</b> ព្រោះតាមច្បាប់ ទោះវាឈ្នះ ឬខាតក៏ដោយ។ Trade ទី 5 ជា <b>Grade D</b> ទោះបីវាអាចចំណេញក៏ដោយ ព្រោះគ្មាន setup។</div>
"""),
        ("ផ្នែក 6 · Performance Review (15 ពិន្ទុ)", f"""
<p>ក្រោយ 30 trades គណនា metrics (Chapter 35 · 44) ហើយចែក trade ជា 2 ក្រុម: <b>តាមច្បាប់</b> និង <b>rule break</b>។ ឧទាហរណ៍ខាងក្រោមជា
<b>demo journal ដែលបង្កើតឡើងសម្រាប់រៀន</b> (មិនមែនលទ្ធផលពិត):</p>
<table style='break-inside:avoid'><tr><th>ក្រុម</th><th>Trades</th><th>Win rate</th><th>Expectancy</th><th>R សរុប</th></tr>
<tr><td>ទាំងអស់</td><td>{ALL['n']}</td><td>{ALL['wr']:.0f}%</td><td>{f2(ALL['e'])}R</td><td>{f2(ALL['tot'])}R</td></tr>
<tr><td>តាមច្បាប់</td><td>{OK_['n']}</td><td>{OK_['wr']:.0f}%</td><td>{f2(OK_['e'])}R</td><td>{f2(OK_['tot'])}R</td></tr>
<tr><td>Rule break</td><td>{BAD['n']}</td><td>{BAD['wr']:.0f}%</td><td>{f2(BAD['e'])}R</td><td>{f2(BAD['tot'])}R</td></tr></table>
""" + equity_two(caption="Practice demo journal · បន្ទាត់បៃតង = បើគ្មាន rule break (trade ទាំងនោះមិនត្រូវបានបើក)") + """
""" + bars([(BREAK_KM[k], round(v, 1), DN if v < 0 else OR) for k, v in BY_BREAK.items()], unit="R", h=180,
           caption="R ពី trade rule break តាមប្រភេទ · practice journal · 'បិទមុន TP' ឈ្នះតិច ប៉ុន្តែបាត់ឱកាស") + f"""
<p>ក្នុងឧទាហរណ៍នេះ មាន rule break <b>{N_BREAK} ដង</b> ({100 * N_BREAK / ALL['n']:.0f}%) ដែល<b>លើសស្តង់ដារ 10%</b> → មិនទាន់ជាប់ផ្នែកទី 4។
"បិទមុន TP" 2 ដង បានបាត់ <b>{EARLY_GIVEN_UP:g}R</b> ធៀបនឹង TP 2R តាម plan (បើតម្លៃពិតជាបានទៅដល់ TP)។ កំហុសធំបំផុតគឺ <b>FOMO</b> (ចូលដោយគ្មាន setup)។</p>
<div class='box ok'>✅ <b>ការកែលម្អ: មួយចំណុចម្ដង</b><br>
<b>បញ្ហា</b>: FOMO 3 ដង ភាគច្រើននៅ session ញូវយ៉ក ក្រោយខាតម្ដង<br>
<b>ច្បាប់ថ្មី</b>: ក្រោយខាត 1 ដង ចាកចេញពី chart 30 នាទី · សរសេរ setup លើក្រដាសមុនចុច order<br>
<b>វាស់</b>: ចំនួន FOMO ក្នុង 20 trades បន្ទាប់ (គោលដៅ 0)</div>
<div class='box warn'>⚠️ កុំកែ<b>ច្បាប់ strategy</b> ព្រោះ 30 trades ខាតតិចតួច។ 30 trades តិចពេកសម្រាប់វាស់ edge។ អ្វីដែលត្រូវកែមុនគេគឺ<b>ការអនុវត្ត</b>។</div>
"""),
        ("ការដាក់ពិន្ទុ Capstone", """
<table style='break-inside:avoid'><tr><th>ផ្នែក</th><th>ពិន្ទុពេញ នៅពេល...</th></tr>
<tr><td>1 · Analysis (15)</td><td>Top-down គ្រប់ TF · តម្លៃជាលេខ · scenario 2 · invalidation</td></tr>
<tr><td>2 · Plan (15)</td><td>គ្រប់ផ្នែក · វាស់បាន · no-trade rules · 1 ទំព័រ</td></tr>
<tr><td>3 · Risk (15)</td><td>Lot ត្រូវ (បង្គត់ចុះ) · daily / weekly limit · streak 10 ខាត</td></tr>
<tr><td>4 · Demo (25)</td><td>30 trades · ≥ 90% តាមច្បាប់ · គ្មានការបំពាន risk</td></tr>
<tr><td>5 · Journal (15)</td><td>គ្រប់ trade · រូប · grade · អារម្មណ៍</td></tr>
<tr><td>6 · Review (15)</td><td>Metrics ត្រូវ · ចែកក្រុម · ការកែលម្អ 1 ចំណុចដែលវាស់បាន</td></tr></table>
<table style='break-inside:avoid'><tr><th>ពិន្ទុ</th><th>លទ្ធផល</th><th>ជំហានបន្ទាប់</th></tr>
<tr><td>85–100</td><td>🎓 ជាប់ល្អណាស់</td><td>អាចពិចារណា live តូច (ផ្នែកទី 9)</td></tr>
<tr><td>70–84</td><td>ជាប់</td><td>Demo 20 trades ទៀតលើចំណុចខ្សោយ</td></tr>
<tr><td>ក្រោម 70 ឬផ្នែក 4 មិនជាប់</td><td>មិនទាន់</td><td>កែ ហើយធ្វើ demo 30 trades ថ្មី</td></tr></table>
<div class='box tip'>💡 Capstone មិនមានថ្ងៃផុតកំណត់ទេ។ អ្នកដែលធ្វើវាឡើងវិញ 2–3 ដង រហូតដល់ជាប់ដោយស្មោះត្រង់ ច្រើនតែរៀនច្រើនជាងអ្នកដែល "ជាប់" លើកដំបូងដោយការបន្ធូរច្បាប់។</div>
"""),
        ("ពី Demo ទៅ Live: ជំហានៗ", """
<p>ការជាប់ Capstone <b>មិនមែន</b>ជាការធានាចំណេញទេ។ វាគ្រាន់តែបង្ហាញថាអ្នកត្រៀមខ្លួនសម្រាប់ជំហានបន្ទាប់: live <b>តូច</b>។</p>
""" + flow([("Live តូច", "0.01 · risk 0.5%", GOLD), ("20–30 trades", "ច្បាប់ដដែល", PU), ("ប្រៀបធៀប", "Live vs demo", BL), ("ពង្រីកបន្តិច", "បើតាមច្បាប់", UP)],
           caption="ពង្រីក risk តែពេលការអនុវត្តល្អ មិនមែនពេលឈ្នះច្រើនដងជាប់") + """
<ul><li>ចាប់ផ្ដើមដោយ risk <b>0.5%</b> ឬ lot អប្បបរមា ទោះ demo ប្រើ 1%</li>
<li>ប្រើ<b>លុយដែលអាចបាត់បង់បាន</b> ប៉ុណ្ណោះ · កុំខ្ចី · កុំប្រើលុយចាំបាច់សម្រាប់ជីវភាព</li>
<li>Live មានអារម្មណ៍ខ្លាំងជាង demo: រំពឹងថា rule break នឹងកើនឡើងដំបូង</li>
<li>ឈប់ ហើយត្រឡប់ទៅ demo វិញ បើបំពាន daily limit 2 ដងក្នុងមួយខែ</li></ul>
<div class='box warn'>⚠️ ការជួញដូរមាសដោយ leverage អាចបាត់បង់លុយលឿន។ គ្មានវគ្គសិក្សា សញ្ញា ឬ strategy ណាមួយ (រួមទាំង XAU.KH) អាចធានាលទ្ធផលបានទេ។
ពិនិត្យ live record ពិតនៅ 📈 <b>Proof</b> ដើម្បីឃើញថា សូម្បីតែប្រព័ន្ធដែលបានសាកល្បង ក៏មានខាត និង drawdown ដែរ។</div>
"""),
        ("បញ្ចប់ Academy · ផ្លូវបន្ទាប់ 🎓", """
<div class='box ok'>🎓 <b>អបអរសាទរ!</b> អ្នកបានបញ្ចប់ <b>XAU.KH Academy 45 ជំពូក</b>: ពីមូលដ្ឋានមាស តាមរយៈ structure · liquidity · ICT · Volume Profile · Order Flow ·
risk · strategy · backtest · psychology រហូតដល់ការប្រឡងអនុវត្តចុងក្រោយ។</div>
<table style='break-inside:avoid'><tr><th>ទម្លាប់រាល់ថ្ងៃ</th><th>ប្រើក្នុង group</th></tr>
<tr><td>មុន session: ពិនិត្យព័ត៌មាន និងម៉ោង 🔴</td><td>📰 News</td></tr>
<tr><td>អាន structure · liquidity · តំបន់</td><td>📊 Analysis · <b>/check</b></td></tr>
<tr><td>ប្រៀបធៀបការវិភាគរបស់អ្នក</td><td>🚨 Signals (Entry · SL · TP · RR)</td></tr>
<tr><td>មើលលទ្ធផលពិត ទាំងឈ្នះ និងខាត</td><td>📈 Proof</td></tr>
<tr><td>Share journal · សួរសំណួរ</td><td>💬 General</td></tr></table>
<ul><li>អានជំពូកដែលអ្នកខ្សោយឡើងវិញ (មើលតារាងក្នុង Chapter 42 ផ្នែកទី 10)</li>
<li>ពិនិត្យ journal រាល់ថ្ងៃសៅរ៍ · ធ្វើ review ធំរាល់ខែ (Chapter 37)</li>
<li>Backtest setup ថ្មីមុនប្រើវា (Chapter 35 · 44) · មួយការផ្លាស់ប្ដូរម្ដង</li></ul>
<div class='box tip'>💡 អ្នក trade ល្អមិនមែនជាអ្នកដែលទាយត្រូវជានិច្ចទេ។ គឺជាអ្នកដែល<b>ការពារដើមទុន</b> <b>គោរពច្បាប់</b> ហើយ<b>រៀនពីគ្រប់ trade</b>។</div>
"""),
    ],
    summary=["Capstone = Analysis → Plan → Risk → Demo 30 trades → Journal → Review",
             "ការវិភាគ និងផែនការត្រូវជាលេខ ហើយមាន invalidation និង no-trade rules",
             "Lot = Risk $ ÷ (SL $ × 100) · បង្គត់ចុះ · risk តូចការពារពីការខាតជាប់",
             "Demo វាស់វិន័យ (≥ 90% តាមច្បាប់) មិនមែនចំណេញ · កែការអនុវត្តមុនកែ strategy",
             "Live ចាប់ផ្ដើមតូច ជាមួយលុយដែលអាចបាត់បង់បាន · គ្មានអ្វីធានាលទ្ធផល"],
    exercise=["សរសេរ market analysis 6 ចំណុចសម្រាប់ chart ថ្ងៃនេះ (វាយ <b>/check</b> ក្នុង group) ហើយប្រៀបធៀបជាមួយ 📊 Analysis។",
              "សរសេរ trading plan 1 ទំព័រ និងតារាង risk សម្រាប់គណនីរបស់អ្នក។",
              "ចាប់ផ្ដើម demo 30 trades លើ MT5 ហើយកត់គ្រប់ trade ក្នុង journal ដោយមាន grade និងអារម្មណ៍។",
              "ក្រោយ 30 trades ធ្វើ performance review ហើយ share លទ្ធផល និងការកែលម្អ 1 ចំណុចក្នុង 💬 General។"],
)
