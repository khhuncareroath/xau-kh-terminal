from academy_pdf import zigzag, flow, bars

UP, DN, BL, OR, GR, GOLD, PU = "#34C759", "#FF3B30", "#0A84FF", "#FF9500", "#8E8E93", "#E0A100", "#AF52DE"


def _wrap(svg, caption):
    return '<div class="fig">' + svg + (f'<div class="cap">{caption}</div>' if caption else "") + "</div>"


def pd_zone(w=420, h=200, caption=""):
    """Dealing range 3,654 -> 3,819 split into premium / discount at EQ 50%, with the current price marked."""
    lo, hi = 3654.1, 3819.3
    top, bot = 26, h - 22
    Y = lambda p: bot - (p - lo) / (hi - lo) * (bot - top)
    eq = (lo + hi) / 2
    path = [(40, 3654.1), (120, 3662), (170, 3760), (205, 3738), (250, 3794), (290, 3779), (330, 3819.3), (350, 3815.7)]
    d = " ".join(f"{'M' if i == 0 else 'L'}{x},{Y(p):.1f}" for i, (x, p) in enumerate(path))
    out = [f'<svg viewBox="0 0 {w} {h}" class="dia">',
           f'<rect x="20" y="{top}" width="{w - 40}" height="{Y(eq) - top:.1f}" fill="{DN}" fill-opacity=".08"/>',
           f'<rect x="20" y="{Y(eq):.1f}" width="{w - 40}" height="{bot - Y(eq):.1f}" fill="{UP}" fill-opacity=".08"/>',
           f'<text x="28" y="{(top + Y(eq)) / 2 + 4:.1f}" fill="{DN}" class="bt">PREMIUM · ថ្លៃ</text>',
           f'<text x="{w - 26}" y="{bot - 8}" text-anchor="end" fill="{UP}" class="bt">DISCOUNT · ថោក</text>',
           f'<line x1="20" x2="{w - 20}" y1="{Y(eq):.1f}" y2="{Y(eq):.1f}" stroke="{BL}" stroke-width="1.6" stroke-dasharray="6 4"/>',
           f'<text x="{w - 26}" y="{Y(eq) - 5:.1f}" text-anchor="end" fill="{BL}" class="lt">EQ 50% · 3,737</text>',
           f'<line x1="20" x2="{w - 20}" y1="{top}" y2="{top}" stroke="{GR}"/><text x="24" y="{top - 6}" fill="{GR}" class="lt">High 3,819.3</text>',
           f'<line x1="20" x2="{w - 20}" y1="{bot}" y2="{bot}" stroke="{GR}"/><text x="24" y="{bot + 14}" fill="{GR}" class="lt">Low 3,654.1</text>',
           f'<path d="{d}" fill="none" stroke="#1C1C1E" stroke-width="2.4" stroke-linejoin="round"/>',
           f'<circle cx="350" cy="{Y(3815.7):.1f}" r="4" fill="{OR}"/>',
           f'<text x="{w - 24}" y="{Y(3815.7) + 22:.1f}" text-anchor="end" fill="{OR}" class="pt">តម្លៃ 3,815.7</text>',
           "</svg>"]
    return _wrap("".join(out), caption)


