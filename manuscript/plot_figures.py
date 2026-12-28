"""Generate all five manuscript figures from the archived measurements and layouts."""
import csv
import json
import math
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
from matplotlib import font_manager
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
import numpy as np

MS = Path(__file__).resolve().parent
CODE = MS.parent / "code"
OUT = MS / "figures"
OUT.mkdir(exist_ok=True)
NAVY, BLUE, GOLD, MUTE, RULE = "#172D48", "#12617F", "#AD551D", "#667B91", "#D5DFE6"
fonts = {item.name for item in font_manager.fontManager.ttflist}
cn = next((n for n in ["Hiragino Sans GB", "Noto Sans CJK SC", "Source Han Sans SC", "Microsoft YaHei",
                       "PingFang SC", "WenQuanYi Zen Hei"] if n in fonts), None)
if not cn:
    raise RuntimeError("Install a Simplified Chinese font, e.g. Noto Sans CJK SC")
mpl.rcParams.update({"font.family": [cn, "DejaVu Sans"], "font.size": 9.0,
                     "text.color": NAVY, "ytick.color": MUTE, "xtick.color": MUTE,
                     "axes.labelcolor": MUTE, "axes.titlecolor": NAVY, "axes.titlesize": 10,
                     "axes.unicode_minus": False, "axes.edgecolor": RULE})


def data(rel):
    return json.loads((CODE / rel).read_bytes())


def table(rel):
    with (CODE / rel).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def save(fig, name):
    fig.savefig(OUT / name, dpi=300, facecolor="white")
    plt.close(fig)


def clean(ax, axis="y"):
    ax.set_axisbelow(True)
    ax.grid(axis=axis, color=RULE, linewidth=.5, linestyle=(0, (3, 3)))
    ax.tick_params(length=0, pad=5, labelsize=8.4)
    for edge in ax.spines.values():
        edge.set_visible(False)


def geometry():
    prior = data("shape_packing/prior_94_L_in_L.json")
    updated = data("shape_packing/inputs/94_L_in_L.json")
    base = np.array([[-5, -5], [7, -5], [7, 1], [1, 1], [1, 7], [-5, 7]]) / 6
    fig, axes = plt.subplots(1, 2, figsize=(7.1, 2.96))
    panels = [(prior["best_s"], prior["coordinates"], "原公开布局", "#7A90A4"),
              (updated["final_metric"], updated["values"], "整数格铺法", BLUE)]
    for ax, (s, coords, title, color) in zip(axes, panels):
        ax.add_patch(Polygon(base*s, fc="#EAF0F4", ec="none"))
        if ax is axes[1]:
            ax.add_patch(Polygon(base*prior["best_s"], ec=MUTE, fill=False, lw=.85, ls=(0, (3, 3))))
        triples = np.reshape(coords, (94, 3))
        for cx, cy, a in triples:
            c, t = math.cos(a), math.sin(a)
            tile = base @ [[c, t], [-t, c]] + [cx, cy]
            ax.add_patch(Polygon(tile, fc=color, ec="white", lw=.45))
        ax.add_patch(Polygon(base*s, ec=NAVY, fill=False, lw=.85))
        ax.set(xlim=(-9.7, 13.4), ylim=(-9.7, 13.4), aspect="equal")
        ax.axis("off")
        ax.set_title(f"{title}    s = {s:.5f}", pad=5)
    fig.subplots_adjust(left=.04, right=.96, top=.89, bottom=.015, wspace=.08)
    save(fig, "fig1_shape94.png")


def controls():
    rep = data("openml/controls/report.json")
    ctrl = data("openml/controls/controls.json")
    gains = rep["against_public"]["fold_gain"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.3, 2.12), gridspec_kw={"width_ratios": [1.05, 1]})
    clean(a)
    clean(b, "x")
    x = np.arange(1, 11)
    a.bar(x, gains, width=.62, color=BLUE)
    a.set(xticks=x, ylim=(0, 60), yticks=[0, 20, 40, 60])
    for i, gain in zip(x, gains):
        a.text(i, gain + 1, str(gain), ha="center", va="bottom", fontsize=8.2)
    a.set_title("A    各测试折净增的正确预测数", loc="left", pad=10)
    values = [ctrl["training_labels"]["pooled"], ctrl["link_order"]["pooled"],
              rep["prior_public_hard_accuracy"], rep["metrics"]["pooled"]]
    b.barh(range(4), values, height=.50, color=[MUTE, MUTE, GOLD, BLUE])
    b.set(yticks=range(4), yticklabels=["置换标签", "打乱顺序", "原最佳", "原始顺序"],
          xticks=[0, .5, 1], xticklabels=["0", "50%", "100%"], xlim=(0, 1.19))
    for i, v in enumerate(values):
        b.text(v+.022, i, f"{v:.2%}", va="center", fontsize=8.5)
    b.set_title("B    8,192 条样本的合并准确率", loc="left", pad=10)
    fig.subplots_adjust(left=.052, right=.984, top=.79, bottom=.175, wspace=.38)
    save(fig, "fig2_kin8nm.png")


