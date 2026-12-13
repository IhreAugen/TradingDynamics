"""Recreate the intraday example in RESEARCH_PLAN.md from the saved event trace."""
import csv
from datetime import datetime, timedelta
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
from matplotlib import font_manager, pyplot as plt

HERE = Path(__file__).resolve().parent
CSV = HERE.parent / "dyn" / "output" / "first.csv"
FONTS = ["Noto Sans CJK SC", "Noto Sans CJK JP", "Source Han Sans SC",
         "PingFang SC", "Microsoft YaHei", "SimHei"]


def draw():
    fonts = {f.name for f in font_manager.fontManager.ttflist}
    font = next((name for name in FONTS if name in fonts), None)
    if not font:
        raise RuntimeError("Install Noto Sans CJK to render Chinese labels.")
    with CSV.open(encoding="utf-8", newline="") as f:
        rows = {int(r["lag"]): r for r in csv.DictReader(f) if r["symbol"] == "SOL"}
    # Each source timestamp marks the start of a minute. Plot the close at its end.
    anchor = datetime.fromisoformat(rows[-1]["t_utc"])
    assert anchor == datetime(2026, 5, 1, 0, 50)
    start = anchor + timedelta(hours=8)
    lags = list(range(-5, 16))
    assert all(datetime.fromisoformat(rows[j]["minute_utc"]) ==
               anchor + timedelta(minutes=j) for j in lags)
    prices = [float(rows[j]["perp_close"]) for j in lags]
    pressure = [float(rows[j]["perp_flow"]) * 100 for j in lags]

    ink, dim, grid = "#17374D", "#476171", "#DCE5E9"
    buy, sell = "#087F73", "#C2542F"
    mpl.rcParams.update({"font.family": font, "font.size": 12,
                         "text.color": ink, "xtick.color": dim, "ytick.color": dim})
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(10.2, 5.4), sharex=True,
                                      gridspec_kw={"height_ratios": [1.15, 1]})
    fig.subplots_adjust(left=.09, right=.95, top=.785, bottom=.105, hspace=.34)
    fig.text(.035, .926, "SOL 永续合约", weight="bold", fontsize=17)
    fig.text(.963, .93, f"{start:%Y-%m-%d}   ·   北京时间", ha="right", color=dim)
    for ax in (top, bottom):
        ax.set_xlim(-5, 16)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color=grid, linewidth=.8)
        ax.spines[:].set_visible(False)
        ax.tick_params(axis="both", length=0, pad=6, labelsize=11)
        ax.axvspan(-1, 0, color="#FFE8D8", linewidth=0, zorder=0)
        ax.axvspan(0, 1, color="#EEF1F5", linewidth=0, zorder=0)
        ax.axvline(0, color=sell, lw=1, ls="--")
        ax.axvline(1, color="#8398A7", lw=1, ls="--")
    top.set_title("分钟收盘价（USDT）", loc="left", fontsize=12, pad=9)
    top.text(.238, 1.08, "08:50 信号可见", transform=top.transAxes, color=sell)
    top.text(.67, 1.08, "08:51 — 09:06   预测窗口", transform=top.transAxes,
             color=ink, ha="center")
    top.set_ylim(83.07, 83.38)
    top.set_yticks([83.1, 83.2, 83.3])
    top.ticklabel_format(axis="y", useOffset=False)
    top.plot([j + 1 for j in lags], prices, marker="o", ms=4, color=ink, lw=2)
    top.scatter([0], [prices[4]], color=sell, s=48, zorder=4)
    top.annotate(f"{prices[4]:.2f}", (0, prices[4]), xytext=(-10, -21),
                 textcoords="offset points", color=sell, ha="right")
    bottom.set_title("每分钟净买压", loc="left", fontsize=12, pad=9)
    bottom.text(.98, 1.08, "正值为主动买入占优，负值为主动卖出占优",
                transform=bottom.transAxes, ha="right", fontsize=10.5, color=dim)
    bottom.set_ylim(-112, 98)
    bottom.set_yticks([-80, 0, 80], ["−80%", "0", "+80%"])
    bottom.axhline(0, color="#728D9B", lw=.9)
    bottom.bar([j + .5 for j in lags], pressure, width=.72,
               color=[buy if x > 0 else sell for x in pressure])
    bottom.text(-.5, -94, f"{pressure[4]:.1f}%".replace("-", "−"),
                color=sell, weight="bold", ha="center", fontsize=11)
    ticks = [-5, 0, 5, 10, 16]
    bottom.set_xticks(ticks, [(start + timedelta(minutes=j)).strftime("%H:%M") for j in ticks])
    fig.savefig(HERE / "sol-window.png", dpi=175, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    draw()
