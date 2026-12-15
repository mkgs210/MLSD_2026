"""Rebuild the figure from the reported aggregate TTS measurements."""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter


def main():
    root = Path(__file__).resolve().parents[1]
    with (root / "eval/tts_summary.csv").open(encoding="utf-8") as file:
        data = list(csv.DictReader(file))

    def values(field):
        return [float(row[field]) for row in data]

    x = values("concurrency")
    pivot = x.index(52)
    fig, grid = plt.subplots(2, 2, figsize=(14, 9.2))
    fig.subplots_adjust(
        left=0.07, right=0.965, bottom=0.145, top=0.80, hspace=0.51, wspace=0.16
    )
    ink, gray, blue, teal, orange = (
        "#122944",
        "#496075",
        "#2555B5",
        "#007968",
        "#B74422",
    )
    fig.text(
        0.07,
        0.928,
        "Потоковый синтез речи на NVIDIA RTX 4090",
        fontsize=24,
        weight="bold",
        color=ink,
    )
    fig.text(
        0.07,
        0.878,
        "48 ГБ видеопамяти     /     Одна реплика TTS     /     Кольцами выделены измерения при 48 параллельных запросах",
        fontsize=14,
        color=gray,
    )
    panels = [
        (
            "Время до первого аудио (TTFA), мс",
            "ttfa",
            (75, 570),
            [100, 200, 300, 400, 500],
        ),
        ("RTF с учётом ожидания первого аудио", "rtf", (0.4, 1.14), [0.4, 0.6, 0.8, 1]),
        ("Пропускная способность (RPS)", "rps", (7.2, 9), [7.2, 7.6, 8, 8.4, 8.8]),
        ("Интервалы с нехваткой аудио, %", "underrun_pct", (-0.45, 9), [0, 2, 4, 6, 8]),
    ]
    for ax, (title, key, limits, ticks) in zip(grid.flat, panels):
        ax.set_title(title, fontsize=14, weight="bold", color=ink, loc="left", pad=12)
        ax.set(xlim=(30.8, 65.3), ylim=limits, xticks=x, yticks=ticks)
        ax.yaxis.set_major_formatter(
            FuncFormatter(lambda n, _: f"{n:g}".replace(".", ","))
        )
        ax.tick_params(length=0, pad=6, labelsize=11, colors=gray)
        ax.spines[:].set_visible(False)
        ax.axvspan(50, 65.3, color="#F1F4F9", zorder=-2)
        ax.axvline(48, color="#8198AE", lw=1.2, ls=":")
        ax.grid(axis="y", color="#DAE3EC", lw=0.9)
        if key == "rtf":
            ax.axhline(1, color=orange, ls="--", lw=1.4)
        if key in ("ttfa", "rtf"):
            unit = "_ms" if key == "ttfa" else ""
            series = [
                (key + "_p50" + unit, teal, "p50"),
                (key + "_p99" + unit, blue, "p99"),
            ]
        else:
            series = [(key, orange if key == "underrun_pct" else blue, None)]
        for field, color, label in series:
            y = values(field)
            for start, end in [(0, pivot), (pivot, len(x))]:
                ax.plot(
                    x[start:end],
                    y[start:end],
                    color=color,
                    lw=2.3,
                    marker="o",
                    ms=6,
                    label=label if start == 0 else None,
                )
            idx = x.index(48)
            ax.scatter(
                [48], [y[idx]], s=110, color="white", edgecolor=color, lw=2.4, zorder=5
            )
            val = (
                f"{y[idx]:.0f}"
                if key == "ttfa"
                else f"{y[idx]:.3f}"
                if key == "rtf"
                else f"{y[idx]:.2f}"
            )
            ax.annotate(
                val.replace(".", ","),
                (48, y[idx]),
                xytext=(-5, -19 if field == "rtf_p50" else 13),
                textcoords="offset points",
                ha="right",
                color=color,
                fontsize=11,
                weight="bold",
            )
        if len(series) == 2:
            ax.legend(
                frameon=False, ncol=2, loc="upper left", fontsize=11, borderpad=0.1
            )
    fig.text(
        0.515,
        0.071,
        "Число параллельных запросов TTS",
        fontsize=14,
        ha="center",
        color=ink,
    )
    fig.text(
        0.515,
        0.026,
        "Фон разделяет две серии с разными настройками сервиса. Пунктир на графике RTF отмечает границу реального времени.",
        fontsize=11.5,
        ha="center",
        color=gray,
    )
    out = root / "docs/figures/tts-summary.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