def points():
    fig, axes = plt.subplots(1, 3, figsize=(7.32, 2.53))
    for ax, (d, n) in zip(axes, [(4, 32), (8, 24), (8, 32)]):
        points = np.array(data(f"minmax/answers/p59-d{d}-n{n}-v1.json")["points"], dtype=float)
        assert points.shape == (n, d)
        ticks = [0, .25, .5, .75, 1]
        ax.set(xlim=(0, 1), ylim=(0, 1), xticks=ticks, yticks=ticks, aspect="equal")
        ax.set_axisbelow(True)
        ax.grid(color=RULE, lw=.6, zorder=0)
        ax.tick_params(labelsize=7.6, length=0, pad=4)
        ax.scatter(*points[:, :2].T, s=19, color=BLUE, edgecolors="white", linewidths=.45, zorder=3)
        ax.set_title(f"{d} 维，{n} 个点", pad=8)
    fig.subplots_adjust(left=.062, right=.978, top=.85, bottom=.14, wspace=.36)
    save(fig, "fig3_points.png")


def packing():
    rows = table("shape_packing/area.tsv")
    labels = ["grid.py 基线", "网格或重复铺法", "未注明方法", "多智能体搜索"]
    groups = ["grid.py", "grid/rep-tile", "no source note", "other attribution"]
    fig, ax = plt.subplots(figsize=(7.36, 2.36))
    clean(ax, "x")
    rng = np.random.default_rng(217)
    ticks = []
    for i, (label, key) in enumerate(zip(labels, groups)):
        values = np.array([float(r["public_improvement_pct"]) for r in rows if r["source_category"] == key])
        ticks.append(f"{label}   ({len(values)})")
        ax.scatter(values, i + rng.uniform(-.20, .20, len(values)), s=12, facecolor=BLUE, alpha=.58, lw=0)
        med = float(np.median(values))
        ax.plot([med, med], [i-.30, i+.30], lw=2, color=GOLD)
        ax.text(55, i, f"{med:.2f}%", ha="left", va="center", color=GOLD, fontsize=9.4)
    ax.set(yticks=range(4), yticklabels=ticks, xlim=(-.3, 62), xticks=np.arange(0, 51, 10),
           xticklabels=[f"{i}%" for i in range(0, 51, 10)], ylim=(3.55, -.55))
    ax.text(55, -.75, "中位数", va="center", color=GOLD)
    ax.text(0, -.75, "相对原纪录的尺度降幅", va="center")
    fig.subplots_adjust(left=.232, right=.985, top=.84, bottom=.16)
    save(fig, "fig4_reductions.png")


def alps():
    submissions = data("alps_bench/receipts/alps-public-leaderboard-20763.json")["submissions"]
    scores = {s["id"]: {m["column_key"]: float(m["score"]) for m in s["scores"]} for s in submissions}
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.35, 2.32), gridspec_kw={"width_ratios": [1.20, 1]})
    clean(a)
    clean(b)
    x = np.arange(3)
    for run, dx, col, label in [(1046763, -.18, "#8499AC", "CANDO"), (1169501, .18, BLUE, "本文方案")]:
        y = [scores[run][k] for k in ("agg", "cs", "re")]
        bars = a.bar(x+dx, y, width=.33, color=col, label=label)
        a.bar_label(bars, fmt="%.3f", padding=1.4, fontsize=7.6)
    a.set(xticks=x, xticklabels=["AGG", "CS", "RE"], yticks=[0, .5, 1], ylim=(0, 1.30))
    a.legend(loc="upper center", ncol=2, frameon=False, fontsize=8.1, bbox_to_anchor=(.5, 1.10))
    a.set_title("A    隐藏测试集的公开评分", loc="left", pad=18)
    pairs = table("alps_bench/validation_pairs.tsv")
    gains = sorted(float(r["selected_agg"]) - float(r["first_agg"]) for r in pairs)
    y = [v for v in gains if v > 0]
    b.bar(np.arange(1, len(y)+1), y, width=.74, color=BLUE)
    b.set(xticks=[1,5,9,13,17], ylim=(0, 1), yticks=[0, .5, 1])
    b.set_title("B    验证集上得分提高的 17 例", loc="left", pad=18)
    b.text(.01, 1.04, "AGG 增量，按从小到大排列", transform=b.transAxes, color=MUTE, fontsize=8.2)
    fig.subplots_adjust(left=.065, right=.99, top=.768, bottom=.165, wspace=.26)
    save(fig, "fig5_alps.png")


if __name__ == "__main__":
    geometry()
    controls()
    points()
    packing()
    alps()
