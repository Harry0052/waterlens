# Contributing

WaterLens is a Python 3.11+ benchmark with two separate tracks:

- The public site scores the pinned CC BY-SA meter archive (40,428 meter-days). Document any new measured source in `docs/data-sources.md` with its licence, URL, checksum, and row count, and put the counts you actually reproduced in `docs/validation.md`.
- The event scorer checks generated fixtures. Keep those fixtures synthetic. Do not present them as measured households.

Do not commit the raw source zip, private meter exports, account data, or credentials. Do not infer an event start time from a whole-day label.

- Install from `requirements-dev.txt` and run `python -m pytest`.
- Run `make verify` when you change the public benchmark, the demo, or the pinned archive.
- Optional local hooks: `pre-commit install` using `.pre-commit-config.yaml`.
- Do not add a dependency on pySIMDEUM or STREaM. Their licences and outputs are described in `docs/overlap.md`.
- Tune the event-scorer detectors only on the train split. Held-out households are for scoring.
- User-controlled text that reaches HTML must be escaped. Text written to CSV must be neutralized when it could be a spreadsheet formula.
- Prefer a small change with a test that names the expected count.

Open a pull request against `main`. Do not merge it yourself if branch protection requires a review.