def vp_mini(w=420, h=230, caption=""):
    """Volume profile of the last 5 days in $10 bins (from the repo's own data), with POC / VAH / VAL / LVN marked."""
    prof = [(3820, 1.2), (3810, 11.7), (3800, 5.8), (3790, 46.5), (3780, 49.4), (3770, 37.5), (3760, 33.9), (3750, 38.3),
            (3740, 17.0), (3730, 18.7), (3720, 19.5), (3710, 19.7), (3700, 42.4), (3690, 61.4), (3680, 83.0),
            (3670, 99.8), (3660, 73.8), (3650, 26.2)]
    top, step = 14, (h - 28) / len(prof)
    x0, wmax = 70, 200
    out = [f'<svg viewBox="0 0 {w} {h}" class="dia">']
    for i, (p, v) in enumerate(prof):
        y = top + i * step
        inva = 3650 <= p <= 3790
        col = BL if inva else "#C7C7CC"
        if 3710 <= p <= 3740:
            col = OR
        out.append(f'<rect x="{x0}" y="{y + 1:.1f}" width="{wmax * v / 99.8:.1f}" height="{step - 2:.1f}" rx="2" fill="{col}" fill-opacity=".55"/>')
        if p % 20 == 0:
            out.append(f'<text x="{x0 - 6}" y="{y + step - 3:.1f}" text-anchor="end" fill="#6E6E73" class="st">{p:,}</text>')
    yp = lambda p: top + (3820 - p) / 10 * step + step / 2
    notes = [(3815.7, "← តម្លៃ 3,815.7 (លើ value)", OR), (3790, "← VAH ≈ 3,790", BL), (3725, "← LVN 3,710–3,745", OR),
             (3696, "← POC 3,696 (chart)", BL), (3651, "← VAL ≈ 3,651", BL)]
    for p, t, col in notes:
        out.append(f'<text x="{x0 + wmax + 8}" y="{yp(p) + 4:.1f}" fill="{col}" class="lt">{t}</text>')
    out.append("</svg>")
    return _wrap("".join(out), caption)


DELTA = [("06h", 0.6, UP), ("08h", -5.9, DN), ("10h", 0.1, UP), ("12h", -6.4, DN), ("14h", 1.0, UP), ("16h", 1.8, UP),
         ("18h", 0.9, UP), ("20h", 15.1, UP), ("22h", 9.9, UP), ("00h", 1.3, UP), ("02h", 4.6, UP)]

