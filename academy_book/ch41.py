from academy_pdf import zigzag, flow, bars

UP, DN, BL, OR, GR, GOLD, PU = "#34C759", "#FF3B30", "#0A84FF", "#FF9500", "#8E8E93", "#E0A100", "#AF52DE"


def _wrap(svg, caption):
    return '<div class="fig">' + svg + (f'<div class="cap">{caption}</div>' if caption else "") + "</div>"


def system_house(w=420, h=210, caption=""):
    """A trading system drawn as a house: roof = results, pillars = parts, base = technology/data and the trader."""
    out = [f'<svg viewBox="0 0 {w} {h}" class="dia">',
           f'<path d="M30,62 L{w / 2},14 L{w - 30},62 Z" fill="{GOLD}" fill-opacity=".16" stroke="{GOLD}" stroke-width="1.4"/>',
           f'<text x="{w / 2}" y="50" text-anchor="middle" fill="#1C1C1E" class="bt">លទ្ធផលស្ថិរភាព · Consistency</text>']
    pillars = [("Strategy", "Setup 1–3", PU), ("Risk", "% · max ថ្ងៃ", DN), ("Execution", "Checklist", BL), ("Review", "Journal", UP)]
    pw, gap = 80, (w - 60 - 4 * 80) / 3
    for i, (t, s, col) in enumerate(pillars):
        x = 30 + i * (pw + gap)
        out.append(f'<rect x="{x:.1f}" y="70" width="{pw}" height="84" rx="8" fill="{col}" fill-opacity=".12" stroke="{col}" stroke-width="1.4"/>')
        out.append(f'<text x="{x + pw / 2:.1f}" y="104" text-anchor="middle" fill="{col}" class="bt">{t}</text>')
        out.append(f'<text x="{x + pw / 2:.1f}" y="124" text-anchor="middle" fill="#6E6E73" class="st">{s}</text>')
    out.append(f'<rect x="20" y="162" width="{w - 40}" height="34" rx="8" fill="#1C1C1E" fill-opacity=".08" stroke="#8E8E93"/>')
    out.append(f'<text x="{w / 2}" y="184" text-anchor="middle" fill="#1C1C1E" class="st">មូលដ្ឋាន: Technology · Data · ចិត្តរបស់អ្នក trade</text>')
    out.append("</svg>")
    return _wrap("".join(out), caption)


