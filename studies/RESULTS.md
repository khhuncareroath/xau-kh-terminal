# Research log, 11 Nov 2026 (2 years of 5m spot gold, $0.40 cost per trade, same proof rules as research.judge)

| Idea (source) | Result | Decision |
|---|---|---|
| News Playbook (Rith): continuation, pullback, fade, "lean before" | no version passed; after-news pullback 98 trades, 19% win, -0.55R, t -4.6 | post-news trade levels OFF, reaction reported only |
| Breakouts near news | 7-14 trades per bucket, no clear difference | no filter |
| ATR stop (ATR indicator research), smaller stops | all worse than fixed 0.55%; 0.75% slightly better but within noise | keep 0.55% |
| Luck test (permutation zip) | random trades same exits / same buy-sell mix: about 0R; ours +0.15 / +0.22 / +0.48R, p < 0.01 | edge is not luck |
| Regime filter (efficiency ratio 30x4H) | quiet day + choppy lost on older AND newest data; COMBO + clean trend 73% / 70% win | skip quiet + choppy (30 of 218 trades); kept 188: 65% win, +0.18R |
| range_extreme (counter-trend) | t 1.95 not proven, 0/2 live | not sent as a trade |

Scripts: newsplay.py, newsfilter.py, atrstop.py, luck.py, regime.py (run with the repo on PYTHONPATH and the 2-year CSV).

## Small-SL search (same day)

| Idea | Result | Decision |
|---|---|---|
| Retest entry after 4H breakout, SL 0.25-0.55% | all worse than market entry (retests pick the failing breakouts) | rejected |
| Trend-day pullback (Day Meter + 1H bias, 5m EMA20 / 15m FVG, structure SL ~$7), 36 variants, best picked on older 70% | newest 30%: about 0R | rejected |
| COMBO window (12h after COMBO breakout) + 15m FVG dip + 5m confirmation, structure SL ~$7, TP 2R, first per day | 120 trades, 50% win, +0.33R ($0.40) / +0.28R ($0.70), newest +0.39R, luck p=0.04; needs alert within ~1 min | LIVE as 🤬 COMBO SCALP, small size (scalp.py) |
| Same as limit order at the FVG | too few trades, inconsistent | rejected |
| Main signal tiers | COMBO only: 144 trades 68% win; COMBO + clean trend 98 trades 72% | owner chose COMBO only |

## ICT order blocks and momentum "confirmation" indicators (11 Nov)

| Idea | Result | Decision |
|---|---|---|
| ICT/SMC order-block limit entries, SL past the OB ($3-6), 62 variants (5m/15m, 1H/4H bias, premium/discount) | median -0.16R older, -0.18R newest; best-on-older -0.42R newest | rejected |
| Momentum-confirmation indicator (strong candle breaks highs above VWAP/EMA, trend filter), 72 variants | median -0.08R older, -0.22R newest; best-on-older 14% win newest | rejected |
| PREMIUM as an intraday trade | 86 trades, 70% win, +0.28R, newest 80% win | live (no swing) |
| Mentor "full confirmation" filters on COMBO breakouts (VWAP, EMA50/200, 1H structure, strong candle) | VWAP/EMA/1H already agree on ~97-100% of COMBO breakouts; candle-strength filters helped on newest data but not on older | no change: the signal already has full confirmation |

## Exits and sessions on COMBO (11 Nov, evening)

| Idea | Result | Decision |
|---|---|---|
| TP1 0.75R -> 1R (half off, stop to entry, rest 3R, 12h) | +0.22R -> +0.30R; older +0.25 -> +0.29, newest +0.16 -> +0.31; win 68% -> 65%; every TP1 0.9-1.25R beat 0.75R on both halves; PREMIUM +0.28 -> +0.37R | LIVE (TP1_R = 1.0) |
| Hold 24h instead of 12h | +0.39R with TP1 1R (newest +0.33) | better, but crosses the night: owner wants intraday, offered as an option |
| Trailing stop after TP1 (15m swing, ATR x3/x5, EMA20) | all at or below the fixed 3R target | rejected |
| Partial size 1/3 or 2/3 at TP1, no break-even | no clear gain (no BE: win 56%) | no change |
| Session of the breakout | London 02-08 NY best (+0.41R); NY 08-13 +0.25 older but -0.36 newest (13 trades) | not consistent: no filter |

Script: scratchpad exits.py (2-year CSV).

## Does the analysis predict direction? (11 Nov, evening; 1,405 session posts over 2 years, next 8 hours)

| Part of the analysis | Agrees with which way gold moved $10 first | Decision |
|---|---|---|
| TARGET BUY / SELL lines (15m close beyond trigger -> target) | reached 71% when triggered; RANDOM lines at the same distances 77% | no edge: targets are small vs gold's range; no "accuracy %" will be advertised |
| Top-down bias (D/4H/1H, 30m/15m, all six) | 50% / 50% / 50% (all six agree: 52%) | coin flip |
| Draw on liquidity, premium/discount zone, last CHOCH/BOS, EMA50 side | 52% / 50% / 50% / 50% | coin flip |
| 4H breakout trend state, 24h momentum, side of the day open, Day Meter >= 100% | 50% / 51% / 52% / 52% | coin flip at a random hour |

Conclusion: at a random time gold's next move is close to 50/50 whatever the picture shows. The proven edge is only at
the 4H-breakout moment with the Day Meter filter and the scaled exit (the signals). The analysis is a MAP (where price
may react, where the next signal fires, when news hits), not a forecast. Bug found: the D pill was always blank
(live 5m feed ~20 days < 30 daily candles): fixed with 6 months of daily candles.
Scripts: scratchpad ana_bt.py, ana_dir.py, ana_dir2.py.

## Strong signals only (11 Nov, owner's choice) · renamed A+ / B+

| Set (TP1 1R, 2 years) | Trades | Per month | Win | Avg R | Newest 30% |
|---|---|---|---|---|---|
| B+ = Day Meter >= 70% + clean trend (was COMBO) | 92 | ~4 | 72% | +0.42R | 67% win, +0.40R |
| A+ = Day Meter >= 100% + clean trend (was PREMIUM) | 53 | ~2 | 72% | +0.47R | 80% win, +0.65R |
| Scalp after an A+/B+ breakout | 81 | ~3 | 58% | +0.59R | 56% win, +0.59R |
| (old COMBO, choppy included) | 137 | ~6 | 67% | +0.34R | 67%, +0.34R |

Clean trend = 4H efficiency > CHOP_ER (0.255). Choppy breakouts are now skipped with a note in Setup Analysis.

## Owner's ICT / SMC model (11 Nov, evening) · HTF zone -> 15m sweep + MSS -> 5m OB/CISD retest

Rules: Daily + 4H FVG / order-block zones (active until a close beyond the far edge); price taps a zone; within 6 h on
15m a liquidity sweep (low below the last 15m swing low) then MSS (15m close beyond the last swing high, body >= 0.6 ATR);
entry = limit at the last opposite 15m candle (OB / CISD level), waits 2 h, cancelled if the stop is hit first;
SL beyond the sweep extreme + 0.1 ATR ($2-20); TP 3R; max 12 h. 66 versions tested (entry x exit x bias x session x VP).

| Version | Trades | Win | Avg R | Older / newest | t | Proven |
|---|---|---|---|---|---|---|
| OB retest + Daily/4H bias + 3R | 84 (~3.5/month) | 45% | +0.44R | +0.41 / +0.52 | 2.29 | YES |
| same, 2R / half 1R + 3R | 84 | 48% / 59% | +0.28 / +0.18 | +0.28 / +0.20 | 1.8 / 1.5 | close |
| same without the HTF bias | 95 | 39% | +0.23 (3R) | +0.30 / +0.06 | 1.3 | no |
| market entry or FVG retest (any filters) | | | mostly ~0 or negative on newest | | | no |
| London/NY-only or volume-profile filter | | | weaker (fewer trades, no gain) | | | no |

