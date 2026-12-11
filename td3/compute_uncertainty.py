"""Wilson 95% intervals from the delivered TD3 tables; offline, standard library.

Run from the repository root: python td3/compute_uncertainty.py
Writes uncertainty-intervals.csv next to this script. No source table is changed.
"""

import csv
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
Z = 1.96  # Same two-sided 95% convention as compute_part_b.py.
SOURCES = {
    "baseline": "part-b-configuration.csv",
    "modified_120b_withdrawal": "part-b-configuration-modified.csv",
}


def wilson(successes, total, z=Z):
    """Two-sided Wilson score interval, without continuity correction."""
    if total <= 0 or not 0 <= successes <= total:
        raise ValueError("Require total > 0 and 0 <= successes <= total")
    proportion = successes / total
    denominator = 1 + z * z / total
    centre = (proportion + z * z / (2 * total)) / denominator
    half_width = z * math.sqrt(
        proportion * (1 - proportion) / total + z * z / (4 * total * total)
    ) / denominator
    return max(0.0, centre - half_width), min(1.0, centre + half_width)


def calculate():
    results = []
    for scenario, filename in SOURCES.items():
        with (HERE / filename).open(encoding="utf-8-sig", newline="") as handle:
            source = list(csv.DictReader(handle))
        seen = set()
        for row in source:
            name = row["configuration"]
            if name in seen:
                raise ValueError(f"Duplicate configuration: {scenario}/{name}")
            seen.add(name)
            total = int(row["questions_submitted"])
            correct, wrong, abstained = (
                int(row[key]) for key in ("correct", "incorrect", "abstentions")
            )
            if total != 20 or min(correct, wrong, abstained) < 0:
                raise ValueError(f"Unexpected counts: {scenario}/{name}")
            if correct + wrong + abstained != total:
                raise ValueError(f"Outcomes do not sum to n: {scenario}/{name}")
            result = dict(
                scenario=scenario, configuration=name, source_file=filename,
                n_questions=total, correct=correct, wrong=wrong,
                abstained=abstained, z=Z,
            )
            # Each rate has denominator n_questions, never API attempts.
            # Abstentions are unsuccessful answers, but are not wrong answers.
            for metric, count in (
                ("accuracy", correct), ("wrong_rate", wrong),
                ("abstention_rate", abstained),
            ):
                low, high = wilson(count, total)
                result[metric] = f"{count / total:.12f}"
                result[metric + "_wilson95_low"] = f"{low:.12f}"
                result[metric + "_wilson95_high"] = f"{high:.12f}"
            results.append(result)
            low, high = wilson(correct, total)
            print(f"{scenario:26} {name:30} {correct:2}/{total} "
                  f"{100 * correct / total:5.1f}% [{100 * low:.2f}%, {100 * high:.2f}%]")
        if len(seen) != 8:
            raise ValueError(f"Expected eight configurations in {filename}")
    return results


def main():
    results = calculate()
    destination = HERE / "uncertainty-intervals.csv"
    with destination.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(results[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)
    print(f"Saved {len(results)} rows to {destination.name}.")
    print("Separate marginal intervals; not simultaneous or a paired comparison.")
    print("Designed, correlated, in-sample questions: no production guarantee.")


if __name__ == "__main__":
    main()
