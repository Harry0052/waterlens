# Changelog

## Unreleased

- Score threshold and persistence rules on the pinned Intra-Domestic Water Leaks Dataset: 40,428 measured meter-days, CC BY-SA 4.0.
- State the 1-litre rule’s false-positive burden in the README and on the first screen of the demo: 28,043 false positives and 9,663 true positives with no wait.
- Publish the static demo for GitHub Pages at `/waterlens/`, and keep the ChatGPT Sites link.
- Rewrite `docs/validation.md` so the measured counts are the benchmark and the generated fixtures stay a separate logic check.

## 0.1.0

- Add a local benchmark for one synthetic household interval format.
- Generate repeatable training and held-out schedules with showers, an appliance cycle, irrigation, a persistent leak, and an intermittent leak.
- Score a threshold baseline and a persistence baseline, plus alarm intervals supplied as CSV.
- Report event precision, recall, median detection delay, and false alerts per eligible household-day.
- Write a machine-readable score and an HTML timeline.
