from academy_pdf import flow, bars

UP, DN, BL, OR, GR, GOLD, PU = "#34C759", "#FF3B30", "#0A84FF", "#FF9500", "#8E8E93", "#E0A100", "#AF52DE"


def _wrap(svg, caption):
    return '<div class="fig">' + svg + (f'<div class="cap">{caption}</div>' if caption else "") + "</div>"


def plan_svg(path, levels, lo, hi, zone=None, w=420, h=210, caption=""):
    """A trade-plan picture: price path on the left, level lines across with labels in a right margin.
    path = [prices]; levels = [(price, text, colour, dashed)]; zone = (lo, hi, text, colour)."""
    top, bot = 14, h - 14
    Y = lambda p: bot - (p - lo) / (hi - lo) * (bot - top)
    n = len(path)
    X = lambda i: 20 + i * (w - 175) / (n - 1)
    out = [f'<svg viewBox="0 0 {w} {h}" class="dia">']
    if zone:
        z0, z1, zt, zc = zone
        out.append(f'<rect x="14" y="{Y(z1):.1f}" width="{w - 28}" height="{Y(z0) - Y(z1):.1f}" fill="{zc}" fill-opacity=".13"/>')
        out.append(f'<text x="18" y="{Y(z0) + 16:.1f}" fill="{zc}" class="st">{zt}</text>')
    for p, t, col, dash in levels:
        out.append(f'<line x1="14" x2="{w - 14}" y1="{Y(p):.1f}" y2="{Y(p):.1f}" stroke="{col}" stroke-width="1.5"'
                   + (' stroke-dasharray="5 4"' if dash else "") + "/>")
        out.append(f'<text x="{w - 16}" y="{Y(p) - 4:.1f}" text-anchor="end" fill="{col}" class="lt">{t}</text>')
    d = " ".join(f"{'M' if i == 0 else 'L'}{X(i):.1f},{Y(p):.1f}" for i, p in enumerate(path))
    out.append(f'<path d="{d}" fill="none" stroke="#1C1C1E" stroke-width="2.4" stroke-linejoin="round"/>')
    out.append("</svg>")
    return _wrap("".join(out), caption)


