"""Plot paid feasibility or primary-study completion by benchmark."""
import argparse
from collections import defaultdict
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


ORDER = ("raw", "persona", "length_matched", "structured")


def plots(records, output, *, rubric=False):
    groups = defaultdict(lambda: defaultdict(list))
    metric = "rubric_adherence" if rubric else "completion"
    for row in records:
        if (row.get("evidence") == "paid" and not row.get("infrastructure_error")
                and row.get(metric) is not None and (not rubric or row["stage"] == "main")):
            groups[row["benchmark"]][row["stage"], row["condition"]].append(row)
    output.mkdir(parents=True, exist_ok=True)
    for benchmark, cells in sorted(groups.items()):
        stages = sorted({stage for stage, _ in cells}, key=("pilot", "calibration", "main").index)
        fig, ax = plt.subplots(figsize=(8.5, 4.4))
        width = 0.7 / len(stages)
        for j, stage in enumerate(stages):
            counts = [sum(r[metric] for r in cells.get((stage, c), [])) for c in ORDER]
            denominators = [len(cells.get((stage, c), [])) for c in ORDER]
            positions = [i + width * (j - (len(stages) - 1) / 2) for i in range(len(ORDER))]
            bars = ax.bar(positions, [a / n if n else 0 for a, n in zip(counts, denominators)],
                          width, label=stage.title(), color=("#376a98", "#d48040", "#477b69")[j])
            ax.bar_label(bars, labels=[(f"n={n}" if rubric else f"{a}/{n}") if n else "No data"
                                      for a, n in zip(counts, denominators)], padding=4)
        ax.set(ylim=(0, 1.14), xticks=range(len(ORDER)),
               xticklabels=("Raw", "Persona", "Length-matched", "Structured"),
               ylabel="Mean rubric adherence" if rubric else "Share of trials completed",
               title=benchmark.replace("-", " ").title())
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.11), ncols=len(stages), frameon=False)
        axes_note = ("Scorable trials per condition. Missing artifacts with recorded zero scores are included."
                     if rubric else "Trial counts shown. Analyze uncertainty at the task level."
                     if "main" in stages else "Separate feasibility configurations on the same task. Descriptive only.")
        fig.text(0.5, 0.015, axes_note, ha="center", fontsize=9)
        fig.subplots_adjust(bottom=0.27)
        ax.spines[["right", "top"]].set_visible(False)
        name = f"{benchmark}-{'rubric-adherence' if rubric else 'completion'}"
        fig.savefig(output / f"{name}.png", dpi=170, bbox_inches="tight")
        fig.savefig(output / f"{name}.svg", bbox_inches="tight")
        plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("records", type=Path, nargs="+")
    parser.add_argument("--rubric", action="store_true", help="Plot scorable paid main-study rubric adherence")
    args = parser.parse_args()
    rows = [json.loads(line) for path in args.records
            for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    plots(rows, args.output, rubric=args.rubric)


if __name__ == "__main__":
    main()
