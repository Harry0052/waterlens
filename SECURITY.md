# Security

WaterLens is a local benchmark and a static site. It does not store accounts, take payment, or connect to meters. The published page loads only the files shipped next to it. It does not send meter readings anywhere.

The build downloads one public archive from the URL pinned in `scripts/fetch_data.py` and checks its size and SHA-256 before use. Do not point that step at a private file or a credentialed host.

Report a vulnerability through GitHub private vulnerability reporting:

https://github.com/Harry0052/waterlens/security/advisories/new

Please do not open a public issue that includes exploit details.

What helps a report:

- The WaterLens version or git commit.
- The command you ran and the fixture shape, with any real household data removed.
- The impact you observed.

This repository does not ship credentials. Please do not send secrets in the report.
