# WaterLens conventions

From repository root: `make build` builds the observed-data report, `make demo` previews at 127.0.0.1:8000, and `make verify` checks the data contract and browser-script syntax. Run `python -m pytest` after installing the locked test dependencies to check the event scorer. Keep observed study labels separate from synthetic test vectors. Never infer event start times from a daily label or commit raw source archives.
