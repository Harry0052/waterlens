"""Reproducible empirical-resampling and SQLite diagnostics (not field inference)."""
from __future__ import annotations

import argparse
import json
import math
import random
import sqlite3
from pathlib import Path

from build_public_demo import parse_rows, trigger_map
from fetch_data import fetch

QUERY = """
WITH categorized AS (
  SELECT threshold, wait, label,
         COUNT(*) OVER (PARTITION BY threshold, wait, label) AS days,
         SUM(alert) OVER (PARTITION BY threshold, wait, label) AS flagged,
         ROW_NUMBER() OVER (PARTITION BY threshold, wait, label ORDER BY source_row) AS seq
  FROM outcomes
  WHERE threshold = ?
)
SELECT wait, label, days, flagged FROM categorized WHERE seq = 1 ORDER BY wait, label
"""


def simulate(flagged, observed, draws=(1000, 4000, 16000), seed=41866):
    """Estimate expected flags when resampling recorded no-leak days with replacement.

    Intervals apply to the Monte Carlo approximation of this known dataset's rate.
    They do not estimate field generalization or compensate for repeated households.
    """
    rng = random.Random(seed)
    exact = flagged / observed
    results = []
    n = successes = 0
    for count in draws:
        for _ in range(n, count):
            successes += rng.randrange(observed) < flagged
        n = count
        estimate = successes / n
        z = 1.959963984540054
        scale = 1 + z*z/n
        center = (estimate + z*z/(2*n))/scale
        radius = z*math.sqrt(estimate*(1-estimate)/n + z*z/(4*n*n))/scale
        results.append({"draws": n, "estimate": estimate, "absolute_error": abs(estimate-exact),
                        "wilson_95": [center-radius, center+radius]})
    return {"closed_form": exact, "seed": seed, "convergence": results}


def sql_diagnostics(payload):
    with sqlite3.connect(":memory:") as connection:
        connection.execute("CREATE TABLE outcomes (source_row INT, threshold INT, wait INT, label INT, alert INT)")
        connection.executemany(
            "INSERT INTO outcomes VALUES (?, ?, ?, ?, ?)",
            ((line, t, p, label, int(value)) for line, volumes, label in parse_rows(payload)
             for (t, p), value in trigger_map(volumes).items()),
        )
        before = [row[-1] for row in connection.execute("EXPLAIN QUERY PLAN " + QUERY, (1,))]
        rows = list(connection.execute(QUERY, (1,)))
        connection.execute("CREATE INDEX per_class ON outcomes (threshold, wait, label, source_row, alert)")
        after = [row[-1] for row in connection.execute("EXPLAIN QUERY PLAN " + QUERY, (1,))]
        indexed_rows = list(connection.execute(QUERY, (1,)))
        if indexed_rows != rows or not any("COVERING INDEX per_class" in item for item in after):
            raise RuntimeError("SQLite plans did not preserve rows or use the requested index")
        return {"before": before, "after": after, "class_rows": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", default=Path("out/data_cum.zip"), type=Path)
    args = parser.parse_args()
    results = sql_diagnostics(fetch(args.archive))
    days, flagged = next((n, f) for wait, label, n, f in results["class_rows"] if (wait, label) == (15, 0))
    results["monte_carlo"] = simulate(flagged, days)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
