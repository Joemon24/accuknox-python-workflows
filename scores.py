"""Fetch student scores, calculate their arithmetic mean, and save a chart."""
import argparse
import math
from pathlib import Path
from statistics import mean
from common import fetch_records, text


def process_scores(records):
    if not records:
        raise ValueError("Cannot average an empty dataset")
    rows = []
    for student in records:
        if not isinstance(student, dict):
            raise ValueError("Each student must be an object")
        name = text(student.get("name"), "name")
        score = student.get("score")
        if type(score) not in (int, float) or not math.isfinite(score) or not 0 <= score <= 100:
            raise ValueError("score must be a finite number from 0 to 100")
        rows.append((name, score))
    return rows, mean(score for _, score in rows)


def save_chart(rows, average, output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figure, axis = plt.subplots(figsize=(max(7, len(rows) * 0.55), 4.5))
    positions = range(len(rows))
    axis.bar(positions, [score for _, score in rows], color="#2864a5")
    axis.set_xticks(list(positions), [name for name, _ in rows], rotation=30, ha="right")
    axis.axhline(average, color="#bd3c2f", linestyle="--", label=f"Average: {average:.2f}")
    axis.set(title="Student test scores", xlabel="Student", ylabel="Score (out of 100)", ylim=(0, 105))
    axis.legend()
    figure.tight_layout()
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output, dpi=150)
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument("--output", default="scores.png")
    args = parser.parse_args()
    try:
        rows, average = process_scores(fetch_records(args.url))
        save_chart(rows, average, args.output)
    except (ValueError, OSError) as error:
        parser.exit(1, f"Error: {error}\n")
    print(f"Students: {len(rows)}\nAverage score: {average:.2f}\nChart: {args.output}")


if __name__ == "__main__":
    main()
