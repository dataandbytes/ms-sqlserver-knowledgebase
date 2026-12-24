"""Test the round 2 gain by task, from the two published reports.

Repeats of one task are not independent, so this compares tasks, not answers. It
flips the sign of each task's gain in every possible way and counts how often
chance alone does at least as well (an exact sign-flip test).

Usage: python benchmark/significance.py
"""
import itertools
import re
from pathlib import Path

RESULTS = Path(__file__).resolve().parent / "results"


def gains():
    """Return {model: {task: change in the share of correct answers}}."""
    found = {}
    for folder in ("round-2", "round-2-local"):
        table = (RESULTS / folder / "report.md").read_text(encoding="utf-8").split("## By task")[1].split("## Failed")[0]
        rows = [[c.strip() for c in line.split("|")[1:-1]] for line in table.splitlines() if line.startswith("| ")]
        for row in rows[1:]:
            shares = [int(a) / int(b) for a, b in (re.fullmatch(r"(\d+)/(\d+)", c).groups() for c in row[2:])]
            for i in range(0, len(shares), 2):
                model = rows[0][2 + i].rsplit(",", 1)[0]
                found.setdefault(model, {})[row[0]] = shares[i + 1] - shares[i]
    return found


def p_value(values):
    observed = abs(sum(values)) - 1e-9
    flips = itertools.product((1, -1), repeat=len(values))
    return sum(abs(sum(s * v for s, v in zip(signs, values))) >= observed for signs in flips) / 2 ** len(values)


def show(name, values):
    better, worse = sum(v > 1e-9 for v in values), sum(v < -1e-9 for v in values)
    print(f"{name}: {100 * sum(values) / len(values):+.0f} points, {better} tasks better, {worse} worse, "
          f"{len(values) - better - worse} the same, two-sided p = {p_value(values):.3f}")


if __name__ == "__main__":
    models = gains()
    for name, by_task in models.items():
        show(name, list(by_task.values()))
    show("All models, averaged per task", [sum(m[t] for m in models.values()) / len(models) for t in by_task])
