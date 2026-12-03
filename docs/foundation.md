# Foundation choices

- Reuse the repository’s Python threshold and causal persistence detector for inspectable traces. The optimized aggregate scan implements the same decision for complete rows and is checked against the reference.
- The measured-data build uses Python CSV, zipfile, urllib and Decimal. NumPy and pandas would simplify vectorization but are unnecessary for one small pinned download and two simple run rules. Inline SVG and semantic HTML tables avoid a charting dependency and preserve a keyboard-readable alternative.
- Existing pytest tests remain as-is. The published-data contract checks use unittest to remain runnable without dependency setup. Existing pytest is still appropriate for boundary and parser tests because the repository already uses its fixtures.
- The authors’ CC BY-SA dataset was selected for measured 5-minute data and available day classes. Household electricity data (UK-DALE/REFIT) cannot validate water measurements, USGS stream gauges are the wrong observation unit, and the HSB Living Lab fixture data lacks a comparable labeled domestic leak day.
- EPANET and WNTR are useful pressure-network modeling tools. They do not provide separately verified household event labels for this archive, so no hydraulic simulation is used in the public release.