def equity_band(w=420, h=190, caption=""):
    """Live equity curve compared with the band expected from the backtest, plus a stop line."""
    exp_mid = [0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20]
    live = [0, 2, 5, 3, 7, 10, 8, 12, 15, 13, 17]
    n = len(live)
    X = lambda i: 30 + i * (w - 50) / (n - 1)
    Y = lambda v: h - 30 - (v + 12) * (h - 50) / 50
    top = " ".join(f"{'M' if i == 0 else 'L'}{X(i):.1f},{Y(v + 2 + i * 0.9):.1f}" for i, v in enumerate(exp_mid))
    bot = " ".join(f"L{X(i):.1f},{Y(v - 2 - i * 0.9):.1f}" for i, v in reversed(list(enumerate(exp_mid))))
    lp = " ".join(f"{'M' if i == 0 else 'L'}{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(live))
    out = [f'<svg viewBox="0 0 {w} {h}" class="dia">',
           f'<path d="{top} {bot} Z" fill="{BL}" fill-opacity=".12"/>',
           f'<line x1="30" x2="{w - 20}" y1="{Y(-8):.1f}" y2="{Y(-8):.1f}" stroke="{DN}" stroke-dasharray="5 4" stroke-width="1.4"/>',
           f'<text x="{w - 22}" y="{Y(-8) - 5:.1f}" text-anchor="end" fill="{DN}" class="lt">ឈប់ពិនិត្យ: DD លើសដែនកំណត់</text>',
           f'<path d="{lp}" fill="none" stroke="#1C1C1E" stroke-width="2.4" stroke-linejoin="round"/>',
           f'<rect x="34" y="12" width="12" height="8" fill="{BL}" fill-opacity=".3"/><text x="50" y="20" fill="{BL}" class="lt">តំបន់រំពឹងពី backtest</text>',
           f'<rect x="{w / 2 + 30:.0f}" y="15" width="12" height="3" fill="#1C1C1E"/><text x="{w / 2 + 46:.0f}" y="20" fill="#1C1C1E" class="lt">Live (R)</text>',
           f'<text x="30" y="{h - 10}" fill="{GR}" class="st">trade →</text>',
           "</svg>"]
    return _wrap("".join(out), caption)


CH = dict(
    ch=41, part="PART 10 · Professional Trading Development",
    title_km="កសាងប្រព័ន្ធ Trade បែបអាជីព", title_en="Building a Professional Trading System: Playbook · Risk Framework · Benchmarks · Rules · Improvement · Technology",
    intro="""អ្នក trade ចាប់ផ្ដើមមាន<b>គំនិត</b>។ អ្នក trade អាជីពមាន<b>ប្រព័ន្ធ</b>។
ប្រព័ន្ធ (trading system) គឺជាការភ្ជាប់អ្វីៗដែលអ្នកបានរៀនទាំងអស់: strategy (Chapter 34), backtest និង forward test (Chapter 35–36),
journal (Chapter 37), ចិត្តសាស្ត្រ (Chapter 38) និងការវិភាគប្រចាំថ្ងៃ (Chapter 39) ឱ្យទៅជា<b>សៀវភៅច្បាប់មួយ</b>ដែលអ្នកធ្វើតាមរាល់ថ្ងៃ។
ប្រព័ន្ធល្អ<b>មិនធានា</b>ប្រាក់ចំណេញទេ។ វាធ្វើឱ្យលទ្ធផលរបស់អ្នក<b>វាស់បាន</b> <b>ពន្យល់បាន</b> និង<b>កែលម្អបាន</b>។""",
    sections=[
        ("Trading Playbook: សៀវភៅច្បាប់ផ្ទាល់ខ្លួន", """
<p><span class='en-term'>Playbook</span> = ឯកសារមួយ (1–3 ទំព័រ) ដែលសរសេរ<b>អ្វី</b>ដែលអ្នក trade <b>ពេលណា</b> <b>ទំហំប៉ុន្មាន</b> និង<b>ពេលណាឈប់</b>។
បើមិនបានសរសេរ វាមិនមែនជាច្បាប់ទេ គឺជាអារម្មណ៍។</p>
""" + system_house(caption="ប្រព័ន្ធមួយ = សសរ 4 (Strategy · Risk · Execution · Review) លើមូលដ្ឋាន technology, data និងចិត្ត") + """
<ol><li>Setup 1–3 ដែលបាន<b>សាកល្បង</b> (មិនច្រើនពេក)</li>
<li>Risk framework: % ក្នុង trade · max ថ្ងៃ/សប្ដាហ៍ · ដែនកំណត់ drawdown</li>
<li>ម៉ោង trade និងម៉ោង<b>មិន</b> trade</li>
<li>Benchmark: win rate និង avg R ដែលរំពឹង (ពី backtest)</li>
<li>Checklist មុនចូល</li>
<li>Review ប្រចាំសប្ដាហ៍ → កែលម្អបន្តិចម្ដងៗ</li></ol>
<div class='box tip'>💡 Playbook ល្អ ខ្លី និងច្បាស់គ្រប់គ្រាន់ ដែល<b>មនុស្សម្នាក់ទៀត</b>អាចយកទៅ trade តាម ហើយទទួលបាន trade ដូចអ្នក។</div>
"""),
        ("Strategy Selection: ជ្រើស Strategy ដែលសមនឹងអ្នក", """
<p>Strategy "ល្អបំផុត" គឺជា strategy ដែល<b>មាន edge ក្នុងការសាកល្បង</b> ហើយ<b>អ្នកអាចធ្វើតាមបាន</b>ក្នុងជីវិតពិត។
Setup ដែលល្អលើក្រដាស តែត្រូវការមើលអេក្រង់ 8 ម៉ោង គ្មានប្រយោជន៍សម្រាប់អ្នកដែលធ្វើការពេលថ្ងៃ។</p>
<table style='break-inside:avoid'><tr><th>សំណួរ</th><th>បើចម្លើយគឺ...</th><th>Strategy សមស្រប</th></tr>
<tr><td>ពេលទំនេរប៉ុន្មាន?</td><td>1 ម៉ោង/ថ្ងៃ</td><td>4H setup · ដាក់ Alert · limit order</td></tr>
<tr><td>ម៉ោងណា?</td><td>ល្ងាច (ម៉ោងកម្ពុជា)</td><td>London ចុង / New York</td></tr>
<tr><td>ទ្រាំខាតជាប់គ្នាបាន?</td><td>មិនសូវ</td><td>Win rate ខ្ពស់ · TP ជិត</td></tr>
<tr><td>គណនីប៉ុន្មាន?</td><td>តូច ($200–500)</td><td>SL តូចល្មម · cent account · 0.01 lot</td></tr>
<tr><td>ចូលចិត្តលឿន?</td><td>បាទ ហើយមានពេល</td><td>Scalp តែក្នុង context ខ្លាំង (Chapter 40)</td></tr></table>
""" + flow([("Edge?", "Backtest ល្អ?", BL), ("សមនឹងជីវិត?", "ម៉ោង · ពេល", PU), ("សមនឹងចិត្ត?", "ខាតជាប់", GOLD), ("ជ្រើស 1–3", "ទុកតែល្អបំផុត", UP)],
           caption="Filter 4 ជាន់: setup ត្រូវឆ្លងកាត់ទាំងអស់មុនចូល playbook") + """
<div class='box warn'>⚠️ Setup 10 ប្រភេទ = វាស់មិនបាន។ ពេលខាត អ្នកមិនដឹងថា setup ណាខូច។ ចាប់ផ្ដើមដោយ <b>setup មួយ</b> រហូតដល់មាន trade 50+ ក្នុង journal។</div>
"""),
        ("Risk Framework: ក្របខ័ណ្ឌ Risk", """
<p>Risk framework ការពារគណនីពីថ្ងៃអាក្រក់ និងពីខ្លួនអ្នកផ្ទាល់។ វាមាន 3 ជាន់:</p>
<table style='break-inside:avoid'><tr><th>ជាន់</th><th>ច្បាប់ឧទាហរណ៍</th><th>គណនី $2,000</th></tr>
<tr><td><b>Trade</b></td><td>Risk 0.5–1%</td><td>$10–$20 · SL $10 → 0.01–0.02 lot</td></tr>
<tr><td><b>ថ្ងៃ</b></td><td>ខាត 2R ឈប់</td><td>ប្រហែល $40</td></tr>
<tr><td><b>សប្ដាហ៍</b></td><td>ខាត 4–5R ឈប់ពិនិត្យ</td><td>ប្រហែល $80–$100</td></tr>
<tr><td><b>Drawdown</b></td><td>DD 10% → risk ពាក់កណ្ដាល · DD 15% → ឈប់ ហើយ review</td><td>$200 · $300</td></tr></table>
<p>ហេតុអ្វីត្រូវការពារ drawdown? ព្រោះការខាត ត្រូវការការចំណេញ<b>ធំជាង</b>ដើម្បីត្រឡប់វិញ:</p>
""" + bars([("−10%", 11, GOLD), ("−20%", 25, OR), ("−30%", 43, DN), ("−50%", 100, DN)], unit="%",
           caption="ការចំណេញដែលត្រូវការ ដើម្បីត្រឡប់ទៅដើមទុនវិញ ក្រោយការខាត") + """
<div class='box tip'>💡 XAU.KH ណែនាំ risk <b>0.5–1%</b> ក្នុងមួយ trade ហើយតូចជាងនេះ (0.25–0.5%) សម្រាប់ signal ដែលមានកម្រិតទុកចិត្តទាប ដូចដែលបានសរសេរលើកាតសញ្ញា ក្នុង 🚨 Signals។</div>
"""),
        ("Performance Benchmarks: ស្តង់ដារវាស់លទ្ធផល", """
<p>Benchmark = លេខដែលអ្នក<b>រំពឹង</b>ពីប្រព័ន្ធ (យកពី backtest និង forward test) ដើម្បីប្រៀបធៀបជាមួយលទ្ធផល live។ លេខសំខាន់ៗ:</p>
<table style='break-inside:avoid'><tr><th>Metric</th><th>អត្ថន័យ</th><th>ឧទាហរណ៍</th></tr>
<tr><td><span class='en-term'>Win rate</span></td><td>% trade ឈ្នះ</td><td>45%</td></tr>
<tr><td><span class='en-term'>Avg R</span> / <span class='en-term'>Expectancy</span></td><td>ចំណេញជាមធ្យមក្នុងមួយ trade គិតជា R</td><td>+0.35R</td></tr>
<tr><td><span class='en-term'>Max drawdown</span></td><td>ការធ្លាក់ធំបំផុតពីកំពូល</td><td>−8R</td></tr>
<tr><td><span class='en-term'>Losing streak</span></td><td>ខាតជាប់គ្នាច្រើនបំផុត</td><td>7 ដង</td></tr>
<tr><td>Trade/ខែ</td><td>ភាពញឹកញាប់</td><td>8–12</td></tr></table>
<p>Expectancy = (Win% × avg win) − (Loss% × avg loss)។ ឧ. ឈ្នះ 45% × 2R − ខាត 55% × 1R = 0.90 − 0.55 = <b>+0.35R</b>។
ជាមួយ risk $10 នោះគឺប្រហែល +$3.50 ក្នុងមួយ trade <b>ជាមធ្យម</b>ក្នុងរយៈពេលវែង មិនមែនរាល់ trade ទេ។</p>
""" + equity_band(caption="<b>ឧទាហរណ៍</b>: ខ្សែ live នៅក្នុងតំបន់រំពឹង = ប្រព័ន្ធដំណើរការដូចការសាកល្បង · ធ្លាក់ក្រោមខ្សែក្រហម = ឈប់ ហើយពិនិត្យ") + """
<div class='box warn'>⚠️ កំណត់<b>ជាមុន</b>ថា លេខណាជាសញ្ញាឱ្យឈប់ (ឧ. DD លើស 1.5 ដងនៃ max DD ក្នុង backtest)។ កុំសម្រេចពេលកំពុងខាត ព្រោះពេលនោះអារម្មណ៍ជាអ្នកសម្រេច។</div>
"""),
        ("Rules-based Execution: Trade តាមច្បាប់", """
<p>ច្បាប់ល្អសរសេរជាទម្រង់ <b>"ប្រសិនបើ... នោះ..."</b> ដែលឆ្លើយបាន<b>បាទ</b> ឬ<b>ទេ</b> តែប៉ុណ្ណោះ។ "តម្លៃមើលទៅខ្លាំង" មិនមែនជាច្បាប់ទេ។
"ទៀន 15m បិទលើ 4,070" គឺជាច្បាប់។</p>
""" + flow([("Alert", "តម្លៃដល់ level", OR), ("Checklist", "បាទ/ទេ ទាំងអស់", BL), ("Order", "lot ពី risk · SL+TP", UP), ("Journal", "Screenshot", PU)],
           caption="ដំណើរការ execution ដដែលរាល់ trade: មិនរំលងជំហាន") + """
<div class='box ok'>✅ <b>Checklist មុនចូល (ឧទាហរណ៍)</b><br>
☐ ទិស 4H/1H ច្បាស់ ហើយ trade តាមទិសនោះ<br>
☐ តម្លៃនៅ level ដែលបានរៀបចំក្នុង pre-market (Chapter 39)<br>
☐ ការបញ្ជាក់ដោយទៀនបិទ (មិនមែនទៀនកំពុងរត់)<br>
☐ គ្មាន news high-impact ក្នុង 30 នាទី (📰 News)<br>
☐ R:R ≥ 1.5 · lot ត្រូវនឹង risk ≤ 1%<br>
☐ មិនទាន់ដល់ daily stop</div>
<p>បើមាន ☐ មួយ ឆ្លើយ "ទេ" = <b>គ្មាន trade</b>។ ប្រើ <b>/check</b> ក្នុង group ដើម្បីផ្ទៀងផ្ទាត់ structure មុនចុច។</p>
"""),
        ("Continuous Improvement: កែលម្អជាបន្តបន្ទាប់", """
<p>ប្រព័ន្ធមិនមែនជាថ្មដែលមិនផ្លាស់ប្ដូរទេ។ ទីផ្សារផ្លាស់ប្ដូរ ហើយអ្នកក៏រៀនបន្ថែម។ តែការកែលម្អត្រូវមាន<b>វិធី</b>:</p>
""" + flow([("Journal", "រាល់ trade", PU), ("Review", "ប្រចាំសប្ដាហ៍", BL), ("ប្ដូរ 1 ចំណុច", "តែមួយម្ដង", GOLD), ("Test ឡើងវិញ", "ល្អទាំងពីរផ្នែក?", UP)],
           caption="វដ្តកែលម្អ: ប្ដូរតែមួយចំណុចម្ដង ហើយវាស់មុន និងក្រោយ") + """
<ul><li><b>ប្ដូរតែមួយចំណុចម្ដង</b>: បើប្ដូរ 3 ចំណុចព្រមគ្នា អ្នកមិនដឹងថាមួយណាជួយ</li>
<li><b>Test លើទិន្នន័យពីរផ្នែក</b> (ឧ. 70% ចាស់ / 30% ថ្មី · Chapter 35): ការកែល្អត្រូវល្អលើ<b>ទាំងពីរ</b></li>
<li><b>Sample គ្រប់គ្រាន់</b>: កុំប្ដូរច្បាប់ក្រោយខាត 3 ដង។ ខាត 3–7 ដងជាប់គ្នា ជារឿងធម្មតាសម្រាប់ប្រព័ន្ធល្អ</li>
<li><b>កុំ "curve-fit"</b>: សាក 70 version ហើយយកមួយល្អបំផុត ច្រើនតែជាសំណាង មិនមែន edge ទេ</li></ul>
<div class='box tip'>💡 ក្រុម XAU.KH ធ្វើដូចគ្នានេះ: គំនិតថ្មីនីមួយៗត្រូវបានសាកល្បងលើមាស 2 ឆ្នាំ រួមថ្លៃ ហើយត្រូវល្អលើទាំងពាក់កណ្ដាលចាស់ និងថ្មី។ គំនិតភាគច្រើនត្រូវបាន<b>បដិសេធ</b>។ Live record នៅ 📈 Proof ជាអ្នកសម្រេចចុងក្រោយ។</div>
"""),
        ("Technology និង Data Quality", """
<p>ប្រព័ន្ធល្អអាចបរាជ័យដោយសារបច្ចេកវិទ្យាខ្សោយ។ ពិនិត្យមូលដ្ឋានទាំងនេះ:</p>
<table style='break-inside:avoid'><tr><th>ផ្នែក</th><th>អ្វីដែលត្រូវពិនិត្យ</th></tr>
<tr><td><b>Platform</b></td><td>MT5 · ដាក់ SL/TP ក្នុង order · Alert លើ level · symbol ត្រឹមត្រូវ (XAUUSD ឬ XAUUSDm)</td></tr>
<tr><td><b>Broker data</b></td><td>តម្លៃ CFD ខុសគ្នាបន្តិចតាម broker · spread ពិតម៉ោងនីមួយៗ · ប្រៀបធៀបជាមួយ chart ក្នុង group</td></tr>
<tr><td><b>ម៉ោង</b></td><td>Server time របស់ broker ខុសពីម៉ោងកម្ពុជា (GMT+7) · ទៀន Daily បិទតាម server</td></tr>
<tr><td><b>Data សម្រាប់ backtest</b></td><td>គ្មានចន្លោះបាត់ (gap) · timeframe ត្រឹមត្រូវ · រួមថ្លៃ spread</td></tr>
<tr><td><b>Internet · ឧបករណ៍</b></td><td>Internet បម្រុង (4G) · MT5 លើទូរស័ព្ទ និងកុំព្យូទ័រ · ថ្មពេញ</td></tr>
<tr><td><b>VPS</b></td><td>ចាំបាច់តែពេលប្រើ EA ដែលរត់ 24 ម៉ោង</td></tr></table>
<div class='box warn'>⚠️ "ទិន្នន័យអាក្រក់ = លទ្ធផលអាក្រក់"។ Backtest ដែលគ្មានថ្លៃ spread ឬមានទិន្នន័យបាត់ អាចបង្ហាញ edge ដែល<b>មិនមានពិត</b>។</div>
"""),
        ("ឧទាហរណ៍: ប្រព័ន្ធ XAU.KH", """
<p>ប្រព័ន្ធក្នុង group គឺជាឧទាហរណ៍មួយនៃ playbook ដែលសរសេរជាច្បាប់ ហើយវាស់ជាសាធារណៈ:</p>
<table style='break-inside:avoid'><tr><th>ផ្នែក</th><th>XAU.KH</th></tr>
<tr><td style='width:22%'>Setup</td><td>💎 A+ / ⭐ B+ (4H + 15m) · ⚡ Scalp ក្រោយ 4H breakout · 🎰 Fun Scalp (ស្លាក gamble រាប់ដាច់)</td></tr>
<tr><td>Risk</td><td>0.5–1% · signal កម្រិតទាប 0.25–0.5%</td></tr>
<tr><td>ម៉ោង</td><td>បិទ trade មុនពាក់កណ្ដាលអធ្រាត្រ (ម៉ោងកម្ពុជា) · គ្មាន trade ថ្មី 00:00–06:00</td></tr>
<tr><td>ការវិភាគ</td><td>📊 Analysis: TARGET BUY / TARGET SELL រាល់ session</td></tr>
<tr><td>ការវាស់</td><td>📈 Proof សាធារណៈ · ការសាកល្បងកត់ក្នុង studies/RESULTS.md</td></tr></table>
<div class='box ok'>✅ <b>គំរូ playbook 1 ទំព័រ របស់អ្នក</b><br>
Setup: ________ (1–3) · Timeframe: ____ · ម៉ោង: ____<br>
Risk: ___% · Daily stop: ___R · Weekly stop: ___R · DD stop: ___%<br>
Benchmark: win ___% · avg ___R · max DD ___R · ___ trade/ខែ<br>
Checklist: 1 ____ 2 ____ 3 ____ 4 ____<br>
មិន trade ពេល: ________ · Review: ថ្ងៃ ____ ម៉ោង ____</div>
"""),
    ],
    summary=["Playbook = ច្បាប់សរសេរ: setup · risk · ម៉ោង · benchmark · checklist · review",
             "ជ្រើស setup 1–3 ដែលមាន edge ក្នុងការសាកល្បង ហើយសមនឹងជីវិតរបស់អ្នក",
             "Risk 3 ជាន់: trade (0.5–1%) · ថ្ងៃ/សប្ដាហ៍ · drawdown",
             "Benchmark ពី backtest: win rate · avg R · max DD · កំណត់ចំណុចឈប់ជាមុន",
             "កែលម្អ: ប្ដូរមួយចំណុចម្ដង · test ឡើងវិញ · data និង technology ត្រូវស្អាត"],
    exercise=["សរសេរ playbook 1 ទំព័ររបស់អ្នក តាមគំរូក្នុងផ្នែកទី 8។",
              "គណនា expectancy: ឈ្នះ 40% avg win 2.2R ខាត 60% avg loss 1R។ ជាមួយ risk $15 រំពឹងប៉ុន្មានក្នុង 50 trade?",
              "ពី journal របស់អ្នក (Chapter 37) រក win rate, avg R និង losing streak វែងបំផុតក្នុង 30 trade ចុងក្រោយ ហើយប្រៀបធៀបជាមួយ benchmark។",
              "ពិនិត្យ MT5: server time របស់ broker ខុសពីម៉ោងកម្ពុជាប៉ុន្មានម៉ោង? កត់ spread XAUUSD ពេល London និង New York។"],
)