CH = dict(
    ch=42, part="PART 11 · Final Practical Examinations",
    title_km="ការប្រឡងទី 1: ការអាន Chart", title_en="Exam 1 · Chart Reading: Structure · Liquidity · FVG & OB · Volume Profile · Order Flow",
    intro="""នេះជា<b>ការប្រឡងអនុវត្តលើកទីមួយ</b>នៃ XAU.KH Academy។ គ្មានមេរៀនថ្មីទេ។ អ្នកនឹងប្រើអ្វីដែលបានរៀនពី Chapter 6 ដល់ 41
ដើម្បីអាន chart មាស<b>ពិត</b>មួយ ជាជំហានៗ: <b>Structure → Liquidity → FVG / OB → Volume Profile → Order Flow</b>។
សរសេរចម្លើយរបស់អ្នកលើក្រដាសជាមុនសិន ហើយទើបបើក<b>ចម្លើយគំរូ</b>នៅផ្នែកទី 8–9។
គោលបំណងមិនមែនដើម្បីទាយទិសដៅទេ។ គឺដើម្បីអាន<b>អ្វីដែល chart កំពុងបង្ហាញ</b> ឱ្យបានច្បាស់ និងស្មោះត្រង់។""",
    sections=[
        ("របៀបប្រឡង និងការដាក់ពិន្ទុ", """
<p>ការប្រឡងមាន <b>5 ផ្នែក</b> ផ្នែកនីមួយៗ 20 ពិន្ទុ (សរុប 100)។ ធ្វើតាមលំដាប់ ព្រោះផ្នែកនីមួយៗប្រើចម្លើយពីផ្នែកមុន:</p>
""" + flow([("Structure", "ទិស · CHOCH · BOS", BL), ("Liquidity", "BSL · SSL · sweep", PU), ("FVG / OB", "តំបន់មិនទាន់បំពេញ", GOLD),
            ("Volume Profile", "POC · VAH · VAL", UP), ("Order Flow", "Volume · Delta", OR), ("សេចក្ដីសន្និដ្ឋាន", "BUY · SELL · រង់ចាំ", DN)],
           caption="លំដាប់អាន chart ដដែលរាល់ថ្ងៃ: ពីធំទៅតូច ពីទិសទៅភស្តុតាង") + """
<table style='break-inside:avoid'><tr><th>ពិន្ទុ</th><th>កម្រិត</th><th>ជំហានបន្ទាប់</th></tr>
<tr><td>85–100</td><td>ល្អណាស់</td><td>ទៅ Chapter 43 (ផែនការ trade)</td></tr>
<tr><td>70–84</td><td>ល្អ</td><td>ពិនិត្យផ្នែកដែលខុស ហើយទៅមុខ</td></tr>
<tr><td>ក្រោម 70</td><td>ត្រូវរំលឹក</td><td>អាន chapter ដែលពាក់ព័ន្ធឡើងវិញ (មើលតារាងផ្នែកទី 10)</td></tr></table>
<div class='box tip'>💡 <b>ច្បាប់ប្រឡង</b>: ឆ្លើយជា<b>តម្លៃ</b> (ឧ. "ប្រហែល 3,780") មិនមែន "នៅខាងក្រោម" ទេ។ អ្នក trade អាជីពនិយាយជាលេខ។</div>
"""),
        ("Chart សម្រាប់ប្រឡង: មាស 15m ថ្ងៃទី 4 ធ្នូ 2026", """
<p>រូបខាងក្រោមគឺជារូប Analysis ពិត ដែលបង្កើតដោយកូដរបស់ XAU.KH ពីទិន្នន័យ 5m ពិត បិទនៅចុងថ្ងៃសុក្រ ទី 4 ធ្នូ 2026
(ម៉ោងកម្ពុជា ប្រហែល 05:00 ព្រឹកថ្ងៃសៅរ៍)។ វាជារូបប្រភេទដូចគ្នានឹងរូបក្នុង 📊 Analysis និងរូបដែល <b>/check</b> ផ្ញើឱ្យអ្នក។</p>
{img:chart}
<div class='cap'>XAU.KH 15m analysis · 4 Dec 2026 · ទិន្នន័យ futures (តម្លៃអាចខុសពី broker បន្តិច)</div>
<table style='break-inside:avoid'><tr><th>អ្វីលើរូប</th><th>អត្ថន័យ</th></tr>
<tr><td>ជួរ <b>D 4H 1H 30m 15m 5m</b></td><td>ទិសនៃ timeframe នីមួយៗ (↑ ឡើង · ↓ ធ្លាក់ · ↔ range)</td></tr>
<tr><td><b>HH HL LH</b> · <b>BOS</b></td><td>Swing និងការបំបែក structure (Chapter 9)</td></tr>
<tr><td><b>ELQ buy-side / sell-side</b></td><td>External liquidity ខាងលើ / ខាងក្រោម (Chapter 12)</td></tr>
<tr><td><b>15m FVG · 1H FVG · OB</b></td><td>តំបន់ដែលមិនទាន់បំពេញ (Chapter 13–14)</td></tr>
<tr><td>របារខៀវខាងស្ដាំ · <b>POC</b></td><td>Volume Profile 5 ថ្ងៃ (Chapter 19–21)</td></tr>
<tr><td><b>Day Meter</b></td><td>ថ្ងៃនេះមាសរត់បាន % ប៉ុន្មាននៃថ្ងៃធម្មតា</td></tr></table>
<div class='box warn'>⚠️ តម្លៃនៅលើរូបនេះ (ប្រហែល $3,815) គឺជាតម្លៃពិតនៅថ្ងៃនោះ។ ពេលអ្នកអាន តម្លៃមាសអាចខុសឆ្ងាយ។ ការប្រឡងនេះវាស់<b>វិធីអាន</b> មិនមែនតម្លៃទេ។</div>
"""),
        ("ផ្នែក A · Market Structure (20 ពិន្ទុ)", """
<ol><li><b>(4)</b> ទិស <span class='en-term'>4H</span>, <span class='en-term'>1H</span> និង <span class='en-term'>15m</span> ជាអ្វី? ហើយ <span class='en-term'>Daily</span> ជាអ្វី?</li>
<li><b>(4)</b> មុនការឡើងធំ តម្លៃធ្លាក់ពីប្រហែល 3,765 មកក្រោម 3,660។ structure នៅពេលនោះជាអ្វី? រក <span class='en-term'>LH</span> ចុងក្រោយ។</li>
<li><b>(4)</b> <span class='en-term'>CHOCH</span> ឡើង កើតនៅពេលណា ហើយបិទឆ្លងកម្រិតប្រហែលប៉ុន្មាន?</li>
<li><b>(4)</b> <span class='en-term'>BOS ↑</span> ចុងក្រោយ មាន <span class='en-term'>displacement</span> ទេ? ហេតុអ្វី?</li>
<li><b>(4)</b> Daily ↔ ប៉ុន្តែ 4H ដល់ 5m ↑ ទាំងអស់។ តើវាប្រាប់អ្នកពីអ្វី អំពីទំហំ target?</li></ol>
<div class='box tip'>💡 រំលឹក: CHOCH = បិទទៀនឆ្លង swing <b>ផ្ទុយ</b>ទិស · BOS = បិទទៀនឆ្លង swing <b>ទិសដូចគ្នា</b> · ត្រូវតែជា<b>ការបិទទៀន</b>។</div>
"""),
        ("ផ្នែក B · Liquidity និង Premium / Discount (20 ពិន្ទុ)", """
<ol><li><b>(5)</b> នៅជិត 3,654 មាន<span class='en-term'>equal lows</span> ពីរ។ វាជា <span class='en-term'>BSL</span> ឬ <span class='en-term'>SSL</span>? វាត្រូវបាន <span class='en-term'>sweep</span> ទេ? ក្រោយ sweep តម្លៃធ្វើអ្វី?</li>
<li><b>(5)</b> <span class='en-term'>ELQ buy-side</span> នៅប្រហែលណា? តម្លៃនៅឆ្ងាយពីវាប៉ុន្មាន $ (និងប៉ុន្មាន pips)?</li>
<li><b>(5)</b> <span class='en-term'>Prev day high</span> 3,793.34 ត្រូវបានយក (taken) ហើយឬនៅ? មានន័យយ៉ាងណា?</li>
<li><b>(5)</b> គណនា <span class='en-term'>EQ 50%</span> នៃ dealing range ពី low 3,654.1 ដល់ high 3,819.3។ តម្លៃ 3,815.7 នៅ premium ឬ discount?</li></ol>
""" + zigzag([30, 62, 44, 76, 58, 90], {1: ("BSL", DN), 2: ("SSL", UP), 3: ("BSL", DN), 4: ("SSL", UP), 5: ("BSL", DN)},
            caption="រំលឹក: BSL = stop នៅលើកំពូល · SSL = stop នៅក្រោមបាត") + """
<div class='box tip'>💡 រំលឹកការគណនា: $1 = 10 pips · EQ = (high + low) ÷ 2។</div>
"""),
        ("ផ្នែក C · FVG និង Order Block (20 ពិន្ទុ)", """
<ol><li><b>(6)</b> រាយ <span class='en-term'>FVG</span> ដែលនៅក្រោមតម្លៃ ហើយមិនទាន់បំពេញ (15m និង 1H)។ មួយណានៅជិតតម្លៃជាងគេ?</li>
<li><b>(6)</b> <span class='en-term'>OB</span> ដែលបានគូរនៅលើរូបនៅប្រហែលណា? ពិនិត្យលក្ខខណ្ឌ 3: (ក) បង្កើត BOS (ខ) មាន displacement (គ) មិនទាន់ត្រូវបានប៉ះ (unmitigated)។</li>
<li><b>(8)</b> បើអ្នកចង់ទិញតាមទិស ហើយរង់ចាំ <span class='en-term'>pullback</span> តើតំបន់មួយណាដែលអ្នកមើល? ហេតុអ្វីតំបន់នោះ "ល្អជាង" FVG 1H ដែលនៅឆ្ងាយ?</li></ol>
<div class='box tip'>💡 FVG ដែលល្អ = កើតពី displacement · ស្របទិស HTF · នៅក្បែរ liquidity ឬ OB · នៅមិនទាន់បំពេញ។ FVG តូចៗ ក្នុង range ងាយបរាជ័យ។</div>
"""),
        ("ផ្នែក D · Volume Profile (20 ពិន្ទុ)", """
<ol><li><b>(5)</b> <span class='en-term'>POC</span> នៃ 5 ថ្ងៃចុងក្រោយនៅប្រហែលណា?</li>
<li><b>(5)</b> មើលរបារខៀវ (value area 70%) ហើយប៉ាន់ស្មាន <span class='en-term'>VAH</span> និង <span class='en-term'>VAL</span>។</li>
<li><b>(5)</b> តម្លៃ 3,815.7 នៅក្នុង value, លើ value ឬក្រោម value? មានន័យយ៉ាងណា?</li>
<li><b>(5)</b> តំបន់ណាដែលរបារខ្លី (<span class='en-term'>LVN</span>)? ហេតុអ្វីតំបន់នោះសំខាន់ពេលតម្លៃត្រឡប់ចុះ?</li></ol>
<div class='box tip'>💡 រំលឹក: HVN = តម្លៃដែលទីផ្សារ "ទទួលយក" (ច្រើនតែយឺត) · LVN = តម្លៃដែលទីផ្សារ "បដិសេធ" (ច្រើនតែរត់លឿនឆ្លងកាត់)។</div>
"""),
        ("ផ្នែក E · Order Flow Evidence (20 ពិន្ទុ)", """
<p>រូប Analysis មិនបង្ហាញ delta ទេ ដូច្នេះនេះជាភស្តុតាងបន្ថែម គណនាដោយ <span class='en-term'>cvd.py</span> របស់ XAU.KH លើទិន្នន័យដដែល។
<span class='en-term'>Delta</span> នៅទីនេះជា<b>ការប៉ាន់ស្មាន</b>: volume នៃទៀន 5m ឡើង = ទិញ · ទៀនធ្លាក់ = លក់ (មិនមែន footprint bid/ask ពិតទេ · Chapter 22–23)។</p>
""" + bars(DELTA, unit="k", h=190, caption="Delta ប៉ាន់ស្មាន រាល់ 2 ម៉ោង (ពាន់ contract) · ម៉ោងកម្ពុជា ថ្ងៃទី 4 ធ្នូ → ព្រឹកទី 5") + """
<table style='break-inside:avoid'><tr><th>ម៉ោងកម្ពុជា</th><th>Volume</th><th>Delta</th><th>តម្លៃបិទ</th></tr>
<tr><td>08:00–10:00 (អាស៊ី)</td><td>15.6k</td><td>−5.9k</td><td>3,721.8</td></tr>
<tr><td>12:00–14:00</td><td>15.5k</td><td>−6.4k</td><td>3,669.6</td></tr>
<tr><td>18:00–20:00 (ឡុងដ៍)</td><td>8.4k</td><td>+0.9k</td><td>3,672.1</td></tr>
<tr><td><b>20:00–22:00 (ញូវយ៉ក)</b></td><td><b>53.8k</b></td><td><b>+15.1k</b></td><td><b>3,749.9</b></td></tr>
<tr><td>22:00–00:00</td><td>30.8k</td><td>+9.9k</td><td>3,790.7</td></tr>
<tr><td>02:00–04:00 (កំពូលថ្មី)</td><td>12.9k</td><td>+4.6k</td><td>3,811.2</td></tr></table>
<ol><li><b>(5)</b> ប្លុកណាមាន volume ធំបំផុត? វាធំជាងប្លុកធម្មតាប្រហែលប៉ុន្មានដង?</li>
<li><b>(5)</b> Volume និង delta <b>បញ្ជាក់</b> displacement ឡើង ឬអត់?</li>
<li><b>(5)</b> ការរុញទៅកំពូលថ្មីចុងក្រោយ (02:00–04:00) មាន volume ធំជាង ឬតូចជាងការឡើងដំបូង? មានន័យយ៉ាងណា?</li>
<li><b>(5)</b> cvd.py បានដាក់ស្លាក <span class='en-term'>EXH bull</span> នៅ 3,664 (ម៉ោងប្រហែល 13:45 ម៉ោងកម្ពុជា)។ ស្លាកនេះមានន័យអ្វី? តើវាគ្រប់គ្រាន់ដើម្បីទិញតែម្នាក់ឯងទេ?</li></ol>
"""),
        ("ចម្លើយគំរូ ផ្នែក A–C", """
<p style='break-after:avoid'><b>ផ្នែក A · Structure</b></p>
""" + zigzag([64, 73, 30, 38, 12, 22, 7, 23, 7, 63, 51, 81, 73, 94, 90],
            {3: ("LH", DN), 5: ("LH", DN), 8: ("SSL sweep 3,654", PU), 10: ("HL", UP), 11: ("HH", UP), 12: ("HL", UP), 13: ("HH", UP)},
            lines=[(7, 4, 10, "", PU, True), (22, 5, 10, "CHOCH ↑", UP, False), (81, 11, 14, "BOS ↑", UP, False)],
            h=210, caption="សង្ខេបថ្ងៃទី 4 ធ្នូ (សាមញ្ញ): LH LL → sweep equal lows → CHOCH ជាមួយ displacement → HL HH → BOS") + """
<ul><li><b>A1</b>: 4H ↑ · 1H ↑ · 15m ↑ · Daily ↔ (range)។</li>
<li><b>A2</b>: Downtrend (LH + LL)។ LH ចុងក្រោយ (តូច) នៅប្រហែល 3,677–3,682 ក្នុង session ឡុងដ៍។</li>
<li><b>A3</b>: ប្រហែល 20:30–21:00 ម៉ោងកម្ពុជា ទៀនធំបិទលើ 3,682 = CHOCH ↑។</li>
<li><b>A4</b>: មាន។ ក្នុង 1 ម៉ោង មាសឡើងពី 3,654 ដល់ 3,739 (ប្រហែល $85 = 850 pips) ហើយទុក FVG ច្រើននៅពីក្រោយ។</li>
<li><b>A5</b>: ទិស intraday ឡើងខ្លាំង ប៉ុន្តែ Daily មិនទាន់មាននិន្នាការច្បាស់ → target គួរ<b>ជិត</b> (liquidity បន្ទាប់) មិនមែន "ឡើងរហូត" ទេ។</li></ul>
<p style='break-after:avoid'><b>ផ្នែក B · Liquidity</b></p>
""" + pd_zone(caption="EQ = (3,819.3 + 3,654.1) ÷ 2 ≈ 3,737 · តម្លៃ 3,815.7 នៅជិតកំពូល = premium ជ្រៅ") + """
<ul><li><b>B1</b>: SSL (stop របស់អ្នកទិញនៅក្រោម equal lows)។ ត្រូវ sweep នៅ 3,654.1 ហើយភ្លាមៗនោះ displacement ឡើង = <span class='en-term'>sweep → CHOCH</span> (Chapter 12, 28)។</li>
<li><b>B2</b>: នៅលើ HH ប្រហែល 3,815–3,819។ តម្លៃនៅជិតណាស់ (តិចជាង $4 = 40 pips)។ Liquidity ខាងលើស្ទើរតែត្រូវបានយករួចហើយ។</li>
<li><b>B3</b>: ត្រូវបានយក (taken) ហើយ ព្រោះតម្លៃឡើងលើ 3,793 ហើយបិទនៅលើ។ គោលដៅ liquidity ធំខាងលើបានសម្រេច → ប្រុងប្រយ័ត្នការ chase។</li>
<li><b>B4</b>: EQ ≈ 3,737។ 3,815.7 = <b>premium</b>។ ការទិញនៅទីនេះ គឺទិញ "ថ្លៃ"។</li></ul>
<p style='break-after:avoid'><b>ផ្នែក C · FVG / OB</b></p>
<ul><li><b>C1</b>: 15m FVG ប្រហែល 3,783 (ជិតជាងគេ) · 15m / 1H FVG ប្រហែល 3,765–3,775 · 1H FVG ប្រហែល 3,745–3,755។</li>
<li><b>C2</b>: OB ប្រហែល 3,790។ (ក) ✅ ទៀនមុនការឡើងទៅ BOS (ខ) ✅ មាន displacement (គ) ✅ មិនទាន់ត្រូវបានត្រឡប់មកប៉ះ។</li>
<li><b>C3</b>: តំបន់ <b>3,775–3,790</b> (OB + 15m FVG + ELQ sell-side ប្រហែល 3,780 + prev day high 3,793 ជា support ថ្មី)។ មាន<b>ហេតុផលច្រើនជាន់គ្នា</b> (confluence)
ហើយនៅជិតតម្លៃ។ FVG 1H នៅ 3,750 ល្អដែរ តែវាជ្រៅ ហើយ SL នឹងធំ។</li></ul>
"""),
        ("ចម្លើយគំរូ ផ្នែក D–E", """
<p style='break-after:avoid'><b>ផ្នែក D · Volume Profile</b></p>
""" + vp_mini(caption="Volume Profile 5 ថ្ងៃ (ប្រអប់ $10) គណនាពីទិន្នន័យ repo · ខៀវ = value area · ទឹកក្រូច = LVN") + """
<ul><li><b>D1</b>: POC ≈ <b>3,696</b> (ដូចបានសរសេរលើរូប)។</li>
<li><b>D2</b>: VAH ≈ 3,790 · VAL ≈ 3,651 (value area ធំ ព្រោះ 5 ថ្ងៃមាន range ធំ)។ ចម្លើយក្នុង ±$10 = ពិន្ទុពេញ។</li>
<li><b>D3</b>: <b>លើ value</b>។ ទីផ្សារកំពុងសាកល្បងតម្លៃថ្មី។ បើតម្លៃនៅលើ VAH បាន = buyers គ្រប់គ្រង។ បើត្រឡប់ចូលក្រោម 3,790 វិញ = ការបដិសេធ ហើយតម្លៃអាចរត់ទៅ POC។</li>
<li><b>D4</b>: LVN ប្រហែល <b>3,710–3,745</b> ជាកន្លែងដែល displacement ឆ្លងកាត់លឿន។ បើតម្លៃធ្លាក់មកដល់ទីនោះ វាច្រើនតែរត់លឿនឆ្លងកាត់ (ទៅ POC) ឬត្រូវបានបដិសេធខ្លាំង។</li></ul>
<p style='break-after:avoid'><b>ផ្នែក E · Order Flow</b></p>
<ul><li><b>E1</b>: 20:00–22:00 ម៉ោងកម្ពុជា (53.8k)។ ប្រហែល <b>4–6 ដង</b>នៃប្លុកស្ងាត់ (8–13k)។ ម៉ោងនេះជាម៉ោងដែល news អាមេរិកច្រើនចេញ: ពិនិត្យ 📰 News ជានិច្ច។</li>
<li><b>E2</b>: បាទ។ Volume ធំ + delta វិជ្ជមានធំ (+15.1k បន្ទាប់មក +9.9k) = អ្នកចូលរួមពិតប្រាកដ មិនមែនការឡើងទទេទេ។</li>
<li><b>E3</b>: តូចជាង (12.9k ធៀប 53.8k)។ កម្លាំងកំពុង<b>ថយ</b>នៅកំពូល។ វាមិនមែនជាសញ្ញាលក់ទេ គឺជាការព្រមានថា ការ chase នៅទីនេះមានហានិភ័យខ្ពស់។</li>
<li><b>E4</b>: <span class='en-term'>EXH bull</span> = តម្លៃធ្វើ low ថ្មី តែ CVD មិនធ្វើ low ថ្មី → <b>អ្នកលក់អស់កម្លាំង</b>។ មិនគ្រប់គ្រាន់ម្នាក់ឯងទេ។ ត្រូវរង់ចាំ sweep + CHOCH ជាការបញ្ជាក់ ដូចដែលបានកើតឡើង។</li></ul>
<div class='box ok'>✅ <b>សេចក្ដីសន្និដ្ឋានគំរូ</b>: ទិស intraday ឡើង (CHOCH + BOS + volume ធំ)។ តែតម្លៃនៅ premium ជ្រៅ លើ value, BSL ស្ទើរត្រូវយកអស់, Day Meter 140%, ហើយជាថ្ងៃសុក្រយប់។
→ <b>មិន chase BUY</b>។ ប្រសិនបើចង់ទិញ រង់ចាំ pullback ទៅ 3,775–3,790 ជាមួយការបញ្ជាក់។ SELL = ប្រឆាំងទិស មិនមែនផែនការចម្បងទេ។</div>
"""),
        ("ពិនិត្យខ្លួនឯង និងកំហុសញឹកញាប់", """
<table style='break-inside:avoid'><tr><th>បើខុសច្រើនក្នុង...</th><th>អានឡើងវិញ</th></tr>
<tr><td>A · Structure</td><td>Chapter 6 (Top-down) · Chapter 9 (Structure)</td></tr>
<tr><td>B · Liquidity</td><td>Chapter 12 (Liquidity) · Chapter 15 (Premium / Discount)</td></tr>
<tr><td>C · FVG / OB</td><td>Chapter 13 (FVG) · Chapter 14 (Order Block)</td></tr>
<tr><td>D · Volume Profile</td><td>Chapter 19–21 (Volume Profile)</td></tr>
<tr><td>E · Order Flow</td><td>Chapter 22–25 (Order Flow · Delta · CVD)</td></tr></table>
<ul><li>❌ ឃើញ "4H ↑" ហើយទិញភ្លាម ដោយមិនមើល premium / discount</li>
<li>❌ គូរ FVG គ្រប់ចន្លោះតូចៗ ជំនួសឱ្យការជ្រើស FVG ដែលកើតពី displacement</li>
<li>❌ ច្រឡំ POC (តម្លៃ volume ច្រើនបំផុត) ជាមួយ support/resistance ដាច់ខាត</li>
<li>❌ យក delta ប៉ាន់ស្មាន ធ្វើជាការពិតប្រាកដ (វាគ្រាន់តែជាភស្តុតាងបន្ថែម)</li>
<li>❌ សន្និដ្ឋានដោយគ្មាន "ពេលណាខុស" (invalidation)</li></ul>
<div class='box tip'>💡 អនុវត្តរាល់ថ្ងៃ: វាយ <b>/check</b> ក្នុង group ទទួលរូប chart ថ្មី ហើយឆ្លើយសំណួរ 20 ខាងលើលើរូបនោះ មុនពេលអាន caption។</div>
"""),
    ],
    summary=["អាន chart តាមលំដាប់: Structure → Liquidity → FVG / OB → Volume Profile → Order Flow",
             "ឆ្លើយជាតម្លៃ ($ និង pips) មិនមែនជាពាក្យមិនច្បាស់",
             "ទិសឡើង មិនមានន័យថា 'ទិញទីនេះ' ទេ: ពិនិត្យ premium / discount និង liquidity ដែលនៅសល់",
             "Volume ធំ + delta វិជ្ជមាន បញ្ជាក់ displacement · volume ថយនៅកំពូល = ព្រមាន មិនមែនសញ្ញា",
             "រាល់សេចក្ដីសន្និដ្ឋាន ត្រូវមានតំបន់រង់ចាំ និងចំណុចខុស"],
    exercise=["ធ្វើការប្រឡងនេះម្ដងទៀត ដោយមិនមើលចម្លើយ ហើយកត់ពិន្ទុរបស់អ្នក។",
              "វាយ <b>/check</b> ក្នុង group ហើយឆ្លើយផ្នែក A–D លើរូប chart ថ្ងៃនេះ។ ប្រៀបធៀបជាមួយ caption។",
              "បើក MT5 15m ហើយគូរ EQ 50% នៃ dealing range ថ្ងៃនេះ។ តម្លៃឥឡូវនៅ premium ឬ discount?",
              "សរសេរសេចក្ដីសន្និដ្ឋាន 3 បន្ទាត់ (ទិស · តំបន់រង់ចាំ · invalidation) ហើយ share ក្នុង 💬 General។"],
)
