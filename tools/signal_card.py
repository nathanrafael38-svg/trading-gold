"""Render a XAUUSD signal card PNG from a JSON spec.

Usage: python3 tools/signal_card.py spec.json out.png

spec = {
  "title": "XAUUSD Scalping London", "time": "2026-11-04 10:03 WIB",
  "price": 3927.7, "source": "FXEmpire 03:03 UTC", "valid_until": "17:00 WIB",
  "bias": "Bearish", "note": "Skema level dari data analis, bukan candle.",
  "levels": [{"price": 3936.6, "label": "Pivot"}],
  "signals": [{"side": "SELL", "zone": [3939, 3942], "entry": 3939, "sl": 3944,
               "tp": [3934, 3929], "trigger": "...", "lot": "0.04", "score": "4/5"}]
}
Pip convention: 1 pip = $0.10 on gold (50 pips = $5).
"""
import json, sys, textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

PIP = 0.10
GREEN, RED, GREY, BLUE = "#1a9e5a", "#d23c3c", "#8a8f98", "#2f6fdb"


def pips(a, b):
    return round(abs(a - b) / PIP)


def main(spec_path, out_path):
    s = json.load(open(spec_path))
    sigs = s["signals"]
    prices = [s["price"]] + [l["price"] for l in s.get("levels", [])]
    for g in sigs:
        prices += list(g["zone"]) + [g["entry"], g["sl"]] + list(g["tp"])
    lo, hi = min(prices), max(prices)
    pad = (hi - lo) * 0.08 + 1

    fig = plt.figure(figsize=(11, 7.5), dpi=150, facecolor="white")
    ax = fig.add_axes([0.06, 0.08, 0.50, 0.80])
    ax.set_ylim(lo - pad, hi + pad)
    ax.set_xlim(0, 10)
    ax.set_xticks([])
    ax.yaxis.tick_right()
    ax.grid(axis="y", color="#eee")
    for sp in ("top", "left", "bottom"):
        ax.spines[sp].set_visible(False)

    for l in s.get("levels", []):
        ax.axhline(l["price"], color=GREY, lw=0.8, ls=":")
        ax.text(0.1, l["price"], f'{l["label"]} {l["price"]:.1f}', va="bottom", fontsize=8, color=GREY)

    for i, g in enumerate(sigs):
        c = GREEN if g["side"].upper() == "BUY" else RED
        x0 = 2.0 + i * 3.6
        z0, z1 = sorted(g["zone"])
        ax.add_patch(Rectangle((0, z0), 10, z1 - z0, color=c, alpha=0.15, lw=0))
        ax.text(9.9, z1, f'Zona {g["side"]} {z0:.0f}-{z1:.0f}', ha="right", va="bottom", fontsize=8, color=c, weight="bold")
        ax.plot([x0, x0 + 3], [g["entry"]] * 2, color=BLUE, lw=2)
        ax.text(x0 + 3.05, g["entry"], f'Entry {g["entry"]:.0f}', va="center", fontsize=8, color=BLUE)
        ax.plot([x0, x0 + 3], [g["sl"]] * 2, color=RED, lw=2)
        ax.text(x0 + 3.05, g["sl"], f'SL {g["sl"]:.0f}', va="center", fontsize=8, color=RED)
        for k, tp in enumerate(g["tp"], 1):
            ax.plot([x0, x0 + 3], [tp] * 2, color=GREEN, lw=2)
            ax.text(x0 + 3.05, tp, f'TP{k} {tp:.0f}', va="center", fontsize=8, color=GREEN)
        ax.annotate("", xy=(x0 + 1.5, g["tp"][-1]), xytext=(x0 + 1.5, g["entry"]),
                    arrowprops=dict(arrowstyle="->", color=c, lw=1.5))

    ax.axhline(s["price"], color="black", lw=1.2)
    ax.text(0.1, s["price"], f'Harga {s["price"]:.1f}', va="bottom", fontsize=9, weight="bold")

    fig.text(0.06, 0.94, s["title"], fontsize=15, weight="bold")
    fig.text(0.06, 0.905, f'{s["time"]}  |  sumber: {s["source"]}  |  berlaku s/d {s["valid_until"]}', fontsize=8.5, color="#555")
    fig.text(0.06, 0.03, s.get("note", ""), fontsize=7.5, color="#888", style="italic")

    y = 0.86
    for ln in textwrap.wrap(f'Bias: {s["bias"]}', 52):
        fig.text(0.62, y, ln, fontsize=10, weight="bold")
        y -= 0.035
    y -= 0.02
    for i, g in enumerate(sigs, 1):
        c = GREEN if g["side"].upper() == "BUY" else RED
        z0, z1 = sorted(g["zone"])
        lines = [
            (f'{i}. {g["side"].upper()} {g.get("type", "setelah konfirmasi M5")}  (skor {g["score"]}, lot {g["lot"]})', c, 11, "bold"),
            (f'Area entry: {z0:.0f} - {z1:.0f}  (entry ~{g["entry"]:.0f})', "black", 9.5, "normal"),
        ]
        for k, tp in enumerate(g["tp"], 1):
            lines.append((f'TP{k}: {tp:.0f}  (+{pips(tp, g["entry"])} pips)', GREEN, 9.5, "normal"))
        lines.append((f'SL: {g["sl"]:.0f}  (-{pips(g["sl"], g["entry"])} pips)', RED, 9.5, "normal"))
        for ln in textwrap.wrap(f'Trigger: {g["trigger"]}', 60):
            lines.append((ln, "#444", 8.5, "normal"))
        for text, col, size, w in lines:
            fig.text(0.62, y, text, fontsize=size, color=col, weight=w, wrap=True)
            y -= 0.04 if size >= 9.5 else 0.03
        y -= 0.03
    fig.savefig(out_path, facecolor="white")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
