# WaterLens

[![CI](https://github.com/Harry0052/waterlens/actions/workflows/ci.yml/badge.svg)](https://github.com/Harry0052/waterlens/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB.svg)](https://www.python.org/)

**Live demo:** [https://harry0052.github.io/waterlens/](https://harry0052.github.io/waterlens/) · [Same benchmark on ChatGPT Sites](https://waterlens-benchmark.harrymalhi.chatgpt.site/)

WaterLens is a **Python 3.11+** benchmark of two household leak-alert rules. On **40,428 real meter-days**, the simple 1-litre rule with no wait records **28,043 false positives** and **9,663 true positives**.

That preset flags any five-minute interval of at least 1 litre. It catches 9,663 of 9,684 days the dataset labels as a leak, and it also flags 28,043 of 30,744 days labeled no leak (91.2%). Waiting 60 minutes at the same threshold cuts false positives to 2,723 and true positives to 3,348. Counts and the CC BY-SA source are in [docs/validation.md](docs/validation.md) and [docs/data-sources.md](docs/data-sources.md).

![WaterLens first screen: 28,043 false positives, 9,663 true positives, and 2,723 false positives after a 60-minute wait, on 40,428 measured meter-days](docs/images/benchmark-desktop.png)

| Wait at 1 L | True positives | False positives | Share of no-leak days flagged |
| --- | ---: | ---: | ---: |
| None | 9,663 | 28,043 | 91.2% |
| 15 minutes | 8,509 | 24,634 | 80.1% |
| 60 minutes | 3,348 | 2,723 | 8.9% |

WaterLens does not connect to a meter, shut off water, bill anyone, or diagnose a building. The public page measures day-level agreement with the published labels. The event scorer is a separate check on generated fixtures.

```mermaid
flowchart LR
  A[Measured meter archive] --> B[Checksum and row check]
  B --> C[Threshold and persistence rules]
  C --> D[Day-level counts and 24 traces]
  D --> E[Static site]
  E --> F[GitHub Pages at /waterlens/]
```

## Quickstart

```bash
make demo
```

Open <http://127.0.0.1:8000>. The first build downloads the pinned archive, checks its checksum, and writes a static site under `dist/`. Runtime code uses the Python standard library. The page has no account and no browser-side third-party scripts. Asset URLs are relative, so the same files work at `/` locally and at `/waterlens/` on GitHub Pages.

See [source and licensing](docs/data-sources.md), [architecture](docs/ARCHITECTURE.md), [validation](docs/validation.md), and [foundation choices](docs/foundation.md).

The GitHub Pages site is deployed by [`.github/workflows/pages.yml`](.github/workflows/pages.yml) on pushes to `main`, using `actions/configure-pages`, `actions/upload-pages-artifact`, and `actions/deploy-pages`. The repository has to use GitHub Actions as the Pages source before that job can publish. Until then, use the ChatGPT Sites link or `make demo`.

## Supported toolchain

- Language: Python. Requires 3.11 or newer. Verified on Python 3.12.3.
- Runtime: standard library only (`zoneinfo`, CSV, JSON, `urllib` for the one pinned download).
- Tests: pytest 9.2.0, pins in `requirements-dev.txt`.
- Build backend: setuptools 84.2.1.
- Platforms: CPython on Linux, macOS, or Windows. Commands below are for a POSIX shell. On Windows, activate with `.venv\Scripts\activate`.

No paid service. After the archive is cached, the event scorer needs no network. `make demo` needs network only for the first download of the public zip.

## Clean install

```bash
git clone https://github.com/Harry0052/waterlens.git
cd waterlens
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt --require-hashes
python -m pip install -e . --no-deps
```

## Generated-fixture event scorer

```bash
python -m waterlens demo --output out/demo
```

This command checks the event scoring contract on generated fixtures. It does not score the 40,428 meter-days.

Expected persistence result on the held-out household:

- precision 0.5
- recall 0.5
- median detection delay 15 minutes
- 1 false alert per eligible household-day

That false alert is the irrigation run from 08:15 to 08:40 local time. The persistent leak that starts at 10:00 is detected at 10:15. The intermittent planted leak is missed. The threshold baseline detects both planted leaks and raises more false alerts. Exact figures are in `out/demo/score.json`.

Report location:

- `out/demo/report.html` for the timeline and the comparison table
- `out/demo/summary.txt` for the same figures as text
- `out/demo/score.json` for the machine-readable result

Open `report.html` in a browser. The first tab stop is a skip link to the time-series table. A matched row names the held-out `readings.csv`. The 10:00 interval in that file is 0.4000 liters.

## Other commands

Accept the labeled bundle:

```bash
python -m waterlens validate fixtures/valid
```

Reject the negative-volume bundle (exit 2, and the message names `volume_liters` and the row):

```bash
python -m waterlens validate fixtures/invalid
```

Score an alarm CSV you already computed. The file is validated and is not executed:

```bash
python -m waterlens score --fixture fixtures/heldout --alarms out/demo/alarms_persistence.csv --output out/external
```

Help:

```bash
python -m waterlens --help
```

Tests:

```bash
python -m pytest
make verify
```

## Fixture terms

The schedules are original and are generated by `waterlens.schedule.v1`. They are not measured household exports and they are not copied from pySIMDEUM, STREaM, or Flume. Each generated fixture directory's `manifest.json` records the seed, the train or test split, the timezone, the configuration hash, the MIT license, and SHA-256 checksums of the CSV files. Redistribution follows the repository license.

## Build and verification

`make build` writes the demo to `dist/`. `make verify` regenerates it, checks the 40,428-row contract and the frozen confusion counts, and checks browser-script syntax. `python -m pytest` runs the event-level tests.

## Roadmap

A comparison of field performance needs data with household ids and independently verified event timestamps. This archive has neither, so the published numbers stay day-level agreement with the source labels.

## License

MIT code. See [LICENSE](LICENSE). Meter data and demo extracts: CC BY-SA 4.0. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## Security

See [SECURITY.md](SECURITY.md).

## Changes

See [CHANGELOG.md](CHANGELOG.md).
