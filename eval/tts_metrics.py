import json
from pathlib import Path


def main() -> None:
    counters = json.loads(
        Path(__file__).with_name("tts_metrics.json").read_text(encoding="utf-8")
    )
    baseline = counters["baseline"]
    adapted = counters["adapted"]
    targets = counters["target_fragments"]
    references = counters["voice_references"]
    repetitions = counters["repetitions"]

    print(f"Целевые фрагменты: {targets}, голосовые референсы: {references}.")
    print(f"Генераций на вариант: {targets * repetitions}.")
    print()
    print("| Метрика, % | Исходная | Дообученная | Изменение, п. п. |")
    print("| --- | ---: | ---: | ---: |")

    for metric, errors_key, reference_key in (
        ("WER", "word_errors", "reference_words_per_variant"),
        ("CER", "character_errors", "reference_characters_per_variant"),
    ):
        reference_units = counters[reference_key]
        baseline_rate = 100 * baseline[errors_key] / reference_units
        adapted_rate = 100 * adapted[errors_key] / reference_units
        change = adapted_rate - baseline_rate
        print(
            f"| {metric} | {baseline_rate:.3f} | {adapted_rate:.3f} | {change:+.3f} |"
        )


if __name__ == "__main__":
    main()
