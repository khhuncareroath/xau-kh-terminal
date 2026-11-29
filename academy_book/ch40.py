from academy_pdf import zigzag, flow, bars

UP, DN, BL, OR, GR, GOLD, PU = "#34C759", "#FF3B30", "#0A84FF", "#FF9500", "#8E8E93", "#E0A100", "#AF52DE"


def _wrap(svg, caption):
    return '<div class="fig">' + svg + (f'<div class="cap">{caption}</div>' if caption else "") + "</div>"


def bid_ask(w=420, h=218, caption=""):
    """A small order ladder: sellers (Ask) above, buyers (Bid) below, the spread in the middle."""
    asks = [("4,051.20", 18), ("4,051.10", 34), ("4,051.00", 52), ("4,050.90", 26)]
    bids = [("4,050.60", 30), ("4,050.50", 58), ("4,050.40", 22), ("4,050.30", 40)]
    out = [f'<svg viewBox="0 0 {w} {h}" class="dia">',
           f'<text x="20" y="20" fill="{DN}" class="lt">Ask · អ្នកលក់រង់ចាំ</text>']
    y = 28
    for px, q in asks:
        out.append(f'<text x="20" y="{y + 11}" fill="#1C1C1E" class="lt">{px}</text>')
        out.append(f'<rect x="90" y="{y}" width="{q * 2.2:.0f}" height="14" rx="3" fill="{DN}" fill-opacity=".35"/>')
        y += 17
    out.append(f'<rect x="16" y="{y + 1}" width="{w - 32}" height="24" rx="6" fill="{GOLD}" fill-opacity=".14" stroke="{GOLD}"/>')
    out.append(f'<text x="{w / 2}" y="{y + 17}" text-anchor="middle" fill="#1C1C1E" class="st">Spread = 4,050.90 − 4,050.60 = $0.30 = 3 pips</text>')
    y += 30
    for px, q in bids:
        out.append(f'<text x="20" y="{y + 11}" fill="#1C1C1E" class="lt">{px}</text>')
        out.append(f'<rect x="90" y="{y}" width="{q * 2.2:.0f}" height="14" rx="3" fill="{UP}" fill-opacity=".35"/>')
        y += 17
    out.append(f'<text x="20" y="{y + 12}" fill="{UP}" class="lt">Bid · អ្នកទិញរង់ចាំ</text>')
    out.append(f'<text x="{w - 20}" y="60" text-anchor="end" fill="{DN}" class="st">Buy ចូលនៅ Ask (ខាងលើ)</text>')
    out.append(f'<text x="{w - 20}" y="{h - 50}" text-anchor="end" fill="{UP}" class="st">Sell ចូលនៅ Bid (ខាងក្រោម)</text>')
    out.append("</svg>")
    return _wrap("".join(out), caption)


