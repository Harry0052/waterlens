# Validation

Checked on 2026-12-04 by rebuilding from the pinned archive and running the test suites in this repository. Counts below are exact day totals from that run. Rates are those counts, rounded to one decimal place.

The public benchmark uses measured meter data. A separate event scorer checks code behavior on generated fixtures. Those fixtures are not an estimate of field performance.

## Real meter-days

Source, licence, pin, and the 40,428-row total are recorded in [data-sources.md](data-sources.md). Class counts on the archive:

| Published class | Meter-days |
| --- | ---: |
| No leak (0) | 30,744 |
| Small leak (1) | 3,565 |
| Medium leak (2) | 5,511 |
| Large leak (3) | 608 |
| All rows | 40,428 |

Leak-labeled days are 3,565 + 5,511 + 608 = 9,684. Each row has 287 volume intervals. The source stores cubic metres. Multiplying by 1,000 yields an integer number of litres for every one of the 11,602,836 intervals; the build keeps that integer. No 288th interval is invented.

A day is flagged if the rule raises any alert. An alert opens on the first interval of a continuous above-threshold run whose own start is at least the configured wait after the run started. A wait of zero opens on the first interval at or above the threshold. A below-threshold interval ends the run. Nothing is interpolated. For the 24 plotted traces, this day decision matches `waterlens.detectors.predict`.

### Headline

**At 1 litre per five-minute interval and no wait, the simple rule records 9,663 true positives and 28,043 false positives.**

- True positives: 9,663 of 9,684 leak-labeled days (recall 99.8%). Missed leak-labeled days: 21.
- False positives: 28,043 of 30,744 no-leak days (false-positive rate 91.2%). True negatives: 2,701.
- Precision: 9,663 of 37,706 flagged days (25.6%).

Waiting does not remove the burden cheaply. At the same 1 litre threshold, a 60-minute wait leaves 2,723 false positives (8.9% of no-leak days) and 3,348 true positives (recall 34.6%).

This is a description of agreement with the published day labels. It is not a recommended customer alert policy, not a detection-delay measurement, and not a household-level holdout. The labels are the dataset’s whole-row classes. They are not independently verified leak start times, and the rows do not carry household identity.

### All six presets

| Threshold | Wait | TP | FP | TN | FN | Precision | Recall | False-positive rate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 L | 0 min | 9,663 | 28,043 | 2,701 | 21 | 25.6% | 99.8% | 91.2% |
| 1 L | 15 min | 8,509 | 24,634 | 6,110 | 1,175 | 25.7% | 87.9% | 80.1% |
| 1 L | 60 min | 3,348 | 2,723 | 28,021 | 6,336 | 55.1% | 34.6% | 8.9% |
| 5 L | 0 min | 9,337 | 27,628 | 3,116 | 347 | 25.3% | 96.4% | 89.9% |
| 5 L | 15 min | 5,799 | 16,461 | 14,283 | 3,885 | 26.1% | 59.9% | 53.5% |
| 5 L | 60 min | 362 | 554 | 30,190 | 9,322 | 39.5% | 3.7% | 1.8% |

`tests/open_data_check.py` freezes these six count rows after `make verify` rebuilds `dist/benchmark.json` from the pinned zip. Longer waits never increase true positives or false positives relative to the zero-wait rule at the same threshold.

### Reproduce

```bash
make verify
PYTHONPATH=src python scripts/evaluate_diagnostics.py
```

`make verify` downloads the archive if `out/data_cum.zip` is absent, checks its size and SHA-256, rebuilds the static site, checks the frozen counts, and runs `node --check` on `demo/app.js`. The browser page reads `benchmark.json` and replaces the headline figures with that file. If the file is not the frozen 1-litre result, the page says so.

### Resampling check, not a field interval

`scripts/evaluate_diagnostics.py` replays the six rules in SQLite. For the 1 litre / 15-minute rule the no-leak row is 24,634 flagged days out of 30,744. The exact rate is 24,634 / 30,744 = 0.8012620348685923.

A seeded draw with replacement (`random.Random(41866)`) asks only whether a finite sample of that known rate moves toward the exact value:

| Draws | Estimate | 95% Wilson interval |
| ---: | ---: | --- |
| 1,000 | 0.79800 | 0.77200–0.82172 |
| 4,000 | 0.80175 | 0.78911–0.81381 |
| 16,000 | 0.805875 | 0.79967–0.81193 |

