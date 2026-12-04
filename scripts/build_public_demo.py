"""Build the open-data demo and its reproducible evaluation from the pinned release."""
from __future__ import annotations

import argparse
import csv
import io
import json
import shutil
import zipfile
from collections import Counter
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

from fetch_data import SHA256, fetch
from waterlens.detectors import DetectorParams, predict
from waterlens.models import Reading

ROOT = Path(__file__).resolve().parents[1]
LABELS = ("No leak", "Small leak", "Medium leak", "Large leak")
PRESETS = ((1, 0), (1, 15), (1, 60), (5, 0), (5, 15), (5, 60))
SHAPE = (30_744, 3_565, 5_511, 608)
# A relative UTC axis is used solely for the existing detector's timed runs;
# those timestamps are never released as measurement dates.
ORIGIN = datetime(2000, 1, 1, tzinfo=timezone.utc)
STEP = timedelta(minutes=5)


def parse_rows(payload):
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        info = archive.getinfo("data_cum.csv")
        if info.file_size != 34_107_154:
            raise ValueError("Unrecognized uncompressed data size")
        with io.TextIOWrapper(archive.open(info), encoding="ascii", newline="") as stream:
            for line, values in enumerate(csv.reader(stream), start=1):
                if len(values) != 288 or values[-1] not in {"0", "1", "2", "3"}:
                    raise ValueError(f"Invalid source row {line}")
                volumes = tuple(int(Decimal(cell) * 1000) for cell in values[:-1])
                if min(volumes) < 0:
                    raise ValueError(f"Negative volume at source row {line}")
                yield line, volumes, int(values[-1])


def trigger_map(volumes):
    result = {}
    for threshold in (1, 5):
        run = maximum = 0
        for liters in volumes:
            run = run + 1 if liters >= threshold else 0
            maximum = max(maximum, run)
        for liters, persistence in PRESETS:
            if liters == threshold:
                result[(liters, persistence)] = maximum > persistence // 5
    return result


def reference(volumes, threshold, persistence):
    readings = [
        Reading("relative-day", ORIGIN + i * STEP, ORIGIN + (i + 1) * STEP, 300, value,
                "observed", i + 1, str(5 * i))
        for i, value in enumerate(volumes)
    ]
    alarms = predict(readings, DetectorParams("comparison", threshold, persistence), ["relative-day"])
    return [[int((a.start - ORIGIN) / STEP), int((a.end - ORIGIN) / STEP)] for a in alarms]


def evaluate(rows):
    counts = Counter()
    benchmark = {p: Counter() for p in PRESETS}
    examples = []
    for line, volumes, label in rows:
        counts[label] += 1
        outcome = trigger_map(volumes)
        for key, alarm in outcome.items():
            benchmark[key][f"{'tp' if label else 'fp'}" if alarm else f"{'fn' if label else 'tn'}"] += 1
        # Fixed source order within each class, not selected for a favorable detection outcome.
        if counts[label] <= 6:
            spans = {f"{t}/{p}": reference(volumes, t, p) for t, p in PRESETS}
            assert all(bool(spans[f"{t}/{p}"]) == outcome[t, p] for t, p in PRESETS)
            examples.append({"row": line, "label": label, "volumes": volumes, "alarms": spans})
    if tuple(counts[x] for x in range(4)) != SHAPE:
        raise ValueError(f"Unexpected source class counts: {dict(counts)}")
    return {
        "labels": LABELS, "counts": SHAPE, "source_sha256": SHA256,
        "presets": {f"{t}/{p}": {n: benchmark[t, p][n] for n in ("tp", "fp", "tn", "fn")} for t, p in PRESETS},
        "examples": sorted(examples, key=lambda e: (e["label"], e["row"])),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", default=Path("out/data_cum.zip"), type=Path)
    parser.add_argument("--output", default=Path("dist"), type=Path)
    args = parser.parse_args()
    result = evaluate(parse_rows(fetch(args.archive)))
    args.output.mkdir(parents=True, exist_ok=True)
    for name in ("index.html", "style.css", "app.js"):
        shutil.copyfile(ROOT / "demo" / name, args.output / name)
    (args.output / "benchmark.json").write_text(json.dumps(result, separators=(",", ":")) + "\n")
    (args.output / ".nojekyll").touch()
    print(f"Built {args.output}: {sum(result['counts']):,} labeled meter-days and {len(result['examples'])} chart traces.")


if __name__ == "__main__":
    main()