def spread_spike(w=420, h=170, caption=""):
    """Spread over time: normal, then widening around a news release, then normal again."""
    vals = [3, 3, 3, 4, 3, 3, 9, 22, 15, 7, 4, 3, 3]
    n = len(vals)
    X = lambda i: 30 + i * (w - 50) / (n - 1)
    Y = lambda v: h - 26 - v * (h - 56) / 24
    path = " ".join(f"{'M' if i == 0 else 'L'}{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(vals))
    out = [f'<svg viewBox="0 0 {w} {h}" class="dia">',
           f'<rect x="{X(6) - 6:.1f}" y="14" width="{X(9) - X(6) + 12:.1f}" height="{h - 40}" fill="{DN}" fill-opacity=".07"/>',
           f'<text x="{(X(6) + X(9)) / 2:.1f}" y="26" text-anchor="middle" fill="{DN}" class="st">📰 19:30 News</text>',
           f'<line x1="30" x2="{w - 20}" y1="{Y(3):.1f}" y2="{Y(3):.1f}" stroke="{UP}" stroke-dasharray="5 4"/>',
           f'<text x="32" y="{Y(3) - 5:.1f}" fill="{UP}" class="lt">ធម្មតា ~3 pips</text>',
           f'<path d="{path}" fill="none" stroke="{OR}" stroke-width="2.4" stroke-linejoin="round"/>',
           f'<circle cx="{X(7):.1f}" cy="{Y(22):.1f}" r="3.5" fill="{DN}"/>',
           f'<text x="{X(7) + 8:.1f}" y="{Y(22) + 4:.1f}" fill="{DN}" class="lt">22 pips ($2.20)</text>',
           f'<text x="30" y="{h - 8}" fill="{GR}" class="st">ពេលវេលា →</text>',
           "</svg>"]
    return _wrap("".join(out), caption)


CH = dict(
    ch=40, part="PART 10 · Professional Trading Development",
    title_km="Scalping មាសកម្រិតខ្ពស់", title_en="Advanced Gold Scalping: Microstructure · Fast Markets · LTF Execution · Costs · Risk Controls",
    intro="""<span class='en-term'>Scalping</span> មើលទៅងាយ: ចូល ចេញ ចំណេញតិចៗ ច្រើនដង។ ការពិតវាជារបៀប trade ដែល<b>ពិបាកបំផុត</b>មួយ។
SL តូច មានន័យថា <b>noise</b> ធម្មតារបស់មាស និង<b>ថ្លៃ spread</b> មានឥទ្ធិពលធំលើលទ្ធផល។ ការសម្រេចចិត្តត្រូវធ្វើក្នុងប៉ុន្មានវិនាទី។
ជំពូកនេះពន្យល់ពីរបៀបដែលតម្លៃពិតជាផ្លាស់ទីលើ timeframe តូច (microstructure) ថ្លៃពិតនៃ scalp មួយ ពេលណា scalping អាចមានហេតុផល
និងពេលណាដែលអ្នកគួរ<b>មិន scalp</b>។ វាផ្អែកលើ entry (Chapter 29), SL/TP (Chapter 30), sessions និង news (Chapter 31) និង risk (Chapter 32–33)។""",
    sections=[
        ("Scalping Foundations: Scalping ជាអ្វី?", """
<p><span class='en-term'>Scalping</span> = trade លើ timeframe តូច (M1–M5) កាន់ពីប៉ុន្មាននាទី ទៅមួយ ឬពីរម៉ោង ជាមួយ SL តូច និង TP តូច។
គោលដៅមិនមែនចាប់ចលនាធំទាំងមូលទេ គឺយក<b>ផ្នែកតូចមួយ</b>ដែលច្បាស់បំផុតនៃចលនានោះ។</p>
<table style='break-inside:avoid'><tr><th>Style</th><th>Timeframe</th><th>កាន់</th><th>SL មាស (ឧទាហរណ៍)</th></tr>
<tr><td><b>Scalp</b></td><td>M1 · M5</td><td>នាទី – 2 ម៉ោង</td><td>$3–$8 (30–80 pips)</td></tr>
<tr><td><b>Day trade</b></td><td>M15 · H1</td><td>ម៉ោង · បិទក្នុងថ្ងៃ</td><td>$8–$20</td></tr>
<tr><td><b>Swing</b></td><td>H4 · D1</td><td>ថ្ងៃ – សប្ដាហ៍</td><td>$20–$60+</td></tr></table>
<p>គណិតវិទ្យាដដែលនៅតែប្រើ: SL $5 = 50 pips · ជាមួយ 0.01 lot ខាត $5 · ជាមួយ 0.10 lot ខាត $50។
SL តូចអនុញ្ញាតឱ្យប្រើ lot ធំជាង ប៉ុន្តែ <b>risk ជាលុយ</b> ត្រូវនៅដដែល (0.5–1% នៃគណនី)។</p>
<div class='box warn'>⚠️ SL តូច <b>មិន</b>មានន័យថា risk តូចទេ។ អ្នកចាប់ផ្ដើមច្រើនឃើញ SL $3 ហើយបើក lot ធំពេក។ គណនា lot ពី risk ជាលុយ <b>ជានិច្ច</b> (Chapter 32)។</div>
"""),
        ("Microstructure: តម្លៃផ្លាស់ទីយ៉ាងដូចម្ដេច", """
<p>លើ M1 តម្លៃមិនផ្លាស់ទីជាខ្សែរលោងទេ។ វាលោតពី <span class='en-term'>tick</span> មួយទៅ tick មួយ នៅពេលដែល order ទិញ ឬលក់
"ស៊ី" អ្នកដែលកំពុងរង់ចាំ។ នេះហៅថា <span class='en-term'>market microstructure</span>។</p>
""" + bid_ask(caption="<b>ឧទាហរណ៍</b> order ladder: Bid (អ្នកទិញ) និង Ask (អ្នកលក់) · ចន្លោះរវាងពួកវា = spread") + """
<ul><li><span class='en-term'>Bid</span> = តម្លៃដែលអ្នក<b>លក់</b>បាន · <span class='en-term'>Ask</span> = តម្លៃដែលអ្នក<b>ទិញ</b>បាន</li>
<li>Buy ចាប់ផ្ដើមខាត spread ភ្លាម ព្រោះចូលនៅ Ask តែត្រូវបិទនៅ Bid</li>
<li>បើ order ទិញធំមកដល់ ហើយ Ask នៅ level នោះមានតិច តម្លៃ<b>លោត</b>ទៅ level បន្ទាប់ = ចលនាលឿន</li>
<li>Level ដែលមាន order ច្រើន (round number ឧ. 4,050 · 4,100, PDH/PDL) ច្រើនតែធ្វើឱ្យតម្លៃ<b>យឺត</b> ឬ<b>បង្វិល</b> (Chapter 22–25)</li></ul>
<div class='box tip'>💡 Broker CFD (MT5) បង្ហាញតម្លៃរបស់ broker ផ្ទាល់ មិនមែន order book ទាំងមូលរបស់ទីផ្សារមាសទេ។ ប្រើគំនិតនេះដើម្បី<b>យល់</b>ពីមូលហេតុ ដែលតម្លៃលោត មិនមែនដើម្បីរាប់ order ពិតទេ។</div>
"""),
        ("Fast Market Conditions: ទីផ្សាររត់លឿន", """
<p>ពេលខ្លះមាសរត់ $10–$20 ក្នុងប៉ុន្មាននាទី: ពេល news high-impact (CPI, NFP, FOMC), ពេលបើក London ឬ New York
ឬពេលមានព័ត៌មានភូមិសាស្ត្រនយោបាយភ្លាមៗ។ ក្នុងពេលបែបនេះ 3 រឿងផ្លាស់ប្ដូរ:</p>
""" + zigzag([50, 52, 48, 51, 49, 50, 88, 70, 95, 60, 72], {5: ("19:30", OR), 6: ("Spike", UP), 9: ("ត្រឡប់", DN)},
             caption="News spike: តម្លៃលោតឡើង ចុះ ឡើងវិញ ក្នុងប៉ុន្មាននាទី · SL តូចត្រូវប៉ះទាំងសងខាង") + """
<ul><li><b>Spread ធំ</b>: ពី 3 pips អាចទៅ 15–30 pips មួយភ្លែត</li>
<li><b>Slippage</b>: order ត្រូវ fill នៅតម្លៃអាក្រក់ជាងអ្វីដែលអ្នកឃើញ</li>
<li><b>ទិសមិនច្បាស់</b>: ទៀនទីមួយច្រើនតែត្រឡប់ (whipsaw) មុនទិសពិតបង្ហាញ</li></ul>
""" + spread_spike(caption="<b>ឧទាហរណ៍</b> spread ជុំវិញ news: ធម្មតា ~3 pips → ឡើងដល់ 22 pips → ត្រឡប់ធម្មតាវិញ") + """
<div class='box warn'>⚠️ Scalp SL $3 ពេល spread $2.20 = SL ស្ទើរតែត្រូវប៉ះ<b>ដោយ spread តែម្ដង</b>។ ពិនិត្យ 📰 News ក្នុង group ហើយឈប់ scalp យ៉ាងតិច 15–30 នាទីមុន និងក្រោយ news ធំ។</div>
"""),
        ("Lower-Timeframe Execution: ចូលលើ Timeframe តូច", """
<p>Scalp ល្អ<b>មិនចាប់ផ្ដើម</b>លើ M1 ទេ។ វាចាប់ផ្ដើមពីរូបធំ ហើយប្រើ timeframe តូចតែសម្រាប់<b>ពេលចូល</b>:</p>
""" + flow([("4H · 1H", "ទិស · trend", PU), ("15m", "តំបន់ · FVG · OB", GOLD), ("5m", "ការបញ្ជាក់", BL), ("M1 · Entry", "SL ក្រោយ swing", UP)],
           caption="Top-down: timeframe ធំជ្រើសទិស · timeframe តូចជ្រើសពេល") + """
<ol><li><b>ទិស</b>: 4H/1H structure ច្បាស់ (HH-HL ឬ LH-LL) · scalp <b>តាម</b>ទិសនេះតែប៉ុណ្ណោះ</li>
<li><b>តំបន់</b>: រង់ចាំតម្លៃ pullback មកតំបន់ 15m (FVG, order block, level ដែលបែក)</li>
<li><b>ការបញ្ជាក់</b>: លើ 5m ឃើញ CHOCH ឬទៀនបិទខ្លាំងតាមទិស</li>
<li><b>Entry</b>: ចូល SL នៅក្រោយ swing តូចចុងក្រោយ · TP ជាធម្មតា 1.5–2R ឬ liquidity បន្ទាប់</li></ol>
""" + zigzag([15, 42, 32, 74, 62, 50, 60, 54, 80, 95], {3: ("BOS 4H", UP), 5: ("15m FVG", GOLD), 6: ("5m CHOCH", BL), 7: ("Entry", UP), 9: ("TP 2R", UP)},
             lines=[(30, 5, 9, "SL", DN, True)],
             caption="Scalp តាមទិស: BOS ធំ → pullback ទៅតំបន់ → ការបញ្ជាក់តូច → entry") + """
<div class='box tip'>💡 នេះជាគំនិតដូចគ្នានឹង ⚡ <b>Scalp</b> ក្នុង 🚨 Signals របស់ XAU.KH: ក្រោយ 4H breakout តម្លៃ dip មក ហើយ 5m បញ្ជាក់ទិស។ Scalp ត្រូវ<b>ចូលភ្លាម ឬរំលង</b>: ឃើញសញ្ញាយឺត 10 នាទី តម្លៃអាចហួស entry រួចហើយ។</div>
"""),
        ("Liquidity និង Momentum", """
<p>Scalp ដែលច្បាស់បំផុតច្រើនតែកើតឡើងក្រោយ<b>ការប្រមូល liquidity</b> (Chapter 12)។ តម្លៃ sweep លើ ឬក្រោម high/low ដែលច្បាស់
(equal lows, Asia low, PDL) ហើយបន្ទាប់មកបង្ហាញ <span class='en-term'>displacement</span> (ទៀនធំ ខ្លាំង) ទៅទិសផ្ទុយ។</p>
""" + zigzag([60, 40, 52, 38, 50, 30, 68, 60, 82, 76, 95], {1: ("EQL", GR), 3: ("EQL", GR), 5: ("Sweep", DN), 6: ("Displacement", UP), 7: ("Entry", BL)},
             lines=[(38, 0, 6, "", OR, True)],
             caption="ខ្សែទឹកក្រូច = sell-side liquidity · Sweep ក្រោម equal lows → ទៀនបិទត្រឡប់ខ្លាំង → ចូលនៅ pullback តូចដំបូង") + """
<table style='break-inside:avoid'><tr><th>សញ្ញា momentum ល្អ</th><th>សញ្ញា momentum ខ្សោយ</th></tr>
<tr><td>ទៀនធំ body វែង wick តូច</td><td>ទៀនតូច wick វែងទាំងពីរខាង</td></tr>
<tr><td>បែក level ហើយមិនត្រឡប់ចូលវិញ</td><td>បែកហើយត្រឡប់ចូលភ្លាម</td></tr>
<tr><td>ទុក FVG ក្រោយខ្លួន</td><td>ចលនាជាន់គ្នា (overlap) ច្រើន</td></tr>
<tr><td>ក្នុងម៉ោង London / New York</td><td>ម៉ោងចុង Asia ស្ងាត់</td></tr></table>
<div class='box tip'>💡 Momentum ជាមិត្តរបស់ scalper។ ពេលគ្មាន momentum TP តូចក៏ពិបាកដល់ដែរ ហើយ spread ស៊ីចំណេញ។</div>
"""),
        ("Spread និង Slippage: ថ្លៃដែលមើលមិនឃើញ", """
<p>ពេល SL ធំ ថ្លៃ spread ជាផ្នែកតូច។ ពេល SL តូច វាក្លាយជាផ្នែកធំ។ ឧ. spread + commission សរុប <b>$0.30</b> (3 pips):</p>
""" + bars([("SL $2", 15, DN), ("SL $5", 6, OR), ("SL $10", 3, GOLD), ("SL $20", 1.5, UP)], unit="%",
           caption="ថ្លៃ $0.30 ជា % នៃ risk ក្នុង trade មួយ: SL កាន់តែតូច ថ្លៃកាន់តែធំ") + """
<p>ការគណនា: $0.30 ÷ $5 = <b>6%</b> នៃ risk ត្រូវបាត់រាល់ trade ទោះឈ្នះ ឬខាត។ Trade 20 ដង/ខែ = 20 × 0.06R = <b>1.2R</b> បាត់ទៅថ្លៃ។
ដូច្នេះ scalping ត្រូវការ edge <b>ធំជាង</b> swing ដើម្បីនៅតែចំណេញក្រោយថ្លៃ។</p>
<p><span class='en-term'>Slippage</span> = ភាពខុសគ្នារវាងតម្លៃដែលអ្នកចង់បាន និងតម្លៃដែល fill ពិត។ ឧ. Buy stop នៅ 4,060.00 fill នៅ 4,060.40
= slippage $0.40 = 4 pips។ ជាមួយ SL $4 នោះគឺ 10% នៃ risk បាត់មុន trade ចាប់ផ្ដើម។</p>
<div class='box ok'>✅ ការសាកល្បងរបស់ XAU.KH (studies/RESULTS.md) គិតថ្លៃ <b>$0.40</b> ក្នុងមួយ trade ជានិច្ច។ ពេលអ្នកសាកល្បងខ្លួនឯង (Chapter 35) ដាក់ថ្លៃ spread + commission + slippage ពិតរបស់ broker អ្នក។</div>
"""),
        ("Scalping Risk Controls: ច្បាប់ការពារ", """
<p>Scalping ធ្វើឱ្យ trade ច្រើន ហើយលឿន។ គ្មានច្បាប់ = ងាយក្លាយជា <span class='en-term'>overtrading</span> និង revenge trade (Chapter 33, 38)។</p>
<table style='break-inside:avoid'><tr><th>ច្បាប់</th><th>ឧទាហរណ៍ (គណនី $1,000)</th></tr>
<tr><td>Risk ក្នុង trade</td><td>0.5% = $5 · SL $5 → 0.01 lot</td></tr>
<tr><td>Trade អតិបរមា/ថ្ងៃ</td><td>2–3 scalp</td></tr>
<tr><td>Daily stop</td><td>ខាត 2R ($10) → ឈប់សម្រាប់ថ្ងៃនោះ</td></tr>
<tr><td>Hard SL</td><td>ដាក់ SL ក្នុង order ជានិច្ច · មិនរំកិល SL ឱ្យឆ្ងាយ</td></tr>
<tr><td>គ្មាន averaging</td><td>មិនបើក trade ថែម ពេល trade ដំបូងកំពុងខាត</td></tr>
<tr><td>ម៉ោង</td><td>តែ London/New York · មិន scalp 00:00–06:00 ម៉ោងកម្ពុជា</td></tr></table>
""" + flow([("Setup?", "តាម checklist", BL), ("Risk ≤ 0.5%", "គណនា lot", GOLD), ("ចូល + SL", "ក្នុង order", UP), ("ខាត 2R?", "ឈប់ថ្ងៃនេះ", DN)],
           caption="មុនចុច Buy/Sell រាល់ដង: 4 ជំហាន ក្នុង 10 វិនាទី") + """
<div class='box warn'>⚠️ ការសាកល្បងរបស់ XAU.KH បង្ហាញថា ការ<b>បន្ថែម</b> scalp ទី 3 ទី 4 ក្នុងមួយថ្ងៃ ស្ទើរតែមិនបន្ថែមប្រាក់ចំណេញទេ (trade ថែមនីមួយៗ ≈ 0R)
តែបន្ថែមថ្ងៃខាតច្រើនជាង។ Trade ច្រើន មិនមែនមានន័យថាចំណេញច្រើនទេ។</div>
"""),
        ("អ្វីដែលការសាកល្បងបង្ហាញ (ដោយស្មោះត្រង់)", """
<p>XAU.KH បានសាកល្បងគំនិត scalp SL តូចជាច្រើនរយ version លើទិន្នន័យ 5m មាស 2 ឆ្នាំ (រួមថ្លៃ $0.40)។ លទ្ធផលសង្ខេបពី studies/RESULTS.md:</p>
""" + bars([("⚡ trend ស្អាត", 0.35, UP), ("Scalp ទីផ្សាររញ៉េរញ៉ៃ", -0.08, DN), ("OB limit", -0.16, DN), ("Momentum", -0.08, DN)], unit="R",
           caption="Avg R ក្នុងមួយ trade (backtest): ⚡ Scalp ក្រោយ 4H breakout ក្នុង trend ស្អាត · OB limit / Momentum = median នៃ 62 និង 72 version") + """
<ul><li><b>ភាគច្រើនខាត</b>: ICT order-block limit entry (62 version) និង momentum-confirmation (72 version) ខាតជាមធ្យមលើទិន្នន័យថ្មី</li>
<li><b>ដំណើរការតែក្នុង context ខ្លាំង</b>: scalp ក្រោយ 4H breakout ក្នុង trend ស្អាត ឈ្នះប្រហែល 51% ជាមួយ TP 2R (+0.35R)</li>
<li><b>ទីផ្សាររញ៉េរញ៉ៃ (choppy)</b>: scalp ដដែលខាត (−0.08R)</li>
<li><b>Fun scalp គ្មាន filter</b>: ប្រហែល 0R = ដូចបោះកាក់ ហើយ trade ច្រើនជាងនេះ = ខាតយឺតៗដោយសារថ្លៃ</li></ul>
<div class='box warn'>⚠️ លទ្ធផល backtest <b>មិនធានា</b>អនាគតទេ។ នេះជាមូលហេតុដែល 🎰 <b>Fun Scalp</b> ក្នុង group ត្រូវបានដាក់ស្លាកថាជាការលេងហ៊ាន (gamble) ហើយរាប់ដាច់ពី signal record។ សូមមើល live record ពិតនៅ 📈 Proof។</div>
"""),
        ("ពេលណា Scalping មិនសមស្រប", """
<table style='break-inside:avoid'><tr><th>ស្ថានភាព</th><th>ហេតុអ្វីមិនគួរ scalp</th></tr>
<tr><td>📰 មុន/ក្រោយ news ធំ</td><td>Spread ធំ · slippage · whipsaw</td></tr>
<tr><td>ម៉ោងស្ងាត់ (ចុង Asia · ថ្ងៃបុណ្យ)</td><td>គ្មាន momentum · spread ធំជាងធម្មតា</td></tr>
<tr><td>ទីផ្សារ choppy</td><td>ការសាកល្បងបង្ហាញថាខាត</td></tr>
<tr><td>ពេលខឹង អស់កម្លាំង ឬទើបខាត</td><td>ការសម្រេចចិត្តលឿន + អារម្មណ៍ = revenge trade</td></tr>
<tr><td>គណនីតូចពេក</td><td>0.01 lot ជាមួយ SL $5 = $5 · បើ $5 លើស 1% នៃគណនី គឺធំពេក</td></tr>
<tr><td>Internet យឺត · ទូរស័ព្ទតែមួយ</td><td>Entry/exit យឺត = slippage ផ្ទាល់ខ្លួន</td></tr>
<tr><td>មិនអាចមើលអេក្រង់បានជាប់</td><td>Scalp ត្រូវការការផ្ដោតអារម្មណ៍ពេញ · គួរ day trade ឬ swing វិញ</td></tr></table>
<div class='box ok'>✅ ការមិន scalp ក៏ជាការសម្រេចចិត្តអាជីពដែរ។ អ្នក trade ជំនាញជាច្រើនប្រើតែ setup timeframe ធំ ព្រោះវាសមនឹងជីវិត និងគណនីរបស់ពួកគេ។</div>
"""),
    ],
    summary=["Scalp = M1–M5 · SL តូច · តែ risk ជាលុយត្រូវនៅ 0.5–1% ដដែល",
             "Microstructure: Buy នៅ Ask · Sell នៅ Bid · spread ធម្មតា ~$0.30 (3 pips)",
             "Fast market (news): spread ធំ + slippage + whipsaw → ឈប់ scalp",
             "ទិសពី 4H/1H · តំបន់ពី 15m · ការបញ្ជាក់ 5m · ចូលភ្លាម ឬរំលង",
             "ការសាកល្បង: scalp SL តូចភាគច្រើនខាត · ដំណើរការតែក្នុង trend ស្អាតក្រោយ breakout"],
    exercise=["គណនា: spread $0.30 ស្មើប៉ុន្មាន % នៃ risk ពេល SL $3, $6 និង $12? Trade 30 ដង/ខែ បាត់ប៉ុន្មាន R ទៅថ្លៃ?",
              "បើក MT5 ហើយកត់ spread XAUUSD នៅ 3 ពេល: ម៉ោង Asia, ម៉ោងបើក London និង 5 នាទីមុន news ធំមួយ (📰 News)។",
              "រក sweep + displacement មួយលើ 5m ក្នុងសប្ដាហ៍នេះ។ សម្គាល់ liquidity, entry, SL និង TP 2R។ ប្រើ /check ដើម្បីប្រៀបធៀប structure។",
              "សរសេរច្បាប់ scalping ផ្ទាល់ខ្លួន 5 ចំណុច: risk, trade/ថ្ងៃ, daily stop, ម៉ោង និងស្ថានភាពដែលមិន scalp។"],
)