CH = dict(
    ch=43, part="PART 11 · Final Practical Examinations",
    title_km="ការប្រឡងទី 2: ការរៀបចំផែនការ Trade", title_en="Exam 2 · Trade Planning: Scenarios · Entry · Stop Loss & Lot Size · Targets · Invalidation",
    intro="""ក្នុង Chapter 42 អ្នកបាន<b>អាន</b> chart។ ឥឡូវនេះអ្នកត្រូវប្រែការអាននោះទៅជា<b>ផែនការ trade</b> ដែលអាចអនុវត្តបាន។
ផែនការល្អឆ្លើយសំណួរ 5 មុនពេលចុចប៊ូតុង: <b>ទិសណា? ចូលពេលណា? SL នៅណា ហើយ lot ប៉ុន្មាន? TP នៅណា? ពេលណាដឹងថាខុស?</b>
ការប្រឡងនេះប្រើ chart ពិតដដែល (មាស 15m ថ្ងៃទី 4 ធ្នូ 2026) និងគណនី <b>$1,000 · risk 1%</b>។
ចម្លើយត្រឹមត្រូវមួយចំនួនគឺ <b>"មិន trade"</b>។ នោះក៏ជាផែនការដ៏ល្អមួយដែរ។""",
    sections=[
        ("របៀបប្រឡង និងលក្ខខណ្ឌ", """
<table style='break-inside:avoid'><tr><th>លក្ខខណ្ឌ</th><th>តម្លៃ</th></tr>
<tr><td>គណនី</td><td>$1,000 (MT5 · XAUUSD)</td></tr>
<tr><td>Risk ក្នុងមួយ trade</td><td>1% = <b>$10</b> (setup ប្រឆាំងទិស ឬកម្រិតទាប: 0.5% = $5)</td></tr>
<tr><td>ការគណនា</td><td>0.01 lot = 1 oz · $1 move = $1 · $1 = 10 pips</td></tr>
<tr><td>R:R អប្បបរមា</td><td>1.5 (TP1)</td></tr>
<tr><td>ម៉ោង</td><td>គ្មាន trade ថ្មី 00:00–06:00 ម៉ោងកម្ពុជា (ច្បាប់ XAU.KH)</td></tr></table>
""" + flow([("Scenario", "BUY និង SELL", BL), ("Entry", "លក្ខខណ្ឌច្បាស់", PU), ("SL + Lot", "Structure · $10", DN),
            ("Target", "TP1 · TP2 · RR", UP), ("Invalidation", "ពេលណាខុស", OR), ("សម្រេច", "Trade ឬរំលង", GOLD)],
           caption="កិច្ចការ 5 + ការសម្រេចចិត្ត · កិច្ចការនីមួយៗ 20 ពិន្ទុ") + """
<div class='box tip'>💡 សរសេរផែនការនៅលើក្រដាស ឬ notes មុនបើកចម្លើយគំរូនៅផ្នែកទី 7–8។</div>
"""),
        ("Chart និងបរិបទ (Context)", """
<p>នេះជារូបដដែលពី Chapter 42។ សង្ខេបការអាន: ទិស intraday <b>ឡើង</b> (sweep SSL 3,654 → CHOCH → BOS ជាមួយ volume ធំ),
តម្លៃ 3,815.7 នៅ <b>premium</b> ជ្រៅ និងលើ value area, BSL ស្ទើរត្រូវយកអស់, Day Meter 140%។</p>
{img:chart}
<div class='cap'>XAU.KH 15m analysis · 4 Dec 2026 · បន្ទាត់ BUY close &gt; 3,819.30 និង SELL close &lt; 3,803.20 ពីបូត</div>
<div class='box warn'>⚠️ <b>បរិបទពេលវេលា</b>: រូបនេះបិទនៅចុងថ្ងៃសុក្រ។ ទីផ្សារបិទនៅចុងសប្ដាហ៍ ដូច្នេះផែនការនេះគឺសម្រាប់<b>ថ្ងៃច័ន្ទ</b>។
តម្លៃថ្ងៃច័ន្ទអាចបើកលោត (<span class='en-term'>weekend gap</span>)។ ផែនការត្រូវពិនិត្យឡើងវិញពេលទីផ្សារបើក ហើយបើតម្លៃបើកហួសតំបន់ entry ផែនការត្រូវបោះបង់។</div>
"""),
        ("កិច្ចការ 1 · Bullish និង Bearish Scenarios (20 ពិន្ទុ)", """
<p>សរសេរ scenario <b>ពីរ</b>ជានិច្ច សូម្បីតែពេលទិសហាក់ច្បាស់។ វាការពារអ្នកពី<b>ការលង់ស្នេហ៍</b>នឹងគំនិតតែមួយ។ ប្រើទម្រង់ <b>"ប្រសិនបើ... នោះ..."</b>:</p>
<div class='box ok'>✅ <b>គំរូ scenario</b><br>
<b>BUY</b>: ប្រសិនបើតម្លៃ ______ ហើយទៀន ___ បិទ ______ នោះខ្ញុំទិញនៅ ______ គោលដៅ ______<br>
<b>SELL</b>: ប្រសិនបើតម្លៃ ______ ហើយទៀន ___ បិទ ______ នោះខ្ញុំលក់នៅ ______ គោលដៅ ______<br>
<b>គ្មាន trade</b>: ប្រសិនបើ ______</div>
<ol><li><b>(6)</b> Scenario BUY ចម្បងរបស់អ្នកជាអ្វី? ជា <span class='en-term'>breakout</span> ឬ <span class='en-term'>pullback</span>?</li>
<li><b>(6)</b> Scenario SELL ជាអ្វី? វាស្របទិស ឬប្រឆាំងទិស HTF?</li>
<li><b>(4)</b> Scenario មួយណាជា "ចម្បង" ហើយមួយណាជា "បម្រុង"? ហេតុអ្វី?</li>
<li><b>(4)</b> លក្ខខណ្ឌអ្វីដែលធ្វើឱ្យអ្នក<b>មិន trade</b> ទាំងពីរ?</li></ol>
"""),
        ("កិច្ចការ 2 · Entry Conditions (20 ពិន្ទុ)", """
<p>Entry condition ល្អមាន 3 ផ្នែក: <b>កន្លែង</b> (តំបន់) + <b>ការបញ្ជាក់</b> (ទៀនអ្វី timeframe អ្វី បិទឆ្លងអ្វី) + <b>តម្រង</b> (ម៉ោង news risk)។</p>
""" + flow([("កន្លែង", "OB · FVG · level", BL), ("ការបញ្ជាក់", "5m CHOCH · 15m close", PU), ("តម្រង", "News · ម៉ោង · RR", OR), ("Order", "Lot · SL · TP", UP)],
           caption="Entry = តំបន់ + ការបញ្ជាក់ + តម្រង: ខ្វះមួយ = គ្មាន trade") + """
<table style='break-inside:avoid'><tr><th>❌ មិនច្បាស់</th><th>✅ ច្បាស់</th></tr>
<tr><td>"ទិញនៅពេលវាចុះមកវិញ"</td><td>"តម្លៃចូលតំបន់ 3,775–3,790 ហើយ 5m បង្កើត CHOCH ឡើង → ទិញនៅទៀនបិទ"</td></tr>
<tr><td>"លក់បើវាធ្លាក់ខ្លាំង"</td><td>"ទៀន 15m បិទក្រោម 3,803.20 → លក់"</td></tr>
<tr><td>"ចូលពេលមើលទៅល្អ"</td><td>"មិនចូល 30 នាទីមុន/ក្រោយ news high-impact (📰 News)"</td></tr></table>
<ol><li><b>(10)</b> សរសេរ entry condition ពេញលេញ (កន្លែង + ការបញ្ជាក់ + តម្រង) សម្រាប់ scenario BUY របស់អ្នក។</li>
<li><b>(10)</b> សរសេរ entry condition ពេញលេញ សម្រាប់ scenario SELL។</li></ol>
"""),
        ("កិច្ចការ 3 · Stop Loss និង Position Size (20 ពិន្ទុ)", """
<p>SL ត្រូវនៅកន្លែងដែល<b>គំនិតខុស</b> (structure) មិនមែនកន្លែងដែល "ខាតប៉ុណ្ណឹងខ្ញុំទ្រាំបាន" ទេ (Chapter 30)។ បន្ទាប់មកទើបគណនា lot ពី risk:</p>
<div class='box tip'>💡 <b>Lot = Risk $ ÷ (ចម្ងាយ SL $ × 100)</b><br>
ឧ. $10 ÷ ($10 × 100) = <b>0.01 lot</b> · ចម្ងាយ $10 = 100 pips · បើ lot ចេញតិចជាង 0.01 = គណនីតូចពេកសម្រាប់ SL នេះ។</div>
<table style='break-inside:avoid'><tr><th>គណនី · risk 1%</th><th>SL $5</th><th>SL $10</th><th>SL $20</th></tr>
<tr><td>$1,000 · $10</td><td>0.02</td><td>0.01</td><td>0.005 ❌</td></tr>
<tr><td>$2,000 · $20</td><td>0.04</td><td>0.02</td><td>0.01</td></tr>
<tr><td>$5,000 · $50</td><td>0.10</td><td>0.05</td><td>0.02 *</td></tr></table>
<p style='font-size:9pt;color:#6E6E73'>❌ = តិចជាង lot អប្បបរមា (0.01) → រំលង ឬរក entry ដែល SL តូចជាង · * 0.025 បង្គត់<b>ចុះ</b>ជា 0.02 (កុំបង្គត់ឡើង)</p>
<ol><li><b>(10)</b> សម្រាប់ scenario BUY: SL នៅណា? ចម្ងាយប៉ុន្មាន $ និង pips? Lot ប៉ុន្មាន?</li>
<li><b>(10)</b> សម្រាប់ scenario SELL (risk 0.5% = $5 ព្រោះប្រឆាំងទិស): SL នៅណា? Lot ប៉ុន្មាន? គណនី $1,000 អាច trade វាបានទេ?</li></ol>
<div class='box warn'>⚠️ កុំពង្រីក lot ដើម្បីឱ្យ "ចំណេញគួរឱ្យចាប់អារម្មណ៍"។ កុំបង្រួម SL ឱ្យតូចពេកដើម្បីឱ្យ lot ធំ។ SL ដែលតូចជាង noise ធម្មតារបស់មាស នឹងត្រូវប៉ះញឹកញាប់។</div>
"""),
        ("កិច្ចការ 4–5 · Targets និង Invalidation (40 ពិន្ទុ)", """
<p><b>Target</b> ត្រូវនៅ liquidity ឬ level ដែលមានហេតុផល (BSL/SSL · OB · FVG · POC · prev day high/low) មិនមែនលេខមូល ឬ "ចំណេញ $50" ទេ។
<b>R:R</b> = ចម្ងាយ TP ÷ ចម្ងាយ SL។</p>
<ol><li><b>(10)</b> TP1 និង TP2 នៃ scenario BUY នៅណា? RR ប៉ុន្មាន?</li>
<li><b>(10)</b> TP1 និង TP2 នៃ scenario SELL នៅណា? RR ប៉ុន្មាន?</li></ol>
<p><span class='en-term'>Invalidation</span> = ព្រឹត្តិការណ៍ដែលប្រាប់ថា<b>គំនិតខុស</b> សូម្បីតែមុនពេល SL ត្រូវប៉ះ ឬមុនពេលចូល។ ឧ. "15m បិទក្រោមតំបន់" ឬ "ថ្ងៃច័ន្ទបើក gap ហួសតំបន់"។</p>
<ol start="3"><li><b>(10)</b> អ្វីធ្វើឱ្យ scenario BUY ខុស (ទាំងមុនចូល និងក្រោយចូល)?</li>
<li><b>(10)</b> អ្វីធ្វើឱ្យ scenario SELL ខុស?</li></ol>
<div class='box tip'>💡 ក្នុង 🚨 Signals កាតសញ្ញានីមួយៗមាន Entry · SL · TP · RR · risk % រួចជាស្រេច។ វាជាផែនការ trade ពេញលេញមួយ: ប្រើវាជាគំរូ ហើយប្រៀបធៀបលទ្ធផលនៅ 📈 Proof។</div>
"""),
        ("ចម្លើយគំរូ · Scenario BUY", """
<p><b>BUY A · Breakout</b> (បន្ទាត់បូត: 15m បិទលើ 3,819.30 → 3,829):</p>
<ul><li>Entry ≈ 3,819.5 · SL នៅក្រោមទៀន breakout / HL 15m ≈ 3,803 → ចម្ងាយ <b>$16.5</b> (165 pips)</li>
<li>TP 3,829 → +$9.5 → RR ≈ <b>0.6</b> ❌ (តិចជាង 1.5)</li>
<li>Lot = $10 ÷ ($16.5 × 100) ≈ 0.006 → តិចជាង 0.01 ❌ (0.01 lot = ខាត $16.5 = 1.65%)</li>
<li>បូក: premium ជ្រៅ · Day Meter 140% · volume ថយនៅកំពូល → <b>សេចក្ដីសម្រេច: រំលង</b></li></ul>
<p style='break-after:avoid'><b>BUY B · Pullback (scenario ចម្បង)</b>:</p>
""" + plan_svg([3815.7, 3806, 3810, 3792, 3797, 3784, 3790, 3786, 3797, 3793, 3806, 3802, 3819],
               [(3819, "TP2 3,819 (+3.3R)", UP, True), (3805, "TP1 3,805 (+1.9R)", UP, True), (3786, "Entry 3,786", BL, False),
                (3776, "SL 3,776 (−$10)", DN, True)], 3768, 3824, zone=(3775, 3790, "OB + 15m FVG 3,775–3,790", GOLD),
               caption="ឧទាហរណ៍ផែនការ BUY B: រង់ចាំ pullback ចូលតំបន់ ការបញ្ជាក់ 5m ហើយទើបចូល") + """
<table style='break-inside:avoid'><tr><th style='width:28%'>ផ្នែក</th><th>ចម្លើយ</th></tr>
<tr><td>Entry</td><td>តម្លៃចូល 3,775–3,790 · 5m CHOCH ឡើង · ទិញនៅទៀនបិទ ≈ 3,786</td></tr>
<tr><td>SL</td><td>3,776 ក្រោមតំបន់ និង FVG · ចម្ងាយ $10 = 100 pips</td></tr>
<tr><td>Lot</td><td>$10 ÷ ($10 × 100) = <b>0.01</b> · risk $10 = 1%</td></tr>
<tr><td>TP1 · TP2</td><td>3,805 (+$19 = 1.9R) · 3,819 BSL (+$33 = 3.3R)</td></tr>
<tr><td>Invalidation</td><td>15m បិទក្រោម 3,775 · ឬថ្ងៃច័ន្ទបើកក្រោម 3,775 / លើ 3,819 (ផែនការបោះបង់) · ចូល LVN 3,710–3,745 អាចរត់ទៅ POC 3,696</td></tr></table>
<div class='box tip'>💡 គ្រប់គ្រង trade: ពេលដល់ TP1 អាចបិទពាក់កណ្ដាល ហើយរំកិល SL មក entry (Chapter 30)។ 0.01 lot មិនអាចបំបែកបាន ដូច្នេះជាមួយ $1,000 ជ្រើស TP តែមួយជាមុន។</div>
"""),
        ("ចម្លើយគំរូ · Scenario SELL", """
<p>SELL ប្រឆាំងទិស HTF (4H ដល់ 5m ↑) → setup <b>កម្រិតទាប</b> → risk 0.5% = <b>$5</b>។</p>
<p><b>SELL A · បន្ទាត់បូត</b> (15m បិទក្រោម 3,803.20 → 3,779): Entry ≈ 3,803 · SL លើ HH ≈ 3,821 ($18) · TP 3,779 (+$24) → RR ≈ <b>1.3</b> ❌</p>
<p style='break-after:avoid'><b>SELL B · Sweep BSL</b> (ល្អជាង):</p>
""" + plan_svg([3815.7, 3810, 3817, 3812, 3823, 3814, 3816, 3812, 3804, 3808, 3796, 3799, 3790],
               [(3824, "SL 3,824 (−$12)", DN, True), (3812, "Entry 3,812", BL, False), (3791, "TP1 3,791 (+1.75R)", UP, True),
                (3780, "TP2 3,780 (+2.7R)", UP, True)], 3774, 3830,
               caption="SELL B: តម្លៃ sweep លើ 3,819 ហើយ 15m បិទត្រឡប់ក្រោម + 5m CHOCH ចុះ") + """
<table style='break-inside:avoid'><tr><th style='width:28%'>ផ្នែក</th><th>ចម្លើយ</th></tr>
<tr><td>Entry</td><td>Wick លើ 3,819.3 (sweep BSL) · 15m បិទត្រឡប់ក្រោម 3,815 · 5m CHOCH ចុះ → លក់ ≈ 3,812</td></tr>
<tr><td>SL</td><td>3,824 លើ wick sweep · $12 = 120 pips</td></tr>
<tr><td>Lot</td><td>$5 ÷ ($12 × 100) ≈ 0.004 → <b>តិចជាង 0.01 ❌</b> · គណនី $3,000+ ទើបអាច (0.5% = $15 → 0.01)</td></tr>
<tr><td>TP1 · TP2</td><td>3,791 OB / prev day high (+$21 = 1.75R) · 3,780 ELQ sell-side (+$32 = 2.7R)</td></tr>
<tr><td>Invalidation</td><td>15m បិទលើ 3,824 · ឬ 4H បិទលើ 3,803.60 ហើយបន្តឡើង (ទិសធំបញ្ជាក់)</td></tr></table>
<div class='box ok'>✅ <b>សេចក្ដីសម្រេចគំរូ (គណនី $1,000)</b>: ចម្បង = <b>BUY B</b> (pullback ចូល 3,775–3,790)។ BUY A និង SELL A = រំលង (RR ទាប)។
SELL B = មើលតែប៉ុណ្ណោះ (lot តូចពេកសម្រាប់គណនីនេះ)។ បើគ្មានការបញ្ជាក់ = <b>គ្មាន trade</b>។</div>
"""),
        ("ប្រៀបធៀប R:R និងការដាក់ពិន្ទុ", """
""" + bars([("BUY A", 0.6, DN), ("BUY B TP1", 1.9, UP), ("BUY B TP2", 3.3, UP), ("SELL A", 1.3, DN), ("SELL B TP1", 1.75, OR)], unit="R",
           caption="R:R នៃផែនការទាំងអស់ · ក្រហម = តិចជាង 1.5 (រំលង) · ទឹកក្រូច = RR ល្អ តែប្រឆាំងទិស និង lot មិនសម") + """
<table style='break-inside:avoid'><tr><th>ពិន្ទុ</th><th>ទទួលបាននៅពេល...</th></tr>
<tr><td>ពិន្ទុពេញ</td><td>Level ក្នុង ±$5 នៃចម្លើយគំរូ · lot គណនាត្រូវ · មានហេតុផល structure/liquidity</td></tr>
<tr><td>ពាក់កណ្ដាល</td><td>គំនិតត្រូវ តែគ្មានលេខច្បាស់ ឬ lot បង្គត់ឡើង</td></tr>
<tr><td>សូន្យ</td><td>គ្មាន SL · គ្មាន invalidation · risk លើស 1%</td></tr></table>
<p>ផែនការផ្សេងពីចម្លើយគំរូក៏អាចទទួលពិន្ទុពេញដែរ បើវាមានតំបន់ ការបញ្ជាក់ SL structure lot ត្រឹមត្រូវ RR ≥ 1.5 និង invalidation ច្បាស់។</p>
"""),
        ("Trade Plan Card និងកំហុសញឹកញាប់", """
<div class='box ok'>✅ <b>Trade Plan Card (ចម្លងប្រើរាល់ថ្ងៃ)</b><br>
កាលបរិច្ឆេទ ____ · Session ____ · ទិស HTF ____ · Premium/Discount ____<br>
<b>Scenario</b>: BUY / SELL · ចម្បង / បម្រុង<br>
<b>Entry</b>: តំបន់ ______ · ការបញ្ជាក់ ______ · តម្រង ______<br>
<b>SL</b> ______ ($___ = ___ pips) · <b>Lot</b> = $___ ÷ (___ × 100) = ____<br>
<b>TP1</b> ____ (___R) · <b>TP2</b> ____ (___R)<br>
<b>Invalidation</b>: ______ · <b>គ្មាន trade ប្រសិនបើ</b>: ______</div>
<ul><li>❌ សរសេរតែ scenario មួយ ហើយមិនឃើញសញ្ញាផ្ទុយ</li>
<li>❌ ដាក់ SL តាម "លុយដែលទ្រាំបាន" មិនមែនតាម structure</li>
<li>❌ បង្គត់ lot <b>ឡើង</b> (0.006 → 0.01) ហើយ risk លើស 1% ដោយមិនដឹង</li>
<li>❌ ទទួល RR 0.6 ព្រោះ "ទិសច្បាស់ហើយ"</li>
<li>❌ ភ្លេច weekend gap និង news ក្នុងផែនការ</li></ul>
<div class='box tip'>💡 រាល់ session ប្រៀបធៀបផែនការរបស់អ្នកជាមួយ <b>TARGET BUY / TARGET SELL</b> ក្នុង 📊 Analysis។ ខុសគ្នាមិនមែនមានន័យថាអ្នកខុសទេ តែត្រូវពន្យល់បានថាហេតុអ្វី។</div>
"""),
    ],
    summary=["សរសេរ scenario BUY និង SELL ជានិច្ច ជាទម្រង់ 'ប្រសិនបើ... នោះ...'",
             "Entry = តំបន់ + ការបញ្ជាក់ដោយទៀនបិទ + តម្រង (news · ម៉ោង · RR)",
             "SL នៅ structure ហើយ Lot = Risk $ ÷ (SL $ × 100) · បង្គត់ចុះ មិនមែនឡើង",
             "TP នៅ liquidity ឬ level ពិត · RR ≥ 1.5 · តិចជាងនេះ = រំលង",
             "Invalidation និង 'គ្មាន trade' ជាផ្នែកមួយនៃផែនការ មិនមែនការបរាជ័យ"],
    exercise=["គណនា lot: គណនី $1,500 risk 1% SL $12។ ចុះ SL $25 វិញ?",
              "វាយ <b>/check</b> ក្នុង group ហើយបំពេញ Trade Plan Card ពេញលេញសម្រាប់ chart ថ្ងៃនេះ (BUY និង SELL)។",
              "រក signal មួយក្នុង 🚨 Signals ហើយពិនិត្យ: SL នៅ structure ទេ? RR ប៉ុន្មាន? Lot សម្រាប់គណនីរបស់អ្នកប៉ុន្មាន?",
              "Demo trade ផែនការមួយលើ MT5 តាម card ពិតប្រាកដ ហើយកត់លទ្ធផលក្នុង journal (Chapter 37)។"],
)