Wilson bounds are rounded to five decimal places. The last interval contains the exact rate, and it is narrower than the 1,000-draw interval. This is a numerical check on one observed population. It is not a confidence interval for another set of households, and it does not undo repeated houses inside the published file (the file has no household id).

On the same analytical query, the SQLite plan before `CREATE INDEX per_class` includes `SCAN outcomes` and `USE TEMP B-TREE FOR RIGHT PART OF ORDER BY`. After the covering index it includes `SEARCH outcomes USING COVERING INDEX per_class (threshold=?)` and returns the same rows. An outer `USE TEMP B-TREE FOR ORDER BY` remains.

## Generated-fixture event scorer

`python -m waterlens demo` scores generated training and held-out schedules. It does not read the meter archive. On 2026-12-04, `python -m pytest` reported 21 passed. The frozen persistence result on the held-out household, asserted by `tests/test_score.py` against `fixtures/oracle/heldout_persistence.json`, is:

- precision 0.5
- recall 0.5
- median detection delay 15 minutes
- 1 false alert per eligible household-day

That false alert is the generated irrigation run from 08:15 to 08:40 local time. The persistent planted leak that starts at 10:00 is detected at 10:15. The intermittent planted leak is missed. The threshold baseline detects both planted leaks and raises more false alerts. The held-out day has 287 of 288 generated slots, so it stays eligible under the 90 percent coverage rule. False alerts per eligible household-day for persistence are 1/1 = 1.

`tests/test_harden.py` repeats the demo in a fresh directory and fails if that call takes 5 seconds or longer. The supported fixture demo is two generated household-days at a 5-minute interval, two baselines, and one HTML report.

Other fixture checks, all on generated rows:

| Check | Expected |
| --- | --- |
| One planted event, two overlapping alarms | 1 true positive, not 2 |
| Held-out edits do not retune | parameters stay 0.25 L and 15 minutes |
| Duplicate and gap handling | 2 duplicates ignored, 1 conflict quarantined, UTC order kept, 1 missing interval, gap not interpolated |
| No future reading moves the alarm start earlier | start stays at +15 minutes |
| Sparse day | 10 of 288 slots, reason `insufficient_coverage`, left out of the false-alert denominator |
| External alarm CSV | persistence export scores 0.5 / 0.5 / 15 and is not executed |
| Negative volume | exit 2, message names `volume_liters` and the row |

Fixture safeguards that the tests cover: train and test households differ; a missing interval ends a run; planted events with fewer than half their slots observed are unevaluable; HTML text is escaped; CSV cells that start with `=`, `+`, `-`, `@`, tab, or carriage return get a leading apostrophe. Fixture reports describe the volumes as generated. The public benchmark describes its volumes as observed.

The event scorer reads CSV and JSON. It does not call `eval`, start a subprocess, or fetch a URL. Readings must say `provenance=generated`. Alarm files may say `generated` or `external` and are parsed as rows. File size is limited to 20 MB and tables to 200,000 rows. Volumes must be finite and between 0 and 200 litres per interval. Years must be 2000 through 2100. A relative output path containing `..` is rejected.

The benchmark build is separate. It downloads one pinned archive with `urllib`, checks the byte length and SHA-256, then writes static files. The browser loads only the local `benchmark.json` next to the page.

## Dependencies

OSV query on 2026-12-04:

- PyPI `pytest` 9.2.0: 0 vulnerabilities.
- PyPI `setuptools` 84.2.1: 0 vulnerabilities. The build backend is pinned to that version.

Project code is MIT. pytest and setuptools are MIT. The meter archive and the adapted extracts in the demo are CC BY-SA 4.0. pySIMDEUM (EUPL-1.2) and STREaM (GPL-3.0) are not dependencies. See `docs/overlap.md` and `THIRD_PARTY_NOTICES.md`.

## What this does not show

- Performance on a meter the dataset does not contain.
- How late a real leak would have been detected. The archive has no event timestamps.
- A split by household. The archive has no household id, so a held-out house, a clustered bootstrap, and a calibration study are not available from this release.
- That either rule should page a customer. The 1-litre rule’s 28,043 false positives are the reason that sentence stays unqualified.
