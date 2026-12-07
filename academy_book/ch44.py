from academy_pdf import flow, bars

UP, DN, BL, OR, GR, GOLD, PU = "#34C759", "#FF3B30", "#0A84FF", "#FF9500", "#8E8E93", "#E0A100", "#AF52DE"

# A made-up practice set of 40 backtest results (in R) and the session of each trade (L = London, N = New York).
# It is ONLY for learning the calculations. It is not a real result of any strategy.
PRACTICE_R = [2, -1, -1, 2, -1, 0.5, -1, 2, -1, -1, 2, -1, 2, -1, -1, -1, 2, -0.4, -1, 2,
              -1, -1, 2, -1, 2, -1, -1, -1, -1, 2, 2, -1, -1, 0.6, -1, 2, -1, -1, 2, -1]
PRACTICE_S = "LNLNNLLLLNNLLNNLLNLLNNLLNNNLNNLLLNNLNLNN"
COST_R = 0.05                     # $0.40 cost per oz on an average SL of $8 = 0.05R per trade


def _wrap(svg, caption):
    return '<div class="fig">' + svg + (f'<div class="cap">{caption}</div>' if caption else "") + "</div>"


def metrics(rs):
    wins = [r for r in rs if r > 0]
    loss = [r for r in rs if r <= 0]
    eq, peak, dd, streak, worst = 0, 0, 0, 0, 0
    for r in rs:
        eq += r
        peak = max(peak, eq)
        dd = max(dd, peak - eq)
        streak = streak + 1 if r < 0 else 0
        worst = max(worst, streak)
    return dict(n=len(rs), w=len(wins), l=len(loss), wr=100 * len(wins) / len(rs), aw=sum(wins) / len(wins),
                al=-sum(loss) / len(loss), e=sum(rs) / len(rs), pf=sum(wins) / -sum(loss), tot=sum(rs), dd=dd, streak=worst)


M = metrics(PRACTICE_R)
M_NET = metrics([r - COST_R for r in PRACTICE_R])
M_IN, M_OUT = metrics(PRACTICE_R[:28]), metrics(PRACTICE_R[28:])
M_L = metrics([r for r, s in zip(PRACTICE_R, PRACTICE_S) if s == "L"])
M_N = metrics([r for r, s in zip(PRACTICE_R, PRACTICE_S) if s == "N"])


def f2(x):
    return f"{x:+.2f}".replace("-", "−")


