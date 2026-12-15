"""Rebuild the figure from rounded measurements. Requires matplotlib."""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def main():
    root = Path(__file__).resolve().parents[1]
    with (root / "eval/tts_summary.csv").open(encoding="utf-8") as file:
        data = list(csv.DictReader(file))
    labels = [r["mode"] for r in data]
    ink, gray, accent, normal = "#152C44", "#415D75", "#007769", "#7796BD"
    fig, grid = plt.subplots(2, 2, figsize=(13, 8.5))
    fig.subplots_adjust(
        left=0.06, right=0.965, bottom=0.155, top=0.79, hspace=0.58, wspace=0.12
    )
    fig.text(
        0.06,
        0.917,
        "Потоковый синтез речи под нагрузкой",
        color=ink,
        weight="bold",
        fontsize=24,
    )
    fig.text(
        0.06,
        0.86,
        "Пять режимов в порядке роста нагрузки. За 100 принят индекс в выбранном режиме B.",
        color=gray,
        fontsize=14,
    )
    specs = [
        ("Пропускная способность, индекс", "throughput_index", 126, 1),
        ("Время до первого аудио, p99, индекс", "ttfa_p99_index", 169, 1),
        ("Отношение времени запроса к длине аудио, p99", "rtf_p99", 1.28, 3),
        ("Интервалы с нехваткой аудио, %", "underrun_pct", 9.0, 2),
    ]
    for ax, (title, key, upper, digits) in zip(grid.flat, specs):
        values = [float(r[key]) for r in data]
        colors = [accent if k == "B" else normal for k in labels]
        ax.bar(labels, values, width=0.63, color=colors)
        ax.set_title(title, fontsize=12.8, weight="bold", color=ink, loc="left", pad=6)
        ax.set_ylim(0, upper)
        ax.set_yticks([])
        ax.spines[:].set_visible(False)
        ax.axhline(0, color=gray, lw=0.9)
        ax.tick_params(length=0, pad=6, labelsize=12, colors=gray)
        for i, v in enumerate(values):
            color = accent if labels[i] == "B" else ink
            ax.text(
                i,
                v + 0.027 * upper,
                f"{v:.{digits}f}".replace(".", ","),
                ha="center",
                color=color,
                fontsize=12,
                weight="bold",
            )
    fig.text(
        0.06,
        0.054,
        "Между B и C изменились условия теста. Значения показывают результаты режимов в целом.",
        color=gray,
        fontsize=12,
    )
    out = root / "docs/figures/tts-summary.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
