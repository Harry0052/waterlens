# Data sources

| Source | License | Use |
|---|---|---|
| Riccardo Zese, Elena Bellodi, Chiara Luciani and Stefano Alvisi (GST4Water), [Intra-Domestic Water Leaks Dataset](https://github.com/rzese/Intra-Domestic-Water-Leaks-Dataset), [2021 paper](https://doi.org/10.1109/ACCESS.2021.3111113) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | Measured anonymized Italian residential water consumption at five-minute resolution. |

`python scripts/fetch_data.py` downloads the 3,336,260-byte archive from commit `f546b981d7679ace1daae81cd325555c9d7a8730` and verifies SHA-256 `ed8e0e25a174459cf1b573c679af25ddd490573c49d8dcff5215fc6e343efdfd`. The raw ZIP is not committed. The CSV has no header; each parsed row contains 287 interval volumes and a class code (0–3). Only those 287 intervals are plotted; no missing final interval is invented. The source describes measured meter volumes. The ingestion reads the published decimal values as cubic meters and converts them to liters (multiplying by 1000); it preserves the original period and class. Six examples per class are selected in ascending source row order. These examples carry neither household IDs nor observation dates. Source row numbers are only ordinal references.

The generated `benchmark.json` and data portions of exported CSVs retain CC BY-SA 4.0. WaterLens code remains MIT. The dataset article and the original dataset are linked on the public demo.