def equity_curve(rs, w=420, h=200, caption=""):
    """Cumulative R line, before and after costs, with the biggest drop marked."""
    def series(rr):
        out = [0]
        for r in rr:
            out.append(out[-1] + r)
        return out
    a, b = series(rs), series([r - COST_R for r in rs])
    lo, hi = min(a + b), max(a + b)
    X = lambda i: 34 + i * (w - 50) / (len(a) - 1)
    Y = lambda v: h - 26 - (v - lo) * (h - 62) / (hi - lo or 1)
    peak, pi, best = 0, 0, (0, 0, 0)
    for i, v in enumerate(a):
        if v > peak:
            peak, pi = v, i
        if peak - v > best[0]:
            best = (peak - v, pi, i)
    depth, p0, p1 = best
    out = [f'<svg viewBox="0 0 {w} {h}" class="dia">',
           f'<line x1="34" x2="{w - 16}" y1="{Y(0):.1f}" y2="{Y(0):.1f}" stroke="#C7C7CC"/>',
           f'<text x="28" y="{Y(0) + 4:.1f}" text-anchor="end" fill="{GR}" class="st">0R</text>',
           f'<text x="28" y="{Y(hi) + 4:.1f}" text-anchor="end" fill="{GR}" class="st">{hi:+.1f}R</text>',
           f'<rect x="{X(p0):.1f}" y="{Y(a[p0]):.1f}" width="{X(p1) - X(p0):.1f}" height="{Y(a[p1]) - Y(a[p0]):.1f}" fill="{DN}" fill-opacity=".10"/>',
           f'<line x1="{X(28):.1f}" x2="{X(28):.1f}" y1="26" y2="{h - 22}" stroke="{OR}" stroke-dasharray="4 4"/>',
           f'<text x="{X(28) + 4:.1f}" y="20" fill="{OR}" class="st">30% ថ្មី →</text>']
    for s, col, dash in ((a, BL, ""), (b, PU, ' stroke-dasharray="5 4"')):
        out.append('<path d="' + " ".join(f"{'M' if i == 0 else 'L'}{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(s))
                   + f'" fill="none" stroke="{col}" stroke-width="2.2" stroke-linejoin="round"{dash}/>')
    out.append(f'<rect x="200" y="{h - 16}" width="12" height="8" fill="{DN}" fill-opacity=".25"/><text x="216" y="{h - 8}" fill="{DN}" class="st">Max DD −{depth:g}R</text>')
    out.append(f'<rect x="40" y="{h - 14}" width="12" height="4" fill="{BL}"/><text x="56" y="{h - 8}" fill="{BL}" class="st">មុនថ្លៃ</text>')
    out.append(f'<rect x="120" y="{h - 14}" width="12" height="4" fill="{PU}"/><text x="136" y="{h - 8}" fill="{PU}" class="st">ក្រោយថ្លៃ</text>')
    out.append(f'<text x="{w - 16}" y="{h - 8}" text-anchor="end" fill="{GR}" class="st">trade ទី 1 → {len(rs)}</text>')
    out.append("</svg>")
    return _wrap("".join(out), caption)


def timeline(w=420, h=110, caption=""):
    """Six months of data: build period, test period, and the kinds of market inside it."""
    cut = 12 + 0.7 * (w - 24)
    months = ["មិថុនា", "កក្កដា", "សីហា", "កញ្ញា", "តុលា", "វិច្ឆិកា"]
    out = [f'<svg viewBox="0 0 {w} {h}" class="dia">',
           f'<rect x="12" y="14" width="{cut - 14:.1f}" height="34" rx="9" fill="{BL}" fill-opacity=".14" stroke="{BL}"/>',
           f'<rect x="{cut + 2:.1f}" y="14" width="{w - 14 - cut:.1f}" height="34" rx="9" fill="{OR}" fill-opacity=".14" stroke="{OR}"/>',
           f'<text x="{(12 + cut) / 2:.1f}" y="36" text-anchor="middle" fill="{BL}" class="bt">70% ចាស់ · trade 1–28</text>',
           f'<text x="{(cut + w - 12) / 2:.1f}" y="36" text-anchor="middle" fill="{OR}" class="bt">30% · 29–40</text>']
    for i, m in enumerate(months):
        x = 12 + (i + .5) * (w - 24) / 6
        out.append(f'<text x="{x:.1f}" y="66" text-anchor="middle" fill="#6E6E73" class="st">{m}</text>')
    tags = [(0.5, "Trend ↑", UP), (2.0, "Range", OR), (3.3, "News ធំ", PU), (4.6, "Trend ↓", DN)]
    for pos, t, col in tags:
        x = 12 + pos * (w - 24) / 6
        out.append(f'<rect x="{x - 4:.1f}" y="76" width="{(w - 24) / 6 + 8:.1f}" height="20" rx="6" fill="{col}" fill-opacity=".14"/>')
        out.append(f'<text x="{x + (w - 24) / 12:.1f}" y="90" text-anchor="middle" fill="{col}" class="st">{t}</text>')
    out.append("</svg>")
    return _wrap("".join(out), caption)


CH = dict(
    ch=44, part="PART 11 · Final Practical Examinations",
    title_km="ការប្រឡងទី 3: គម្រោង Backtest", title_en="Exam 3 · Backtesting Project: Strategy · Gold Data · Trade Log · Metrics · Weaknesses",
    intro="""Chapter 42 វាស់ថាអ្នក<b>អាន</b> chart បាន។ Chapter 43 វាស់ថាអ្នក<b>រៀបចំផែនការ</b>បាន។ ការប្រឡងទី 3 នេះវាស់សំណួរធំជាងនេះ:
<b>តើអ្នកអាចសាកល្បង strategy មួយដោយស្មោះត្រង់ ហើយរាយការណ៍លទ្ធផលដូចអ្នកស្រាវជ្រាវបានទេ?</b>
អ្នកនឹងជ្រើស strategy មួយ សាកវាលើទិន្នន័យមាសចាស់ក្នុង <span class='en-term'>MT5</span> កត់<b>គ្រប់ trade</b> គណនា metrics ហើយសរសេរ<b>ចំណុចខ្សោយ</b>។
ពិន្ទុមិនអាស្រ័យលើថា strategy ចំណេញ ឬខាតទេ។ ពិន្ទុអាស្រ័យលើ<b>ភាពស្មោះត្រង់ និងភាពត្រឹមត្រូវ</b>នៃការងាររបស់អ្នក។""",
    sections=[
        ("គោលបំណង លក្ខខណ្ឌ និងការដាក់ពិន្ទុ", """
<p>គម្រោងនេះមាន <b>កិច្ចការ 5</b> កិច្ចការនីមួយៗ 20 ពិន្ទុ។ ពេលវេលាប្រហែល <b>1–2 សប្ដាហ៍</b> (30–60 នាទី ក្នុងមួយថ្ងៃ)។</p>
""" + flow([("Strategy", "ច្បាប់ច្បាស់ 100%", BL), ("ទិន្នន័យ", "មាស 3–6 ខែ · MT5", GR), ("Trade Log", "គ្រប់ trade", GOLD),
            ("Metrics", "WR · E · PF · DD", PU), ("ចំណុចខ្សោយ", "ស្មោះត្រង់", DN), ("របាយការណ៍", "1–2 ទំព័រ", UP)],
           caption="កិច្ចការ 5 + របាយការណ៍ · ធ្វើតាមលំដាប់ ហើយកុំត្រឡប់ទៅកែច្បាប់ពាក់កណ្ដាលផ្លូវ") + """
<table style='break-inside:avoid'><tr><th>អ្វីដែលត្រូវប្រគល់</th><th>ទម្រង់</th></tr>
<tr><td>Strategy card (ច្បាប់)</td><td>តារាង 1 ទំព័រ (ផ្នែកទី 2)</td></tr>
<tr><td>Trade log</td><td>Excel / Google Sheets ឬក្រដាស · គ្រប់ trade + រូប</td></tr>
<tr><td>Metrics</td><td>តារាងលទ្ធផល មុន និងក្រោយថ្លៃ</td></tr>
<tr><td>Weakness report</td><td>ចំណុចខ្សោយ 3+ និងដែនកំណត់</td></tr>
<tr><td>សេចក្ដីសម្រេច</td><td>បោះចោល · កែ · ឬទៅ forward test</td></tr></table>
<div class='box tip'>💡 Strategy ដែល<b>ខាត</b> ប៉ុន្តែត្រូវបានសាក និងរាយការណ៍ត្រឹមត្រូវ អាចទទួលពិន្ទុ <b>100</b>។ Strategy ដែល "ឈ្នះ 90%" ប៉ុន្តែជ្រើសតែ trade ល្អ ទទួល <b>0</b> នៅកិច្ចការ 3។</div>
"""),
        ("កិច្ចការ 1 · ជ្រើស Strategy ដែលកំណត់ច្បាស់ (20 ពិន្ទុ)", """
<p>Strategy សម្រាប់ backtest ត្រូវ<b>ច្បាស់ដល់កម្រិត</b>ដែលមនុស្សពីរនាក់ប្រើច្បាប់ដដែល លើ chart ដដែល ហើយទទួលបាន<b>trade ដូចគ្នា</b> (Chapter 34)។
អ្នកអាចប្រើ plan របស់អ្នកពី Chapter 34 / 41 ឬប្រើឧទាហរណ៍ខាងក្រោម។</p>
<table style='break-inside:avoid'><tr><th style='width:27%'>ផ្នែក</th><th>ឧទាហរណ៍: "15m Sweep + CHOCH" (សម្រាប់រៀនប៉ុណ្ណោះ)</th></tr>
<tr><td>Market · TF</td><td>XAUUSD · bias 1H · entry 15m</td></tr>
<tr><td>ម៉ោង</td><td>14:00–23:00 ម៉ោងកម្ពុជា (ឡុងដ៍ + ញូវយ៉ក) · 1 trade ក្នុងមួយថ្ងៃ</td></tr>
<tr><td>Setup</td><td>តម្លៃ <span class='en-term'>sweep</span> high ឬ low នៃ session អាស៊ី (06:00–14:00)</td></tr>
<tr><td>Entry</td><td>ក្រោយ sweep ទៀន 15m <b>បិទ</b>ឆ្លង swing ផ្ទុយ (<span class='en-term'>CHOCH</span>) ដោយ body ធំជាង ATR(14) → ចូលនៅតម្លៃបិទ</td></tr>
<tr><td>SL · TP</td><td>SL ហួស wick នៃ sweep + $1 · TP = 2R · បិទដោយដៃនៅ 23:00 បើមិនទាន់ដល់</td></tr>
<tr><td>No-trade</td><td>ព័ត៌មាន 🔴 ±30 នាទី · SL ធំជាង $15 · spread លើស $0.50</td></tr></table>
<div class='box warn'>⚠️ ពាក្យដូចជា "ទៀនខ្លាំង" "ទីផ្សារល្អ" "មើលទៅច្បាស់" <b>មិនអាចវាស់បាន</b>។ ប្ដូរវាទៅជាលេខ: "body &gt; ATR(14)" · "spread ≤ $0.50" · "SL ≤ $15"។</div>
<ol><li><b>(10)</b> សរសេរ strategy card របស់អ្នក ដោយគ្រប់ជួរវាស់បាន។</li>
<li><b>(5)</b> ឱ្យមិត្តម្នាក់អានច្បាប់ ហើយរក trade លើ chart 1 សប្ដាហ៍។ គាត់រកឃើញ trade ដូចអ្នកទេ?</li>
<li><b>(5)</b> សរសេរ<b>មុន</b>ចាប់ផ្ដើម: អ្នករំពឹងលទ្ធផលអ្វី ហើយលទ្ធផលអ្វីនឹងធ្វើឱ្យអ្នកបោះចោល strategy?</li></ol>
"""),
        ("កិច្ចការ 2 · សាកលើទិន្នន័យមាសអតីតកាល (20 ពិន្ទុ)", """
<p>ប្រើ <span class='en-term'>MT5</span> ដោយដៃ (manual) ដូចបានរៀនក្នុង Chapter 35: បិទ <span class='en-term'>Auto Scroll</span> រំកិលទៅថ្ងៃចាប់ផ្ដើម ហើយចុច <b>F12</b>
ដើម្បីទៅមុខ<b>មួយទៀនម្ដងៗ</b>។ កុំមើលទៀនខាងស្ដាំ (អនាគត) មុនសម្រេចចិត្ត។</p>
""" + timeline(caption="ឧទាហរណ៍ទិន្នន័យ 6 ខែ: ត្រូវមានស្ថានភាពច្រើនប្រភេទ · ចែក 70% (ចាស់) និង 30% (ថ្មី) មុនចាប់ផ្ដើម") + """
<table style='break-inside:avoid'><tr><th>ពិនិត្យ</th><th>ស្តង់ដារ</th></tr>
<tr><td>រយៈពេល</td><td>យ៉ាងតិច <b>3–6 ខែ</b> · strategy 4H ត្រូវការយូរជាងនេះ</td></tr>
<tr><td>ស្ថានភាព</td><td>មាន trend ឡើង · trend ចុះ · range · សប្ដាហ៍ព័ត៌មានធំ (CPI · NFP · FOMC)</td></tr>
<tr><td>ចំនួន trade</td><td>គោលដៅ <b>30+</b> · តិចជាងនេះ = ពង្រីករយៈពេល</td></tr>
<tr><td>ម៉ោង</td><td>MT5 បង្ហាញម៉ោង server (ច្រើនតែ GMT+2/+3) → ប្ដូរទៅម៉ោងកម្ពុជា (GMT+7) មុនកត់</td></tr>
<tr><td>ទិន្នន័យ</td><td>ពិនិត្យទៀនបាត់ ឬ gap ថ្ងៃច័ន្ទ · ប្រើ broker តែមួយពេញ project</td></tr></table>
<div class='box warn'>⚠️ <b>Look-ahead bias</b>: បើអ្នកចាំថាសប្ដាហ៍នោះមាសឡើងខ្លាំង អ្នកនឹង "ឃើញ" setup ទិញច្រើនជាងការពិត។ ជ្រើសរយៈពេលដែលអ្នក<b>មិនបានមើល</b>ថ្មីៗ។</div>
<ol><li><b>(10)</b> សរសេររយៈពេល broker timeframe និងចំនួនថ្ងៃដែលបានពិនិត្យ។</li>
<li><b>(10)</b> កំណត់ថាខែនីមួយៗជាស្ថានភាពអ្វី (trend · range · news) ដើម្បីប្រើពេលវិភាគចំណុចខ្សោយ។</li></ol>
"""),
        ("កិច្ចការ 3 · កត់គ្រប់ Trade ដែលត្រូវលក្ខខណ្ឌ (20 ពិន្ទុ)", """
<p>"Trade ដែលត្រូវលក្ខខណ្ឌ" (<span class='en-term'>qualifying trade</span>) = គ្រប់ពេលដែលច្បាប់និយាយថា "ចូល"។ អ្នក<b>មិនមានសិទ្ធិ</b>រំលងវា ដោយសារ "មើលទៅមិនល្អ" ទេ
ព្រោះពេល trade ពិត អ្នកមិនដឹងលទ្ធផលជាមុន។</p>
""" + flow([("ទៀនបិទ", "F12 មួយទៀន", GR), ("ច្បាប់ពេញ?", "បាទ → កត់ភ្លាម", BL), ("Entry · SL · TP", "មុនរំកិលបន្ត", GOLD), ("រំកិល", "ដល់ SL / TP / 23:00", PU), ("លទ្ធផល", "ជា R + រូប", UP)],
           caption="កត់ entry · SL · TP មុនពេលឃើញលទ្ធផល · បន្ទាប់មកទើបរំកិលទៅមុខ") + """
<table style='break-inside:avoid;font-size:8.6pt'><tr><th>#</th><th>ថ្ងៃ · ម៉ោង KH</th><th>ទិស</th><th>Entry</th><th>SL ($)</th><th>Exit</th><th>R</th><th>កំណត់</th></tr>
<tr><td>1</td><td>02 Jun 15:15</td><td>Buy</td><td>4,031.2</td><td>4,024.0 (7.2)</td><td>TP</td><td>+2</td><td>London · sweep Asia low</td></tr>
<tr><td>2</td><td>03 Jun 20:45</td><td>Sell</td><td>4,048.6</td><td>4,057.1 (8.5)</td><td>SL</td><td>−1</td><td>NY · 30 នាទីក្រោយ news</td></tr>
<tr><td>6</td><td>11 Jun 16:00</td><td>Buy</td><td>4,012.4</td><td>4,004.9 (7.5)</td><td>23:00</td><td>+0.5</td><td>Time exit</td></tr></table>
<p style='font-size:9pt;color:#6E6E73'>តម្លៃក្នុងតារាងជាឧទាហរណ៍រចនាសម្ព័ន្ធ មិនមែនតម្លៃពិតនៃថ្ងៃទាំងនោះទេ។ ឧ. trade 1: TP = 2 × $7.2 = +$14.4 = 144 pips = +2R។</p>
<div class='box warn'>⚠️ <b>Cherry-picking</b> (ជ្រើសតែ trade ល្អ) និង<b>ការលុប trade "ចម្លែក"</b> ធ្វើឱ្យលទ្ធផលល្អជាងការពិត ហើយអ្នកនឹងបាត់លុយពិតដើម្បីរកឃើញការពិតនោះ។</div>
<ol><li><b>(10)</b> កត់គ្រប់ trade ក្នុង log ដោយមានរូប chart ពេលចូល (Chapter 37)។</li>
<li><b>(5)</b> កត់ផងដែរ setup ដែល "<b>ជិតត្រូវ</b>" តែមិនពេញលក្ខខណ្ឌ។ វាជួយរកច្បាប់ដែលមិនច្បាស់។</li>
<li><b>(5)</b> រាប់: មាន trade ប៉ុន្មានដែលអ្នក<b>ស្ទាក់ស្ទើរ</b>ថាត្រូវលក្ខខណ្ឌឬអត់? (លើស 10% = ច្បាប់ត្រូវកែឱ្យច្បាស់)</li></ol>
"""),
        ("កិច្ចការ 4 · គណនា Performance Metrics (20 ពិន្ទុ)", """
<p>ពេល log ពេញ គណនា metrics ទាំងនេះ (រូបមន្តពី Chapter 35)។ គិតជា <b>R</b> ជានិច្ច ដើម្បីកុំឱ្យលទ្ធផលពឹងលើទំហំ lot។</p>
<table style='break-inside:avoid'><tr><th>Metric</th><th>រូបមន្ត</th></tr>
<tr><td><span class='en-term'>Win rate</span></td><td>trade ឈ្នះ ÷ trade សរុប</td></tr>
<tr><td><span class='en-term'>Avg win · Avg loss</span></td><td>R ឈ្នះសរុប ÷ ចំនួនឈ្នះ · R ខាតសរុប ÷ ចំនួនខាត</td></tr>
<tr><td><span class='en-term'>Expectancy</span></td><td>R សរុប ÷ trade សរុប (= Win% × Avg win − Loss% × Avg loss)</td></tr>
<tr><td><span class='en-term'>Profit factor</span></td><td>R ឈ្នះសរុប ÷ R ខាតសរុប</td></tr>
<tr><td><span class='en-term'>Max drawdown</span></td><td>ធ្លាក់ធំបំផុតពីកំពូល equity ទៅបាត (R)</td></tr>
<tr><td>ខាតជាប់វែងបំផុត</td><td>ចំនួន −R ជាប់គ្នាច្រើនបំផុត</td></tr>
<tr><td>ក្រោយថ្លៃ</td><td>R នីមួយៗ − (ថ្លៃ $ ÷ SL $)</td></tr></table>
<div class='box tip'>💡 <b>ថ្លៃគិតជា R</b>: spread + commission + slippage ប្រហែល <b>$0.40</b> ក្នុង 1 oz (0.01 lot) = 4 pips។ ជាមួយ SL មធ្យម <b>$8</b>: 0.40 ÷ 8 = <b>0.05R</b> ក្នុងមួយ trade។
ប្រើថ្លៃពិតពី broker របស់អ្នក (មើល spread ក្នុង MT5 នៅម៉ោងដែលអ្នក trade)។</div>
<ol><li><b>(12)</b> គណនា metrics ទាំង 7 សម្រាប់ log របស់អ្នក ទាំង<b>មុន</b> និង<b>ក្រោយ</b>ថ្លៃ។</li>
<li><b>(4)</b> គណនាដាច់ដោយឡែក សម្រាប់ 70% ចាស់ និង 30% ថ្មី។</li>
<li><b>(4)</b> ជាមួយ risk 1% ក្នុងមួយ trade Max DD របស់អ្នកស្មើប្រហែលប៉ុន្មាន % នៃគណនី?</li></ol>
"""),
        ("ឧទាហរណ៍ចម្លើយ · Practice Dataset 40 Trades", f"""
<p>ដើម្បីហ្វឹកហាត់ការគណនា យើងប្រើ <b>លទ្ធផល 40 trades ដែលបង្កើតឡើងសម្រាប់រៀន</b> (មិនមែនលទ្ធផលពិតនៃ strategy ណាមួយទេ)។
TP = +2R · SL = −1R · time exit = +0.5R, −0.4R, +0.6R។</p>
<table style='break-inside:avoid'><tr><th>Metric</th><th>គណនា</th><th>មុនថ្លៃ</th><th>ក្រោយថ្លៃ</th></tr>
<tr><td>Trades · ឈ្នះ</td><td>{M['w']} ÷ {M['n']}</td><td><b>{M['wr']:.1f}%</b></td><td>{M_NET['wr']:.1f}%</td></tr>
<tr><td>Avg win · Avg loss</td><td></td><td>{M['aw']:.2f}R · {M['al']:.2f}R</td><td>{M_NET['aw']:.2f}R · {M_NET['al']:.2f}R</td></tr>
<tr><td>R សរុប</td><td>បូកគ្រប់ trade</td><td>{f2(M['tot'])}R</td><td>{f2(M_NET['tot'])}R</td></tr>
<tr><td>Expectancy</td><td>R សរុប ÷ {M['n']}</td><td><b>{f2(M['e'])}R</b></td><td><b>{f2(M_NET['e'])}R</b></td></tr>
<tr><td>Profit factor</td><td>ឈ្នះ ÷ ខាត</td><td>{M['pf']:.2f}</td><td>{M_NET['pf']:.2f}</td></tr>
<tr><td>Max DD · ខាតជាប់</td><td></td><td>−{M['dd']:g}R · {M['streak']} ដង</td><td>−{M_NET['dd']:.1f}R · {M_NET['streak']} ដង</td></tr></table>
""" + equity_curve(PRACTICE_R, caption=f"Equity curve នៃ practice dataset · ចុងក្រោយ {f2(M['tot'])}R មុនថ្លៃ · {f2(M_NET['tot'])}R ក្រោយថ្លៃ") + f"""
<p>ជាមួយ risk 1% Max DD −{M['dd']:g}R ≈ <b>−{M['dd']:g}%</b> នៃគណនី។ ចាំថា live អាចអាក្រក់ជាងនេះ <b>1.5–2 ដង</b> (Chapter 35)។</p>
<div class='box warn'>⚠️ ក្រោយថ្លៃ expectancy ធ្លាក់ពី {f2(M['e'])}R មក <b>{f2(M_NET['e'])}R</b>។ Edge នេះ<b>ស្ដើងណាស់</b>: ថ្លៃ ឬ slippage កើនបន្តិច អាចធ្វើឱ្យវាក្លាយជាខាត។</div>
"""),
        ("ប្រៀបធៀប: In-sample · Out-of-sample · Session", f"""
<p>លទ្ធផលសរុបតែមួយលាក់ព័ត៌មានច្រើន។ ចែក log ជាក្រុម ដើម្បីមើលថា edge មកពីណា:</p>
""" + bars([("70% ចាស់", round(M_IN['e'], 2), GOLD), ("30% ថ្មី", round(M_OUT['e'], 2), OR), ("London", round(M_L['e'], 2), UP),
            ("New York", round(M_N['e'], 2), DN), ("សរុបក្រោយថ្លៃ", round(M_NET['e'], 2), PU)], unit="R", h=190,
           caption="Expectancy (R / trade) តាមក្រុម · practice dataset · មុនថ្លៃ លើកលែងតែរបារចុងក្រោយ") + f"""
<table style='break-inside:avoid'><tr><th>ក្រុម</th><th>Trades</th><th>Win rate</th><th>Expectancy</th></tr>
<tr><td>70% ចាស់ (1–28)</td><td>{M_IN['n']}</td><td>{M_IN['wr']:.0f}%</td><td>{f2(M_IN['e'])}R</td></tr>
<tr><td>30% ថ្មី (29–40)</td><td>{M_OUT['n']}</td><td>{M_OUT['wr']:.0f}%</td><td>{f2(M_OUT['e'])}R</td></tr>
<tr><td>London (14:00–19:00)</td><td>{M_L['n']}</td><td>{M_L['wr']:.0f}%</td><td>{f2(M_L['e'])}R</td></tr>
<tr><td>New York (19:00–23:00)</td><td>{M_N['n']}</td><td>{M_N['wr']:.0f}%</td><td>{f2(M_N['e'])}R</td></tr></table>
<div class='box warn'>⚠️ <b>អន្ទាក់</b>: "លុប New York ចោល ហើយ strategy ល្អ!" ការសម្រេចនេះធ្វើ<b>ក្រោយ</b>ឃើញលទ្ធផល ហើយក្រុមនីមួយៗមានតែ ~20 trades = <span class='en-term'>overfitting</span>។
វាជា<b>សម្មតិកម្ម</b>សម្រាប់សាកលើទិន្នន័យថ្មី មិនមែនការរកឃើញទេ។</div>
"""),
        ("កិច្ចការ 5 · ពន្យល់ចំណុចខ្សោយ និងដែនកំណត់ (20 ពិន្ទុ)", """
<p>ផ្នែកនេះបែងចែកអ្នកស្រាវជ្រាវពីអ្នកលក់ strategy។ សរសេរយ៉ាងតិច <b>3 ចំណុចខ្សោយ</b>របស់ strategy និង <b>3 ដែនកំណត់</b>នៃ backtest ខ្លួនឯង។</p>
<table style='break-inside:avoid'><tr><th>ចំណុចខ្សោយ (strategy)</th><th>ឧទាហរណ៍ពី practice dataset</th></tr>
<tr><td>ពេលណាវាមិនដំណើរការ?</td><td>Session ញូវយ៉ក · ថ្ងៃ news ធំ (sweep ក្លែង ច្រើន)</td></tr>
<tr><td>ពឹងលើថ្លៃ</td><td>Edge ស្ដើង · ថ្លៃ 0.05R ស៊ីភាគច្រើននៃចំណេញ</td></tr>
<tr><td>Drawdown · ខាតជាប់</td><td>ខាតជាប់ 4 ដង · Max DD −4R: ត្រូវទ្រាំផ្លូវចិត្ត</td></tr>
<tr><td>ពឹងលើលេខមួយ</td><td>ប្ដូរ TP 2R → 1.5R ឬ ATR → 1.2×ATR តើនៅវិជ្ជមានទេ?</td></tr></table>
<table style='break-inside:avoid'><tr><th>ដែនកំណត់ (backtest)</th><th>ហេតុអ្វីសំខាន់</th></tr>
<tr><td>Sample តូច</td><td>40 trades: win rate ពិតអាចខុស ±15% ពីអ្វីដែលឃើញ</td></tr>
<tr><td>Manual bias</td><td>ការសម្រេច "CHOCH ឬអត់" អាចលំអៀងតាមអ្វីដែលភ្នែកចង់ឃើញ</td></tr>
<tr><td>Execution</td><td>Backtest មិនមាន slippage ពិត · ការភ័យខ្លាច · ការភ្លេច ឬការមកយឺត</td></tr>
<tr><td>ស្ថានភាពទីផ្សារ</td><td>6 ខែ ប្រហែលមិនមានគ្រប់ប្រភេទទីផ្សារ · អនាគតអាចខុស</td></tr></table>
<div class='box ok'>✅ <b>គំរូប្រយោគល្អ</b>: "Strategy មាន expectancy +0.02R ក្រោយថ្លៃ លើ 40 trades ដែលតិចពេកសម្រាប់សន្និដ្ឋាន។ លទ្ធផលល្អភាគច្រើនមកពី London ប៉ុន្តែការបែងចែកនេះធ្វើក្រោយ ហើយត្រូវសាកលើទិន្នន័យថ្មី។"</div>
<div class='box warn'>⚠️ ប្រយោគដូចជា "Strategy នេះឈ្នះជានិច្ច" ឬ "ធានាចំណេញ" = <b>0 ពិន្ទុ</b>។ គ្មាន backtest ណាមួយអាចធានាអនាគតបានទេ។</div>
"""),
        ("ការដាក់ពិន្ទុ និងសេចក្ដីសម្រេចក្រោយ Project", f"""
<table style='break-inside:avoid'><tr><th>កិច្ចការ</th><th>ពិន្ទុពេញ នៅពេល...</th></tr>
<tr><td>1 · Strategy</td><td>គ្រប់ជួរវាស់បាន · មនុស្សផ្សេងរក trade ដូចគ្នា</td></tr>
<tr><td>2 · ទិន្នន័យ</td><td>3–6 ខែ+ · ស្ថានភាពច្រើន · ចែក 70/30 មុនចាប់ផ្ដើម</td></tr>
<tr><td>3 · Trade log</td><td>គ្រប់ trade · មានរូប · គ្មាន cherry-picking</td></tr>
<tr><td>4 · Metrics</td><td>គណនាត្រូវ · មុន និងក្រោយថ្លៃ · 70/30</td></tr>
<tr><td>5 · ចំណុចខ្សោយ</td><td>3+ ចំណុចខ្សោយ · 3+ ដែនកំណត់ · គ្មានការសន្យា</td></tr></table>
""" + flow([("ក្រោយថ្លៃ ≤ 0", "បោះចោល ឬកែច្បាប់", DN), ("វិជ្ជមាន តែស្ដើង", "ទិន្នន័យបន្ថែម", OR), ("ជាប់បញ្ជី Ch 35", "Forward test", UP), ("Demo 30+", "Chapter 45", BL)],
           caption="សេចក្ដីសម្រេចក្រោយ backtest · កែច្បាប់ = ចាប់ផ្ដើម backtest ថ្មីលើទិន្នន័យថ្មី") + f"""
<div class='box ok'>✅ <b>សេចក្ដីសម្រេចគំរូ (practice dataset)</b>: Expectancy ក្រោយថ្លៃ {f2(M_NET['e'])}R · PF {M_NET['pf']:.2f} (តិចជាង 1.3) · មានតែ 40 trades
→ <b>មិនទាន់ជាប់</b>បញ្ជីសម្រេចចិត្ត Chapter 35។ ជំហានបន្ទាប់: ពង្រីកទិន្នន័យ 6 ខែទៀត ដោយ<b>មិនកែច្បាប់</b> ហើយសាកសម្មតិកម្ម "London ប៉ុណ្ណោះ" ដាច់ដោយឡែក។</div>
"""),
        ("Template របាយការណ៍ និងកំហុសញឹកញាប់", """
<div class='box ok'>✅ <b>Backtest Report (1–2 ទំព័រ)</b><br>
<b>1. Strategy</b>: ឈ្មោះ ____ · TF ____ · ម៉ោង ____ · ច្បាប់ (ភ្ជាប់ card)<br>
<b>2. ទិន្នន័យ</b>: ពី ____ ដល់ ____ · broker ____ · ស្ថានភាព ____<br>
<b>3. លទ្ធផល</b>: trades ____ · WR ____% · E ____R · PF ____ · Max DD ____R · ខាតជាប់ ____<br>
<b>4. ក្រោយថ្លៃ</b>: ថ្លៃ $____ / oz · E ____R · PF ____<br>
<b>5. 70% / 30%</b>: E ____R / ____R<br>
<b>6. ចំណុចខ្សោយ</b>: (1) ____ (2) ____ (3) ____<br>
<b>7. ដែនកំណត់</b>: (1) ____ (2) ____ (3) ____<br>
<b>8. សេចក្ដីសម្រេច</b>: បោះចោល / កែ / forward test · ហេតុផល ____</div>
<ul><li>❌ កែច្បាប់ពាក់កណ្ដាល ហើយបន្តរាប់ trade ចាស់ (ត្រូវចាប់ផ្ដើមឡើងវិញ)</li>
<li>❌ ភ្លេចថ្លៃ spread / commission / slippage</li>
<li>❌ សន្និដ្ឋានពី 10–15 trades</li>
<li>❌ ប្រើតែខែដែល "ចាំថាល្អ"</li>
<li>❌ យកលទ្ធផលល្អបំផុតពីការសាក 20 versions ហើយហៅថា "strategy"</li></ul>
<div class='box tip'>💡 XAU.KH ក៏ធ្វើការងារដូចគ្នានេះមុនផ្ញើ 🚨 Signals: idea ជាច្រើនត្រូវបាន<b>បោះចោល</b>ក្រោយ backtest។ ប្រៀបធៀបផងដែរ backtest ជាមួយ live record ពិតនៅ 📈 <b>Proof</b>: live តែងតែខុសពី backtest ខ្លះ។</div>
"""),
    ],
    summary=["Strategy សម្រាប់ backtest ត្រូវវាស់បាន 100%: មនុស្សពីរនាក់ត្រូវរក trade ដូចគ្នា",
             "សាកលើមាស 3–6 ខែ+ ក្នុង MT5 ដោយ F12 មួយទៀនម្ដងៗ · ចែក 70/30 មុនចាប់ផ្ដើម",
             "កត់គ្រប់ trade ដែលត្រូវលក្ខខណ្ឌ ទាំងឈ្នះ និងខាត · គ្មាន cherry-picking",
             "គណនា WR · Expectancy · PF · Max DD · ខាតជាប់ ទាំងមុន និងក្រោយថ្លៃ",
             "របាយការណ៍ល្អនិយាយពីចំណុចខ្សោយ និងដែនកំណត់ដោយស្មោះត្រង់ មិនសន្យាចំណេញ"],
    exercise=["គណនា practice: 10 trades = +2, −1, −1, +2, −1, +2, −1, −1, −1, +2។ រក WR · Expectancy · PF · Max DD។",
              "ជាមួយ SL មធ្យម $5 និងថ្លៃ $0.40/oz ថ្លៃគិតជា R ប៉ុន្មាន? Expectancy ខាងលើនៅវិជ្ជមានទេ?",
              "សរសេរ strategy card របស់អ្នក ហើយធ្វើ backtest យ៉ាងតិច 30 trades ក្នុង MT5។",
              "បំពេញ Backtest Report ហើយ share សេចក្ដីសង្ខេប 3 បន្ទាត់ក្នុង 💬 General ដើម្បីទទួលមតិ។"],
)