Robustness (3R, bias): displacement 0.4/0.6/0.8/1.0 ATR -> +0.37/+0.44/+0.51/+0.25R; window 4/6/8 h -> +0.21/+0.44/+0.40;
max SL $15/20/25 -> +0.23/+0.44/+0.38; limit wait 1/2/4 h -> +0.42/+0.44/+0.40. Positive in 8 of 9 quarters, longs +0.25R
and shorts +0.70R. Median SL $10.6 (middle half $5.7-14.1). Candidate for a live signal (limit-order alert).
Script: scratchpad owner_ict.py / owner_rob.py.

**Correction (same evening):** the first study processed setups in zone order, not time order, which changed which
overlapping trades were taken. With the live code (splus.py, time order): 96 trades, 42% win, +0.29R, newest +0.34R,
t 1.67, 6 of 7 quarters positive; every setting tried stayed positive (+0.12 to +0.38R) but none reached t 2.
Decision (owner): live as 🎯 S+ SETUP at small size (0.25-0.5%) until the live record proves it.

## One model: A+/B+ breakout + ICT OB entry (11 Nov, owner's request)

After each A+/B+ breakout (92), within 12 h: 15m sweep + MSS in the breakout direction -> limit at the OB (top / middle /
volume-profile POC-VAL inside the OB), SL a bit under the OB or under the sweep, TP 2R/3R (71 setups).
SL under the OB (~$5-8): -0.12 to -0.63R in every version (the OB gets run through). SL under the sweep (~$10): only
21-23 fills, older +0.5 to +1.3R but newest -0.25 to -0.57R: not reliable. The volume-profile entry did not help.
Current A+/B+ market entry: 92 trades, 72% win, +0.42R (newest +0.40R). Decision: no combined model; the breakout entry stays.

## Best setup: everything combined (11 Nov 2026, night, owner: "combine everything, best setup, A+ and B+, that's it")

All 213 intraday 4H breakouts (2 years), each with every tested ingredient attached: Day Meter, trend quality (ER),
breakout candle body, close location, stretch past the line, candle size, volatility regime, repeat breakouts, daily
EMA20 / 1H EMA50 side, session, direction. 2,430 threshold combinations, chosen on the OLDER 70% only.

| Ingredient (one at a time, older / newest) | Result |
|---|---|
| Day Meter high third | +0.33 / +0.60R (low third +0.01 / -0.08) · confirmed |
| Trend quality (ER) low third | +0.05 / +0.14R · confirmed (choppy = weak) |
| **Close location** of the breakout 4H candle (inside B+ set) | **close >= 70%: +0.44 / +0.68R · weaker close: +0.23 / -0.15R** · NEW |
| Body size, stretch past line, candle size, volatility, repeat count, session | mixed between halves: no filter |
| Daily EMA20 / 1H EMA50 side | already agree on 93-100% of breakouts: nothing to add |

Neighbours of the chosen cut: strong close 0.6 / 0.65 / 0.7 / 0.75 / 0.8 and ER 0.20-0.35 all better than no close filter,
on older AND newest data. Luck test: strong close vs random picks of the same size inside the B+ set p = 0.03
(the old A+ "Day Meter 100%" split alone: p = 0.28).

| Final (SL 0.55%, TP1 1R + BE, TP2 3R, 12 h) | Trades | /month | Win | Avg R | Newest 30% | Quarters + |
|---|---|---|---|---|---|---|
| 💎 A+ = breakout + strong close (>=70%) + ER > 0.30 + Day Meter >= 100% | 34 | 1.4 | 79% | +0.61R | 9 trades, 89% win, +0.89R | 4/4 |
| ⭐ B+ = same, Day Meter 70-100% | 24 | 1.0 | 75% | +0.48R | 4 trades, +0.48R | 2/2 |
| A+ and B+ together (judge: PROVEN, t 4.5) | 58 | 2.4 | 78% | +0.56R | 13 trades, 77% win, +0.76R | 7/7 |
| (old A+/B+, before this study) | 90 | 3.8 | 71% | +0.41R | 22 trades, +0.45R | 7/7 |
| Dropped by the new rules (weak close or ER 0.255-0.30) | 32 | 1.3 | 59% | +0.16R | +0.00R | t 0.8 |

Trade-off, honestly: fewer signals (2.4 instead of 3.8 a month), so total R per month is about the same (~+1.3R vs ~+1.5R)
but with a higher win rate, shorter losing streaks (max 2) and a better newest-data result. Softer alternative if members
want more signals: close >= 60% and ER > 0.255: 82 trades, 73% win, +0.47R, newest +0.60R.

Decision (owner): LIVE as the only signal. Scalp (SCALP=on), S+ (SPLUS=on) and the Volume Plan (VP_PLAN=on) are off.
Scripts: studies/best_setup.py, studies/best_setup_check.py.

## Mentor model at 1-2 setups a day (11 Nov 2026, night) · HTF key level -> 15m / 5m confirmation -> OB entry, TP 2R

Key levels: Daily / 4H / 1H FVG + OB, previous-day high/low, Asia high/low. Price taps a level -> on 15m or 5m an
optional sweep, then MSS with displacement -> LIMIT at the OB (edge or 50%), SL under the OB (mentor) or under the
sweep, TP 2R, max 2 trades a day, 8 h. 192 versions.

| Result | |
|---|---|
| All 192 versions | median -0.07R per trade (older -0.08, newest -0.05) |
| Versions with 1+ trade a day | 68, **none positive on both older and newest data** |
| Mentor version, all levels, 15m, SL under OB | ~0.9 a day, 37% win, +0.02R (newest -0.04 / +0.01): break-even before spread/slippage beyond $0.40 |
| Same on 5m | ~1.4 a day, 32% win, **-0.15R, t -3.0 (reliably losing)**, SL ~$3.7 |
| SL under OB vs under the sweep | -0.13R vs -0.03R (the OB gets run through, as in the earlier test) |
| Best found (D+4H only, 15m, ~0.4 a day) | +0.10 to +0.12R, t ~1.1 after 192 tries: what luck looks like, not proven |

Why: with TP 2R you need 34%+ wins just to break even, and a $4-6 stop makes the $0.40 cost ~0.08R per trade. More
levels and 5m entries add trades but they are the weaker ones. Decision: no new signal; A+ / B+ stays the only one.
Script: studies/ltf_ict.py.

## Strategy Edge Auditor: WHY the mentor LTF setups fail (11 Nov 2026, night)

442 mentor setups (all levels, 15m sweep + MSS, limit at OB, HTF bias, max 2/day), audited trade by trade. Every stop
model is compared at the SAME $ risk (results in R), TP = 2 x that stop.

| Question | Answer |
|---|---|
| Direction: $10 your way before $10 against? | **54%**: close to a coin flip. This is the root problem |
| Stop under OB | 63% stopped; about 4 in 10 stop-outs later reached +2R (stop hunt), 6 in 10 never did (wrong way) |
| Costs | median 0.06R per trade ($0.40 on a $6.2 stop): small, NOT the main problem on 15m |
| A under OB ($6) / B under sweep ($12) / C ATR x1.5 ($9) / D beyond HTF zone ($19) | +0.01 / +0.01 / +0.02 / +0.03R, all t < 0.6: **a wider stop does not create an edge** |
| Clean trend / moving day / with the 4H structure | worse (-0.12 / -0.05 / -0.00R): these entries fight momentum |
| New York 08-12 NY time | 107 trades, 47% win, +0.29R, t 2.0, older +0.32 / newest +0.21: CANDIDATE only (found by slicing ~20 ways) |
| NY + Daily/4H level only | 43 trades, +0.44R (older +0.48 / newest +0.35): candidate, too few trades |

