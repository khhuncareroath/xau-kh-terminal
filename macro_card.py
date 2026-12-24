"""🧠 Macro Outlook scorecard: the owner's Gold Macro Bot Brain, Part 5 (24 Dec 2026).

Each driver gets a score from -2 (bad for gold) to +2 (good). The weights change with the horizon; the weighted total
gives the bias. The weights are a starting heuristic, not a tested model.
make(outlook, path) draws the picture; totals(scores) returns {horizon: (total, bias, conviction)}."""
from signal_card import BG, CARD, DN, INK, MUT, UP, _fonts

HORIZONS = ["1 week", "1 month", "3 months", "6 months", "12+ months"]
DRIVERS = {   # key: (name, weight % per horizon)
    "fed": ("Fed expectations", (25, 25, 20, 15, 10)),
    "yields": ("Yields", (20, 20, 15, 10, 5)),
    "dollar": ("US dollar", (15, 15, 10, 10, 10)),
    "cycle": ("Inflation and growth", (10, 10, 15, 15, 10)),
    "central_banks": ("Central-bank buying", (0, 5, 10, 15, 25)),
    "flows": ("ETFs and funds", (10, 10, 10, 10, 5)),
    "physical": ("China and India demand", (0, 5, 5, 5, 10)),
    "fear": ("Fear and trust", (15, 10, 10, 15, 20)),
    "cross": ("Silver and miners", (5, 0, 5, 5, 5)),
}


def totals(scores):
    out = {}
    for i, h in enumerate(HORIZONS):
        t = sum(scores[k] * w[i] for k, (_, w) in DRIVERS.items()) / 100
        against = sum(1 for k, (_, w) in DRIVERS.items() if w[i] and scores[k] * t < 0)
        bias = ("Bullish" if t >= 1 else "Leaning bullish" if t >= .4 else "Neutral" if t > -.4 else
                "Leaning bearish" if t > -1 else "Bearish")
        out[h] = (round(t, 2), bias, "low" if abs(t) < .4 else "medium" if abs(t) < 1 or against >= 2 else "high")
    return out


def caption(o):
    t = totals(o["scores"])
    ic = lambda b: "🟢" if "ull" in b else "🔴" if "ear" in b else "⚪"
    return f"🧠 <b>MACRO OUTLOOK · {o['id']}</b>\n" + "\n".join(f"{ic(b)} {h}: <b>{b}</b> ({v:+.2f})" for h, (v, b, _) in t.items())


def make(o, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch
    plt.rcParams["font.family"] = _fonts()
    fig = plt.figure(figsize=(8, 10), dpi=130, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 80); ax.set_ylim(100, 0); ax.axis("off")
    box = lambda x, y, w, h, c: ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.6", fc=c, ec="none"))
    tx = lambda x, y, s, c=INK, fs=13, w="medium", ha="left": ax.text(x, y, s, color=c, fontsize=fs, fontweight=w, ha=ha, va="center")
    col = lambda v, lim=0.0: UP if v > lim else DN if v < -lim else MUT
    tx(5, 6, "Gold macro outlook", fs=24, w="bold")
    tx(75, 6, f"{o['id']} · ${o['price']:,.0f}", MUT, 13, ha="right")
    box(4, 11, 72, 38, CARD)
    for i, (h, (v, b, conv)) in enumerate(totals(o["scores"]).items()):
        y = 16 + i * 7
        tx(8, y, h, fs=15)
        tx(31, y, b, INK if "eutral" in b else col(v), 15, "bold")
        tx(72, y, f"{v:+.2f}", col(v, .4), 15, "bold", "right")
        if i:
            ax.plot([8, 72], [y - 3.5] * 2, color=BG, lw=1.5)
    box(4, 52, 72, 41, CARD)
    for i, (k, (name, _)) in enumerate(DRIVERS.items()):
        y, v = 56 + i * 4.1, o["scores"][k]
        tx(8, y, name, fs=12.5)
        ax.plot([54, 54], [y - 1.7, y + 1.7], color=MUT, lw=1)
        if v:
            ax.barh(y, v * 6.5, left=54, height=2, color=col(v))
        tx(72, y, f"{v:+d}" if v else "0", col(v), 12.5, "bold", "right")
    tx(5, 96.5, "Driver scores: -2 bad for gold, +2 good. A rule of thumb, not a tested model. Education only.", MUT, 10)
    fig.savefig(path, facecolor=BG); plt.close(fig)
    return path
