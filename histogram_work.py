import statistics
import math
from bisect import bisect_right

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def plot_grade_histogram(grades, boundaries, filename):
    """Plot a histogram of grades, annotate stats and per-bucket counts on it, save to filename.

    Buckets are [b0, b1), [b1, b2), ..., with the last bucket including its upper edge.
    Returns the list of counts per bucket.
    """
    if not grades:
        raise ValueError("grades must not be empty")
    if len(boundaries) < 2:
        raise ValueError("boundaries must contain at least two values")
    boundaries = sorted(boundaries)

    fig, ax = plt.subplots()
    counts, _, _ = ax.hist(grades, bins=boundaries, edgecolor="black")
    counts = [int(c) for c in counts]
    percents = [round(100 * c / len(grades)) for c in counts]
    mean = statistics.mean(grades)
    median = statistics.median(grades)

    ax.set_xticks(boundaries)
    ax.set_xlabel("Grade")
    ax.set_ylabel("Number of students")
    ax.set_title("Student Grade Distribution")
    ax.text(
        0.02,
        0.98,
        f"Mean: {mean:.2f}\nmedian: {median:.2f}\nCounts: {counts}\nPercent: {percents}",
        transform=ax.transAxes,
        ha="left",
        va="top",
        bbox={"boxstyle": "round", "facecolor": "white", "alpha": 0.8},
    )
    fig.savefig(filename, bbox_inches="tight")
    plt.close(fig)
    return counts

def plot_custom_histogram(grades, boundaries, filename):
    """Save an equal-width histogram and return its bucket counts.

    N distinct boundaries define N + 1 buckets: grade < b0,
    b0 <= grade < b1, ..., grade >= bN. Labels show these ranges,
    collapsing singleton integer ranges when all grades are integers.
    Nonempty buckets containing one distinct grade use that value as the label,
    including decimal grades and grades in the outer buckets.
    If any grade is non-integer, all label values use one decimal place.
    Empty outer buckets are hidden; returned counts include all buckets.
    """
    grades = list(grades)
    boundaries = sorted(boundaries)
    if not grades:
        raise ValueError("grades must not be empty")
    if not boundaries:
        raise ValueError("boundaries must contain at least one value")
    if not all(math.isfinite(value) for value in grades + boundaries):
        raise ValueError("grades and boundaries must be finite numbers")
    if any(left == right for left, right in zip(boundaries, boundaries[1:])):
        raise ValueError("boundaries must contain distinct values")

    counts = [0] * (len(boundaries) + 1)
    bucket_values = [set() for _ in counts]
    for grade in grades:
        bucket = bisect_right(boundaries, grade)
        counts[bucket] += 1
        bucket_values[bucket].add(grade)

    integer_grades = all(grade == math.floor(grade) for grade in grades)
    def format_value(value):
        return f"{value:g}" if integer_grades else f"{value:.1f}"

    labels = [f"grade < {format_value(boundaries[0])}"]
    for left, right in zip(boundaries, boundaries[1:]):
        # Only integer-valued data permits a bounded interval to be a singleton.
        if integer_grades and math.ceil(left) == math.ceil(right) - 1:
            labels.append(str(math.ceil(left)))
        else:
            labels.append(f"{format_value(left)} ≤ grade < {format_value(right)}")
    labels.append(f"{format_value(boundaries[-1])} ≤ grade")
    for bucket, values in enumerate(bucket_values):
        if len(values) == 1:
            value = next(iter(values))
            labels[bucket] = str(int(value)) if integer_grades else format_value(value)

    start = 1 if counts[0] == 0 else 0
    stop = len(counts) - 1 if counts[-1] == 0 else len(counts)
    visible_counts = counts[start:stop]
    labels = labels[start:stop]

    fig, ax = plt.subplots()
    try:
        positions = range(len(visible_counts))
        ax.bar(positions, visible_counts, width=1, edgecolor="black")
        ax.set_xticks(
            positions, labels, rotation=45, ha="right", rotation_mode="anchor"
        )
        ax.set_xlabel("Grade")
        ax.set_ylabel("Number of students")
        ax.set_title("Student Grade Distribution")
        percents = [round(100 * count / len(grades)) for count in visible_counts]
        ax.text(
            0.02,
            0.98,
            f"Mean: {statistics.mean(grades):.2f}\n"
            f"median: {statistics.median(grades):.2f}\n"
            f"Counts: {visible_counts}\nPercent: {percents}",
            transform=ax.transAxes,
            ha="left",
            va="top",
            bbox={"boxstyle": "round", "facecolor": "white", "alpha": 0.8},
        )
        fig.savefig(filename, bbox_inches="tight")
    finally:
        plt.close(fig)
    return counts


def test_hist():
    sample = [55.5, 62, 70.25, 78, 81, 85.5, 88, 92, 95.5, 99, 73, 67]
    plot_grade_histogram(sample, [50, 60, 70, 80, 90, 100], "grades_histogram.png")

if __name__ == "__main__":
    print("ran main entry")