Conclusion: the setups fail because the direction is ~50/50, not because of the stop, the entry or the costs. Fixing
the stop only changes how the break-even is reached. The one lead (New York session, ~1 a week) needs live paper
tracking before it can be a signal. Script: studies/edge_auditor.py.

## Decision (owner, 11 Nov 2026, night): 📐 Setup ideas
The session post in 📊 Analysis is now one mentor-style setup idea (setupidea.py): Swing 4H / Internal 15m / LTF 5m
bias, Swing High / Low, TARGET BUY / TARGET SELL lines with SL / TP1 / TP2, details on the picture. When a closed 15m
candle confirms a line, the bot sends 📐 SETUP in 📈 Signals (max 2 a day, not 15 min around big news, not chased), and
track.py replies TP / SL and counts it (kind "setup"). Labelled honestly as analysis, small size 0.25-0.5%: these
trigger lines tested near 50/50 above, so the LIVE record decides. SETUP_IDEAS=off turns it off, SETUP_TOPIC=setups
moves the alerts to 🔎 Setup Analysis.

## Decision (owner, 11 Nov 2026, night): ONE signal = the M15 setup, graded by the 4H
The separate 4H breakout signal is OFF (BREAKOUT_SIGNALS=on brings it back). The 4H now only gives key levels and
judges the M15 setup: 💎 A+ = with the 4H swing trend AND (6/7 confirmations OR a tested 4H breakout the same way in
the last 12 h: strong close + clean trend); ⭐ B+ = with the 4H trend and 4/7+. Counter-4H or weaker setups are noted
in 🔎 Setup Analysis, not sent. Replay of 30 sessions: 8 A+, 6 B+ (about 1-2 a day). HONEST NOTE: the only rule
proven on 2 years was the 4H breakout itself (78% win, +0.56R); the M15 setups and the grade are not proven yet,
so every signal says risk 0.25-0.5% and the live record in Proof decides.

## 2-year replay of the LIVE M15 signal (11 Nov 2026, night) · studies/m15_replay.py
setupidea.py exactly as the bot runs it, every session (998), watch() after every 15m close, graded like track.py
(half at TP1 + SL to entry, TP2, 8 h, $0.40). No historical news calendar, so the news pause is not applied.

| Version | Signals | /month | Win | Avg R | Older / newest | Quarters + |
|---|---|---|---|---|---|---|
| As launched (breakouts + zone reactions) | 501 | 21 | 50% | +0.007R (t 0.2) | +0.01 / +0.01 | |
| Zone reactions only | 138 | 6 | 43% | **-0.147R** | -0.12 / -0.19 | |
| **Now: TARGET-line breakouts only** | 383 | 16 | 53% | **+0.070R** (t 1.2) | +0.03 / +0.16 | 4/9 |
| 💎 A+ | 249 | 10 | 55% | +0.104R (t 1.5) | +0.07 / +0.19 | 6/9 |
| ⭐ B+ | 134 | 6 | 50% | +0.006R | -0.04 / +0.09 | 4/9 |

Decision: zone-reaction trades are no longer sent (ZONE_SIGNALS=on brings them back); zones stay on the card as key
levels and a reaction gets a note in Setup Analysis. Positive but NOT proven (t < 2), longest losing streak 9:
risk 0.25-0.5%, the live record decides. For comparison the 4H breakout alone was 78% win, +0.56R, proven (2-3 a month).

## Shorter trades for members who sleep (11 Nov 2026, night)
| Exit on the live M15 signal (383 replayed) | Avg R | A+ |
|---|---|---|
| now: TP1 + TP2, max 8 h | +0.070 | +0.104 |
| max 4 h / 3 h / 2 h | +0.046 / +0.045 / +0.044 | +0.08 / +0.07 / +0.05 |
| single TP 1R, max 2-3 h | +0.04 | +0.06-0.07 |
| **8 h but closed by 24:00 Cambodia, no new trade 00:00-06:00** | **+0.086** | **+0.107** |
Decision: closed by midnight (LIVE). ⚡ Scalp after an A+/B+ 4H breakout re-tested with today's stricter breakout:
57 trades, 60% win, +0.62R, newest 62% +0.77R, t 3.3, PROVEN -> back on by default (SCALP=off stops it), ~2-3 a month.

## More scalps (owner: "2-3 a month?!") · studies/scalp_more.py
Same 5m dip entry (TP 2R, 3 h), looser triggers. Every breakout-window version was positive on both halves:
| Trigger | /month | Win | Avg R | Older / newest | Proven |
|---|---|---|---|---|---|
| A+/B+ breakout, 12 h, 1 a day (was live) | 2.4 | 60% | +0.62 | +0.56 / +0.77 | yes |
| any 4H breakout, 12 h | 7.0 | 47% | +0.23 | +0.26 / +0.15 | yes |
| **any 4H breakout, 24 h, 2 a day (LIVE)** | **17** | **45%** | **+0.15** | +0.13 / +0.22 | **yes (t 2.2, 7/9 q)** |
| 4H structure only / 4H+1H agree (no breakout) | 18-32 | 39-41% | ~0 to +0.07 | | no |
| after an M15 A+/B+ signal | 11 | 36% | -0.06 | | no |
More R per month than the rare version (~+2.6R vs ~+1.5R). Scalps inside an A+/B+ window are marked 💎 strong.

## Scalp "analyses along" (studies/scalp_filters.py)
One check at a time on the wide scalp, kept only if better on BOTH halves. Clean 4H trend (efficiency > CHOP_ER, the
same rule as A+/B+): choppy-market scalps lost (-0.08R). LIVE wide scalp = any 4H breakout, 24 h, 2 a day, clean trend:
230 trades (~10 a month), 51% win at 2R, +0.35R, newest 51 trades 63% win +0.74R, t 3.8, 7/9 quarters, PROVEN.
(1H agreeing and "skip the 2nd scalp after a loss" also helped a little; not added, to keep the rule simple.)

## 🎰 Fun Scalp (owner: aggressive scalps for cent accounts, own topic) · 11 Nov 2026
Same 5m entry, direction = 4H structure, no breakout needed. 2 years: 2 a day ~40/month, 40% win at 2R, +0.03R
(t 0.7); 3 a day 0R; 4 a day -0.01R. Coin-flip territory -> LIVE as a labelled gamble in its own topic, 2 a day,
counted apart from the signal record (FUN_SCALP=off stops it, FUN_PER_DAY changes the cap). 1-minute history is not
available for testing, so the entry stays on 5m.

## 🎰 Fun Scalp TP1/TP2/TP3 (studies/fun_targets.py) · 11 Nov 2026
Same live entries, 969 trades in 2 years (~40/month), $0.40 cost. Ways to take profit:
one target 2R +0.03R (40% wins) · ½ TP1 → rest TP3 +0.02R · ½ TP1 → rest TP2 −0.01R · ⅓ at each, SL to entry after TP1
+0.02R (53% end in profit; TP1 reached 51%, TP2 25%, TP3 14%) · ⅓ each with the SL trailing to TP1 +0.01R · 1R only −0.02R
· 3R only +0.04R (35% wins). None proven (t ≤ 0.7, 3–5 of 9 quarters positive); worst run 11–14 losses, max drop 37–54R.
Decision: still a labelled gamble. LIVE uses ⅓ at TP1 / TP2 / TP3 with the SL to entry after TP1 (same result as the
best others, more wins felt, and each TP is a real action for members).
Owner follow-up (same day): drop the 3R target, split 1R→2R into three: ⅓ at 1R / 1.5R / 2R, SL to entry after TP1:
−0.004R (52% end in profit; TP1 50%, TP2 34%, TP3 24%), trailing the SL to TP1 −0.005R, 0.7/1.3/2R −0.02R. All within
luck of the 1/2/3R version (+0.02R, t 0.6): no real difference, all break-even. LIVE now: 1R / 1.5R / 2R (owner's choice).

## 🎰 Fun Scalp filters (studies/fun_filters.py) · 11 Nov 2026
Live entries + live exits (⅓ at 1R / 1.5R / 2R). Filters (8 tried, the first chosen in advance from scalp_filters.py):
no filter 40/mo −0.00R · **clean 4H trend (efficiency > 0.30) 14/mo, 60% in profit, +0.20R, t 3.3, older +0.16 /
newest +0.31, 7 of 9 quarters: PROVEN** · same with 3 a day 19/mo +0.17R t 3.3 PROVEN · + 1H agrees 11/mo +0.26R PROVEN
· London/NY hours only −0.04R · skipping dead hours +0.01R · 1H agrees alone +0.02R.
Overlap: 209 of the 230 ⚡ wide scalps are the same candle; the 237 fun-only trades still +0.14R.
LIVE: clean trend only, 3 a day, and no fun scalp while a ⚡ Scalp is open (never the same trade in two topics).
FUN_CLEAN=off goes back to the unfiltered version.

## ⏱ Live timing check · 11 Nov 2026
The loop runs back to back (no gaps between jobs), each cycle 20 s after the 5-min mark, all steps in ~8 s.
Bug found: session.py and setupidea.watch each dropped the last 5m row, and the feed sometimes has not opened the new
candle yet, so M15 signals came 5-10 min after the 15m close (11 Nov SELL: close 07:15 NY, sent 07:25).
Fixed with engine.closed() (cut by the clock), now used everywhere. ⚡ Scalp and 🎰 Fun Scalp already cut by the clock.

## 📈 M15 signal + clean-trend filter (studies/m15_clean.py) · 11 Nov 2026
Saved 2-year replay of the live M15 signal (breakouts only, 383 signals, 16/mo): all +0.07R (t 1.2) · A+ 249 +0.10R ·
B+ 134 +0.01R. The scalp's clean-4H-trend filter does NOT help here: clean +0.04R (136) vs choppy +0.09R (247); A+ clean
+0.03R vs A+ choppy +0.15R. Other cut-offs (0.20-0.40) mixed, nothing clearly better on both halves. No change.
Honest picture: A+ is the part that earns; B+ is break-even (already marked small size 0.25-0.5% on the card).

## 📈 M15 quality pass (studies/m15_exits.py + breakdowns) · 12 Nov 2026
Exits on the same 2-year entries: live zone TP1/TP2 (half + BE) A+ +0.10R; 1R/2R +0.09R; 1R/3R +0.07R; 2R only +0.10R;
3R only +0.07R; no BE +0.10R. Exits are not the problem; the live ones are as good as any. Session / risk-size / direction
splits: nothing consistent in both halves (the 00-06 KH hours are already blocked live).
Decision (owner: "just want the quality better"): send A+ only. B+ (134, +0.01R) becomes a short note in Setup Analysis.
~10 signals a month instead of ~16. BPLUS_SIGNALS=on brings B+ back.

## ⚡ Scalp: more a day? (studies/scalp_perday.py) · 12 Nov 2026
LIVE 24h·2/day 230 trades +0.35R (total ~+80R) · 3/day 300 +0.25R (~+75R) · 4/day 347 +0.24R (~+84R) · 36h·2/day 270
+0.27R (~+74R) · 36h·3/day 359 +0.21R (~+76R) · 48h·3/day 380 +0.22R (~+84R). All still proven, but the EXTRA trades
earn ~0 (3rd a day: about −0.07R each; 3rd+4th: about +0.03R). More signals, same money, more losing days.
Decision: no change, stay at 2 a day / 24 h.

## 🐢 Owner's TikTok ideas · 12 Nov 2026
**Turtle Soup at 8:30 (TWS wick / TBS body sweep, studies/turtle_soup.py).** 72 versions on 2 years of 5m (no 1m history):
8:30 New York or 8:30 Cambodia, 1h or night range, TWS/TBS/both, TP 1.2R / 2R / other side of range, with or without the
4H. The video's own version (TP ~1.2R): about 47-49% win, −0.02 to −0.06R (NY), −0.16R (Cambodia morning). Best of all 72:
+0.12R, t 1.1 (NY, 1h range, TP the other side, with the 4H), which is what luck gives the best of 72. None proven. No signal.
**Volume profile LVN + FVG / VAL (AIZEN video):** already tested as vp_shape (+0.15R, t 2.0, not proven), value_80 (+0.09R),
vp_late (−0.09R).
**Band touches on 1m (MM Trader video):** already tested as vwap_fade (2-sigma band, close back inside): −0.15R, 618 trades.

## 📊 Volume profile: what makes it better? (studies/vp_learn.py, vp_robust.py) · 12 Nov 2026
vp_shape (P shape -> buy the pullback to last session's POC, b shape -> sell it), live settings: 239 trades, +0.16R, t 2.0.
Split by tag (a lesson must hold in BOTH older and newest data):
- **4H does NOT agree: +0.25R (122, t 2.3, older +0.23 / newest +0.30, 8 of 9 quarters) PROVEN. 4H agrees: +0.06R (117).**
  Holds in every setting tried (profile 0.50-0.65 x target 1.5-2.5R): against-4H +0.17 to +0.31R, with-4H −0.02 to +0.08R.
  Proven at the live profile setting for 1.5R, 2R and 2.5R. Meaning: the profile shows a NEW side took control (buyers
  won the last session while the 4H still points down, or the reverse); the first pullback to its POC is the trade.
  Where the 4H already agrees, the move is old news and the pullback edge is gone.
- London +0.20R both halves; Asia older +0.45 / newest −0.08; New York weak (older −0.16): not consistent, no rule.
- Clean 4H trend: too few trades to say. Bigger lopsidedness: mixed.
Candidate: "Volume Plan, 4H not agreeing" ~5 a month, +0.25-0.31R. Several splits were looked at (multiple testing), but the
same direction in all 12 settings makes luck unlikely.

## 🐢 Turtle Soup at 8:30 Cambodia (Asia), deeper (vp_learn.py part 2) · 12 Nov 2026
Ranges: the hour before, 06:00-08:30, the last New York session. Fading the sweep (the video): −0.10 to −0.34R in every
version (t to −3.4). Trading WITH the sweep (continuation): about 0R. With the 4H: still negative. Lesson: in the Asia
morning, sweeps of the early range are usually the start of a move, not a trap; fading them loses. No signal.

## 📊 Volume as a confirmation inside existing signals (studies/vp_combo.py) · 12 Nov 2026
Owner: "combo volume with the low-timeframe entry, no separate signal, more signals but keep the standard".
- M15 A+: volume not against +0.15R (147) vs against +0.04R (102), both halves the same way; B+: volume does not rescue it.
- Fun Scalp: volume adds nothing (clean + agree +0.15R vs clean +0.17R); choppy + volume still loses (−0.08R). No change.
- The volume entry itself (research.vp_turn: profile shows a new side, 4H not agreeing, 15m close back at the POC) is
  added to 📈 Signals as "💎 A+ · 📊 Volume", same format: 122 trades, +0.27R (t 2.1, proven); with the 24:00 close rule
  +0.26R, still proven. Max 1 a day, never while another M15 signal is open, no 00-06 KH, news pause. ~5 a month.

## 📈 Lesson from the 12 Nov 06:30 A+ SELL (went near SL) · 12 Nov 2026
**Bug found in the M15 replay:** the 5m data has no candles 17:00-18:00 New York (daily break), so the Asia session
(start 17:30) never ran: the 2-year replay had NO Asia signals, but live sends them (today's SELL was 06:30 Cambodia).
Fixed (Asia starts 18:00 NY) and replayed Asia alone (ASIA_ONLY=1): 114 A+ in 2 years (~5 a month), 53% win, +0.10R,
TP1 hit 51%; older +0.20 / newest −0.13. 06-08 Cambodia +0.07R (70), 08-14 +0.14R (44). Same average as London/NY A+
(+0.10R), weaker lately. All A+ together: 363, +0.10R. Kept; the Friday live-vs-test check watches it.
**Owner's idea (old low / demand between entry and TP1 pushes price back):** old 12h low/high before TP1 +0.09R (316)
vs path clear +0.19R (47); with 24h: +0.10 vs +0.10. Not consistent in both halves (clear path: older +0.38 / newest
−0.19). Not a rule. The setup already puts TP1 before the next 15m/1H/4H zone. Today's trade looks like normal variance:
~45% of A+ trades lose, many after going in profit first.

## 🧱 Big 4H / Daily arrays before TP1 (studies/htf_arrays.py) · 12 Nov 2026
Owner was right about the 06:30 SELL: it sold INSIDE a 4H bull FVG (3964-3995) and a 1H bull FVG (3957-3995), and price
turned at 3969.04 = the top of a DAILY bull order block (3896-3969.2), $5 before TP1. The bot's zone list only uses zones
up to $20 wide and no Daily ones, so it did not see them.
All 363 replayed A+ (London/NY + Asia): an opposite 4H/Daily zone edge before TP1 in 63 of them: +0.02R (older +0.05 /
newest −0.04) vs clear path +0.12R (+0.13 / +0.08), the same way in both halves. Daily alone: no harm; it is mostly 4H.
Taking TP1 just before that edge (0.1R before it, at least 0.3R from entry): those 63 go from 51% to 71% win, money the
same (about 0R); all A+ 55% -> 58% win. Skipping them: +0.12R a trade but fewer signals.
LIVE (owner wants more signals, not fewer): keep the signal, TP1 just before the big 4H/Daily array (setupidea._htf_edge),
the reason post names the array. With this rule the 12 Nov SELL would have banked TP1 at ~3970 and moved SL to entry.

## 👀 Check the other side before firing + B+ upgraded (studies/opposite_side.py) · 12 Nov 2026
Owner: "check 15m/30m/1H/4H/Daily demand, supply, FVG, OB on the other side before firing; upgrade B+, don't remove it".
583 replayed signals (London/NY + Asia, A+ 363 + B+ 220). Opposite zones on more timeframes = clearer effect:
4H+D < 1H-D < 30m-D < 15m-D. Chosen rule (15m, 30m, 1H, 4H, D, any width): an opposite edge within 0.5R of the entry ->
not sent; otherwise TP1 0.1R before it (min 0.3R).
Study: A+ 281 +0.13R (proven), B+ 122 +0.15R (60% win), together 403, 59% win, +0.13R, t 2.6, proven, +54R in 2 years
vs A+ only as it was this morning 363, +0.10R, +35R. Signals in the way of the entry are the losers' common factor.
**Full replay of the live code (arrays.py + setupidea.py): 369 signals (15/mo), 58% win, +0.15R, t 2.7, older +0.13 /
newest +0.19, TP1 56%, +55R, PROVEN. A+ 249 +0.16R (proven), B+ 120 +0.14R.** B+ back on (BPLUS_SIGNALS default on).
OPPOSITE_CHECK=off turns the check off.

## 🎰 Fun Scalp + other-side check (studies/fun_opposite.py) · 12 Nov 2026
Opposite zones on 15m-D (and 5m-D tried). Live clean-trend fun scalp: 446, 18.6/mo, 59% in profit, +0.17R, +75R total.
- skip if an opposite edge is within 0.5R (15m-D): 369, 15.4/mo, 60%, +0.19R, t 3.4, older +0.10 / newest +0.46, +72R.
- within 0.8R: 13.5/mo, 61%, +0.21R (proven), +67R · within 1R: 12.4/mo +0.20R.
- targets squeezed before the edge: 66% in profit but +0.12R (smaller wins). Adding 5m zones: fewer trades, no better.
- "Fire more": choppy-trend trades lose even with a clear path (242, −0.06R); 4 a day dilutes (+0.07R). No way found to
  fire more AND keep quality: every extra fun scalp found was break-even or worse.
LIVE: clean trend + skip when a 15m-Daily opposite array is within 0.5R (same rule as M15). FUN_OPPOSITE=off undoes it.

## 🎲 Fun Scalp "crazy fire" (studies/fun_opposite.py, CRAZY block) · 12 Nov 2026
Any trend + other-side check, 4 a day: 54/mo, 52% in profit, −0.025R (−33R in 2 years) · 6 a day: 61/mo, −0.03R ·
no filter at all, 4-10 a day: 71-93/mo, −0.02 to −0.04R. More fun scalps = a slow loss (cost $0.40 a trade).
Owner chose TWO TIERS: 🔥 QUALITY (clean trend + other side clear, tested +0.19R) and 🎲 CRAZY (choppy trend, a labelled
gamble), 4 a day in total, counted apart in the live-vs-test post. FUN_CRAZY=off goes back to quality only.

## 📉 CVD divergence as a helper (cvd.py, studies/cvd_confirm.py) · 12 Nov 2026
Owner's idea (CVD Divergence, Exhaustion & Absorption, a TradingView script): our own build from the public description
(delta = volume of up-closing candles minus down-closing ones, CVD reset weekly / daily, swings 5 left / 2 right, EXH and
ABS labels with ATR and CVD-range filters). Kept separate: it never decides a signal.
- On its own: 1,933 labels on 15m in 2 years (~80/month); price went $10 the label's way first 49% (EXH 51%, ABS 48%): coin flip.
- As a helper on the 369 replayed live M15 signals (+0.15R): 16 versions (5m/15m labels, weekly/daily reset, last 2-12 h).
  "Against" (a label the other way) did NOT hurt consistently on 15m; on 5m slightly worse in both halves but tags 30-85%
  of signals, so skipping them would gut the signal.
  Best: 15m, weekly reset, label the same way in the last 2 h: 43 signals, 67% win, +0.33R (older +0.33 / newest +0.35)
  vs +0.15R for all. But it is the best of 16 tries, luck test p = 0.12 vs random picks of 43, quarters mixed: NOT proven.
Decision: no change to any signal. Limitation: delta built from 5m candles (1m not stored); live volume would be COMEX futures.

## ⏳ Wait for 5m confirmation / second chance (studies/m15_ltf_confirm.py) · 12 Nov 2026
Owner, after a morning SELL swept the high, hit the SL, then fell: wait on 5m for a liquidity sweep against the signal
(5m high/low of the last 30-120 min), then a confirmation back the signal's way (MSS = close beyond the last 5m swing
before the sweep extreme; CISD = close beyond the open of the run into the extreme), enter (market or retest), SL beyond
the sweep + 0.1 ATR (max $25), the signal's own TP1/TP2, 8 h, $0.40. 369 replayed live signals (+0.149R, total +55R).
- WAIT on every signal instead of entering: worse (best total ~+25R vs +55R): most winners never come back for a sweep.
- CISD confirmation: mostly negative (14-32% win). MSS: positive in every version.
- The 37 signals that later swept + MSS'd back (60 min liquidity, 4 h): normal entry -0.78R on them, re-entry +0.51R.
- SECOND CHANCE = keep the normal signal AND add a re-entry after sweep + MSS: all 24 versions positive (+0.22 to +1.0R),
  total +55R -> +64 to +88R, ~1-3 a month. But strong on older data (+0.25 to +1.2R) and thin / weaker on the newest 30%
  (3-17 trades, -0.13 to +0.38R). research.judge: only 1 of 6 candidates passes (60 min liq, 6 h, retest: 57 trades, 54%
  win, +0.57R, t 2.35, 6/7 quarters, newest 14 trades +0.07R), and it was picked from 24. Candidate, not proven.
- Same rule on the other signals (studies/second_chance.py, the live functions in second.py): ⚡ Scalp 34 re-entries
  -0.16R (older -0.42), 🎰 🔥 QUALITY 53 -0.06R (older -0.18), 🎲 CRAZY 178 +0.08R / 3 h window 63 +0.21R (t 1.6): not
  proven anywhere. Scalp stops are tight, so their "sweeps" are mostly the move continuing. M15 only.
- Live code replay (studies/second_replay.py: second.main + track.step, clock every 5 min, closed by 24:00 Cambodia,
  no new trade 00-06): 52 re-entries traded (2.2/mo), 54% win, +0.47R, t 2.05, older +0.62 (38) / newest +0.07 (14),
  5 of 7 quarters, judge PROVEN (just), total +24.6R on top of the signal's +55R. 8 expired, 6 missed (TP1 first).
  Bug found while replaying: candle times came in microseconds, not nanoseconds; second.py now converts safely.
Decision (owner, 12 Nov 2026): LIVE as "⏳ SECOND CHANCE · testing" in 📈 Signals for 📈 M15 (setup_idea) signals only:
limit at the MSS level (valid 30 min), SL beyond the sweep, the signal's TP1/TP2, small size 0.25-0.5%, counted apart
(kind "second") and in the Friday live-vs-test post (test: +0.47R / 54%). SECOND_CHANCE=off stops it.

## 🧱 Signal INSIDE an opposite zone (studies/inside_zone.py) · 12 Nov 2026
Owner, after the 12:15 🎲 CRAZY SELL (inside a big demand / HTF bull array) hit its SL: arrays.opposite() reports
`inside` but nothing used it (the 0.5R rule only looks at edges in FRONT of the entry).
- 📈 M15 (369): inside an opposite 15m-D zone 122, 56% win, +0.07R (older +0.03 / newest +0.13) vs not inside 247,
  60%, +0.19R (+0.18 / +0.23): weaker in both halves but still positive. Skipping them: +0.19R a trade but total
  +47R vs +55R (10 instead of 15 a month). Inside 4H/D only: 90, +0.08R; skipping leaves 279, +0.17R, +47R.
- 🎰 🔥 QUALITY: inside is NOT worse (inside 4H/D 48, +0.33R). No rule.
- 🎰 🎲 CRAZY (choppy 4H, other-side check, 4 a day): 927 trades, 49% in profit, **-0.11R, t -3.3: reliably losing**
  (~ -4R a month), inside or not (inside -0.14R, not inside -0.08R). The card's "~break-even in testing" is wrong for
  the choppy-only tier: the -0.03R figure was for ANY trend.
- 🔄 FLIP (owner: inside a bull array, wait for a 5m sweep + MSS up, BUY to the next bear key level; studies/flip_zone.py):
  on the 122 inside signals, 62-72 flips (~3/mo), 47-50% win, -0.03 to -0.07R in all 4 versions, newest -0.10 to -0.20R. Rejected.
- Live-code replay of the M15 signal with the inside block (studies/m15_replay.py): 272 signals (11/mo), +0.17R, older
  +0.18 / newest +0.14, total +45R; with "retry on the next 15m close": 279, +0.15R, newest +0.14, total +43R. Baseline
  369, +0.15R, newest +0.19, total +55R. The study's gain did not survive the full replay (worse on the newest data,
  less total) -> INSIDE_CHECK is OFF by default (code kept, INSIDE_CHECK=on).
Decision (owner, 12 Nov 2026): 🎲 CRAZY fun scalps OFF (FUN_CRAZY=on brings them back); its texts now say it lost
(-0.11R). M15 inside-zone block: not live, failed the replay.

## 📊 Flow verdict for a TradingView panel (studies/flow_verdict.py) · 12 Nov 2026
Owner wants a free TradingView order-flow panel. Verdict = 1h delta, last 30 min delta, price vs session VWAP (2-3 of 3).
At every 5m candle: 3 of 3 agree -> went $10 that way first 51.7% (older 51.9 / newest 51.2), 2 of 3: 50.5% = coin flip.
On the 369 M15 signals the flow agrees with 94% (347, +0.16R) vs against 22 (+0.02R): cannot separate entries.
Decision: flow/CVD only as "info" on any indicator. Next to test: P/b profile (new side vs 4H) + sweep -> 5m MSS as
the confirmation instead of the 15m close at the POC (vp_turn). Pine brief for the private "XAU.KH FLOW" indicator
was given to the owner (built in another chat; check its rules match second.py / research.vp_shape when it comes back).

## 📊 Volume Turn entry: 15m close at the POC vs sweep -> 5m MSS (studies/vp_mss.py) · 12 Nov 2026
Same setup (P/b profile, 4H not agreeing, day < 70%), same exits (2R, 8 h, by 24:00 KH, no entry 00-06), 1-candle latency.
LIVE 15m close at the POC: 122 (5/mo), 46% win, +0.24R, older +0.27 / newest +0.15 (1.5R / 2.5R: +0.23 / +0.28R).
4 MSS versions chosen before running (sweep of the hour's low/high or of VAL/VAH x market or 30-min retest limit):
-0.14 to +0.07R, none positive on both halves, 15 robustness variants -0.21 to +0.07R. The MSS fires in ~200 extra
sessions where the live rule does not trade, and those lose (-0.04 to -0.14R). Rejected: the 15m close stays.

## 📰 Missed breaking news: Trump "we don't need a deal with Iran" (12 Nov 2026, ~20:10 KH, gold -$40)
Why nothing was posted: (1) the daily cap (2) was already used by 14:40 Fed and 19:10 Gaza; (2) no Trump / Iran query or
keyword, so the headline never reached the filter; (3) free rules mode (no AI key) had no rule for "no deal / talks off";
(4) the 19:10 "Israel strikes Gaza hospital despite ceasefire" was tagged as a ceasefire (BEARISH): wrong.
Fix (breaking.py): Trump / Iran / Israel / Russia / China queries and keywords; new "talks_off" rule (direction MIXED);
"despite / violates / breach ceasefire" no longer counts as peace, "strikes" counts as war; ⚡ BIG MOVE post when gold
moves 3x its normal hourly range in an hour ($20+, ~2.6 a week in 2 years) with the likely headlines; after a big move a
big-power headline may go past the 2-a-day cap (max 5).

## 💎 Quality-only signals (studies/quality_filters.py, studies/scalp_exits_quality.py) · 14 Nov 2026
Owner: "when it hits SL the group looks bad quality, I want only the very quality signals; analysis stays as it is".
Pre-set filters, must beat the base on BOTH halves: 1H agrees · Daily agrees · London/NY only · no opposite zone within
1.0R · small stop · A+ only (+ all pairs).
- 📈 M15 (369, 58% win, +0.149R): only "no opposite zone within 1.0R" (and pairs containing it) beat both halves.
  None raised the win rate (all 52-59%). A+ only: newest worse (+0.07). 1H/Daily/session/small stop: worse.
- Live-code replay with OPP_R=1.0 (the live rule was 0.5R): 307 signals (12.8/mo), 57% win, +0.171R, t 2.70,
  older +0.156 / newest +0.215 (both better), 8 of 9 quarters positive (was 6 of 9), total +52.6R vs +55R,
  ~0.8 fewer SL hits a month. PROVEN.
- ⚡ Scalp (230, +0.349R, 44% full SL): no filter cut the SL rate; "no opposite <1R" 144 trades +0.384R but total
  +55R vs +80R. Exits: half 1R + BE cuts full SL 44% -> 39% but halves the profit (+0.18R). Nothing worth changing.
Decision (14 Nov 2026): M15 other-side rule 0.5R -> 1.0R (OPP_R=0.5 brings back the old rule). Scalp unchanged.
Honest note: no tested filter turns 57% into 70%+; SL hits stay normal (about 4 in 10 trades).

## 💎 Fun Scalp quality-only (studies/fun_quality.py) · 14 Nov 2026
Owner: "fewer signals is fine, only quality". 🔥 QUALITY live entries (clean 4H, FVG dip, other side 0.5R), CRAZY off.
- 4 a day (as live): 421 trades (17.5/mo), 58% win, +0.154R, older +0.09 / newest +0.33, total +65R, full SL 40%.
- The day's FIRST setup is the best: max 2 a day 288, 62% win, +0.245R, +71R (judge proven, 8/9 q); max 1 a day 173,
  65% win, +0.311R, +54R, full SL 32% (proven).
- Filters on top (both halves): 1H agrees and Daily agrees help; London/NY only and small stop hurt; 1.0R other side ~0.
- Chosen: max 1 a day + 1H agrees: 127 trades (5.3/mo), 69% win, +0.376R, t 4.04, older +0.31 / newest +0.60 (28),
  7 of 9 quarters, total +48R, PROVEN. (1H + Daily: 98, 70%, +0.42R, 4/mo: almost the same, fewer trades.)
  As tested: if the day's first valid setup has the 1H against it, no fun scalp that day.
Decision (14 Nov 2026): FUN_PER_DAY 4 -> 1, FUN_1H=on. Friday post compares from 14 Nov with +0.38R / 69%.

## 💎 Scalp quality-only (studies/scalp_quality.py) · 14 Nov 2026
Same lever as Fun Scalp. ⚡ wide_scalp (live, up to 2 a day): 230 (9.6/mo), 51% win, +0.349R, total +80R.
First of the day: 131, 53%, +0.381R (older +0.33 / newest +0.55), +50R, proven. First 2: same as live.
1H agrees: 181, +0.367R. First of day + 1H agrees: 104 (4.3/mo), 55% win, +0.437R, older +0.34 / newest +0.81,
7 of 8 quarters, total +45R, PROVEN. About 66 fewer losing trades in 2 years (~2.7 a month), but -35R total.
Decision (owner: "fewer is fine, only quality"): SCALP_MAX_DAY 1 + SCALP_1H on (env vars bring the old rules back).

## 💎💎 Max quality check (studies/max_quality.py) · 14 Nov 2026
Owner: "only quality, I don't care about the amount". Stricter versions vs the rules just made live, must beat them on
BOTH halves with >= 10 newest trades and judge proven:
- 📈 M15 (live 1.0R: 307, 57%, +0.171R): first of the day +0.217R but newest worse (+0.18 vs +0.21); A+ only, 1H,
  Daily, and every pair: worse on older or newest. Win rate stays 54-57% whatever the filter. Nothing passes.
- ⚡ Scalp (live first + 1H: 104, 55%, +0.437R): + Daily 86, +0.449R but older worse; + London/NY worse. Nothing passes.
- 🎰 Fun (live 1 a day + 1H: 69%): + Daily 70% on 98 trades = the same within noise. Not changed.
The rules are now at the limit of what 2 years of data can prove; stricter = luck, not quality.

## ₿ Crypto: do the gold rules work on BTC? (studies/crypto_rules.py, crypto_robust.py) · 14 Nov 2026
Data: Binance USDT-M perpetual 5m (with taker-buy volume), funding and open interest, Jan 2020 - Nov 2026 (~7 years),
free archive data.binance.vision, downloaded in GitHub Actions (.github/workflows/crypto_research.yml). Costs 0.12% of
price per round trip (taker 0.05% x 2 + 0.02% slippage) + the real funding while open. Chosen on BTC, ETH run unchanged.
Gold $ settings converted with the 20-day median daily range. Full tables: studies/CRYPTO_RESULTS.md, CRYPTO_ROBUST.md.

| Test (BTC) | Trades | Avg R | Older / newest | t | Proven | ETH |
|---|---|---|---|---|---|---|
| 💎 4H breakout A+/B+ (gold live rule, intraday) | 300 | +0.01 | +0.06 / -0.11 | 0.2 | no | +0.05, no |
| ⚡ Scalp (gold live rule) | 408 | **-0.38** | -0.30 / -0.60 | -5.8 | no (reliably losing) | -0.17 |
| 📊 Volume turn (gold live rule) | 680 | **-0.39** | -0.38 / -0.41 | -3.7 | no (reliably losing) | -0.22 |
| Breakout + real delta agrees | 285 | +0.03 | +0.09 / -0.12 | 0.4 | no | +0.08, no |
| Funding top 5% -> fade short | 161 | +0.24 | +0.27 / +0.18 | 2.2 | YES | **-0.03; 0 of 81 nearby versions positive on ETH** |
| 🧪 Swing: 4H breakout, clean trend, held 3-7 days | 247 | +0.19 | +0.24 / +0.06 | 1.8 | no | +0.20, t 2.0 |

Why the gold rules fail: crypto fees are ~10x gold's in R. A scalp with a 0.2-0.7% stop pays 0.2-0.6R in fees alone
(gold: $0.40 on a $6 stop = 0.07R). Tight-stop ideas cannot survive taker fees on crypto.
Round 2 (robustness, written before running): swing 72 of 81 nearby settings positive on BTC on both halves (median
+0.16R), 81 of 81 on ETH (+0.21R); with maker fees 79/81 and 81/81. But on BTC: t 1.8-1.9, newest 30% only +0.06R,
2021 and 2025 negative, 15 of 27 quarters positive (judge needs 60%), and most of the profit is longs (+0.29R vs shorts
+0.04R: maybe crypto's long rise). Funding fade: 0 of 81 versions positive on ETH -> rejected as luck (1 pass in 16 tries).
Live feeds from a GitHub runner (studies/crypto_probe.json): Binance futures 451 and Bybit 403 (US block); Bitget, OKX
(funding, open interest, taker volume), Hyperliquid, Coinbase, Deribit, DefiLlama answer.
Decision: NO crypto signal. crypto.py posts a daily BTC map (levels, not forecast) and a Sunday data card in
"Crypto · គ្រីបតូ"; the swing (ER > 0.35, SL 2 x 4H ATR, TP 4R, 5 days, picked on BTC's older 70%) is a silent paper
trade (owner note only, Friday record in Proof) until the live record and a re-test prove it. CRYPTO=off stops it all.

## ₿ ANAJAK lesson rules (RANGES / MARKET STRUCTURE / BOOTCAMP PDFs) · studies/crypto_anajak.py · 14 Nov 2026
Their written rules turned into exact rules before running (their checklist: reward:risk at least 1:2). BTC / ETH,
2020-2026, 0.12% + funding, half at the range middle (eQ) then the other edge.

| Rule | BTC trades | BTC avg R (older / newest) | ETH avg R | Verdict |
|---|---|---|---|---|
| Range deviation, 30 x 4H range (sweep the edge, close back inside) | 866 | -0.17 (-0.12 / -0.27) | -0.03 | loses |
| same + OI did not rise on the sweep ("fakeout") | 324 | -0.14 (-0.13 / -0.16) | +0.05 | no edge |
| Range deviation, 20-day range | 214 | -0.03 (+0.02 / -0.14) | -0.35 (t -2.5) | loses |
| Monday range deviation (Monday high/low, mid as TP1) | 322 | -0.09 (-0.09 / -0.10) | -0.08 | loses |
| Swing breakout WITH volume + delta + OI up | 120 | +0.26 (+0.32 / +0.14) | +0.06 | not proven |
| Swing breakout WITHOUT all three (same years) | 117 | +0.23 (+0.32 / -0.05) | +0.36 | not proven |

Lessons: fading range edges loses on crypto after fees (the breaks are real more often than traps on 4H/1D). The
"volume + delta + OI" confirmation does not separate good breakouts from bad ones (BTC same, ETH the opposite way).
The swing breakout itself stays positive (again), still not proven on BTC. Caveat: these are mechanical versions;
ANAJAK traders add discretion (context, AVWAP bands, fundamentals) that a rule cannot copy. No change: no crypto signal.

## ₿ Trendlines (ANAJAK's main tool) · studies/crypto_trendline.py · 14 Nov 2026
Automatic trendlines without hindsight (last two confirmed rising swing lows / falling swing highs, valid until a close
beyond). Bounce = touch + close back, SL 0.5 ATR past the line; break = first close beyond. TP 3R, 5 / 10 days.

| Rule | BTC trades | BTC avg R (older / newest) | t | ETH avg R (older / newest) |
|---|---|---|---|---|
| 4H trendline bounce | 383 | -0.28 (-0.29 / -0.26) | -3.3 | -0.09 |
| 4H trendline break | 534 | -0.20 (-0.22 / -0.14) | -2.9 | -0.16 |
| Daily trendline bounce | 108 | -0.08 (+0.10 / -0.47) | -0.6 | +0.12 (+0.23 / -0.11) |
| Daily trendline break | 143 | +0.13 (+0.14 / +0.11) | 1.0 | +0.28 (+0.38 / +0.05), t 2.1 |

Same lesson as every crypto test so far: short-timeframe lines and fades lose after fees; slow, higher-timeframe
breaks held for days are positive on both coins but not proven on BTC. No signal. Trendlines are drawn on the map and
can trigger a 📍 update (where price is + if/then), which is information, not a trade.

## 🧭 Bias Flow vs the big trend · studies/biasflow_htf.py · 7 Dec 2026
Owner: a SELL Get-ready fired while D ▲ and H4 ▲ and price went straight up. Replay of biasflow's own rules on 2 years
of spot (Nov 2024 – Dec 2026), causal (trend known only after the candle closes; the alert's trade starts after the bar
that triggered it closes). Stand-in trades: Get ready = limit at the POC, direction = market at the alert close;
SL 1 x ATR(15m), TP 2R, 24h max, 0.30 $ cost.

| Alert | Trades | Avg R (older / newest) | t | +quarters | Proven |
|---|---|---|---|---|---|
| Get ready, all (as live) | 411 | -0.11 (-0.11 / -0.11) | -1.6 | 1 of 9 | no |
| Get ready, with H4 | 261 | -0.11 (-0.08 / -0.20) | -1.3 | 4 of 9 | no |
| Get ready, all 3 pairs | 164 | -0.05 (+0.04 / -0.30) | -0.5 | 4 of 8 | no |
| Direction, all (as live) | 981 | -0.04 | -1.0 | 2 of 9 | no |
| Direction, AGAINST H4 | 445 | -0.07 | -1.1 | 0 of 9 | no |
| Direction, all 3 pairs | 320 | -0.01 | -0.1 | 5 of 9 | no |

(A first run showed +0.27R for Get ready: it entered on the touch bar before the alert could exist. Fixed; the edge vanished.)
Decision (owner said build): D + H4 pick the side. Direction posts only WITH it, ⏸ "pullback, wait" when H1+M15 turn
against it, nothing when D/H4 are mixed; Get ready only with the big side; the unproven coach "Ready plan" removed.
New 🧭 Compass card 15 min before each killzone (big trend · news · crowd · verdict). None of this is a proven edge:
it keeps members off the side the replay shows is worst. Next: the full 5m entry (sweep -> CISD -> FVG).

### Step 3 (5m sweep -> CISD -> FVG after Get ready) and the Compass side · 7 Dec 2026
5m entry (sweep of the prior 30 min extreme -> close beyond the sweep candle -> FVG -> limit at its middle, SL beyond
the sweep, TP 2R, skip if SL > 2 ATR15): all 70 trades -0.04R, with H4 46 trades -0.22R, all 3 pairs 26 trades -0.13R.
Too few trades and negative: NOT proven. Get ready stays a reminder with "small size, not proven".
Compass side (studies/compass_side.py, 1,078 killzone starts): with the D+H4 side price moved the right way 53% (4h) /
54% (24h), +0.94 ATR avg over 24h (older +1.15 / newest +0.44), t 2.9 (overlapping windows inflate it). Almost all of
it is the BUY side (57%, +1.55 ATR) in gold's 2024-26 rise; the SELL side was a coin flip (49%, +0.01).
Verdict: the big-trend side is a mild help ("don't fight the trend"), not a timing edge. Shown as context only.

### Which timeframes make the bias? · studies/bias_compare.py · 7 Dec 2026
1,078 killzone starts (Nov 2024 – Dec 2026). Right = price moved the bias way over 24h.
| Bias | has a side | right 4h / 24h | avg 24h (older / newest) | flips/week |
|---|---|---|---|---|
| D+H4 (was live) | 58% | 53% / 54% | +0.94 ATR (+1.15 / +0.44) | 0.1 |
| H4+H1 | 64% | 54% / 54% | +1.01 (+1.39 / +0.04) | 0.9 |
| **D+H4+H1** | 38% | **56% / 56%** | **+1.40 (+1.80 / +0.41)** | 0.1 |
| H4 only | 100% | 52% / 52% | +0.64 | 0.9 |
(Weekly variants were dropped: the weekly series in this script is not trustworthy yet.) SELL side ~49% in every version.
Built (owner: "best version, no alert that says buy then sell"): bias = D+H4+H1. Posts only when the bias starts
(🟢/🔴), pauses (⏸ H1 pullback, D+H4 still hold: never the other way) or ends (⛔). 👀 Get ready only with the bias
and only if that killzone's 🧭 Compass did not say stay out. Replay 23 Nov–5 Dec: 3 bias posts, 4 pauses, 0 flips.

### Live H1 (turns on the 15m close) · 9 Dec 2026
Owner: "15m and 1h work, make it flexible, not after the price already moved". H1 now flips when a 15m close breaks the
last confirmed H1 swing (no wait for the hour). studies/bias_compare.py: D+H4+H1 live = right 56% (4h) / 57% (24h),
+1.38 ATR (older +1.74 / newest +0.48), 0.1 flips/week vs closed-H1 56% / 56%, +1.40. Same quality, earlier. Kept.
Bias posts add 🏃 Late when price is already > 1 x ATR(H1) past the swing that turned (don't chase).
"WHY THIS BUY/SELL" setup reasons that match the bias now go to 🧭 Alerts; against the bias they stay in Setup reason.

## 🟢🔴 Owner's TradingView indicator "Gold Order Flow - Intraday", main signal (goldof.py) · 25 Dec 2026
Rebuilt rule by rule (5m, candle-shape volume, default settings). 2 years of spot (Nov 2024 – Dec 2026), entry at the close, $0.40 cost.
- As in TradingView (1R target, ends when price closes across VWAP): 1,494 signals (13 a week), 36% in profit, raw 0.00R, net −0.06R (t −3.3; older −0.09 / newest 0.00).
- ★ Combo (at a block): 455, 40%, −0.03R. VWAP only: 1,039, −0.08R. London 13:30-16:00 −0.12R, New York −0.12R, Asia −0.02R.
- 108 versions (trend filter x session x target 1-3R): median −0.02R, best t 1.9: nothing proven. With D+4H+1H, 1R: 332, 52%, −0.01R = break-even.
- Live volume is ~10 min late, so the newest candle uses an estimate; need_d 2.2 gives the same count, about 70% the same signals, same result.
Decision (owner asked for it): live in its own topic with the honest numbers in the pinned intro; every result kept in goldof_state.json.
- Exact live rule (estimated volume, 1R or wrong level or 3 h, one at a time): 1,281 signals, 11.5 a week, 51% win, raw +0.02R, net −0.04R.
