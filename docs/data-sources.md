# Data sources

The public benchmark is one measured dataset. Row counts below were checked on 2026-12-04 by parsing the pinned archive.

| Source | Licence | Rows used |
| --- | --- | --- |
| Riccardo Zese, Elena Bellodi, Chiara Luciani and Stefano Alvisi (GST4Water), [Intra-Domestic Water Leaks Dataset](https://github.com/rzese/Intra-Domestic-Water-Leaks-Dataset), paper [10.1109/ACCESS.2021.3111113](https://doi.org/10.1109/ACCESS.2021.3111113) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | **40,428** meter-days |

Class counts in `data_cum.csv`: **30,744** no leak, **3,565** small leak, **5,511** medium leak, **608** large leak. 30,744 + 3,565 + 5,511 + 608 = 40,428. Each row is 287 five-minute volumes plus one class code (288 CSV fields, no header). The uncompressed CSV is 34,107,154 bytes.

`python scripts/fetch_data.py` downloads the 3,336,260-byte zip from commit `f546b981d7679ace1daae81cd325555c9d7a8730` and rejects it unless SHA-256 is `ed8e0e25a174459cf1b573c679af25ddd490573c49d8dcff5215fc6e343efdfd`. The raw zip is not committed. URL:

`https://raw.githubusercontent.com/rzese/Intra-Domestic-Water-Leaks-Dataset/f546b981d7679ace1daae81cd325555c9d7a8730/data_cum.zip`

The file is the authors’ measured, anonymized Italian residential consumption. The build reads the published decimals as cubic metres and multiplies by 1,000. On this archive every resulting litre value is an integer (11,602,836 intervals checked). Only the 287 recorded intervals are kept. Six examples per class are taken in ascending source-row order for the charts. Those examples have no household id and no observation date. Source row numbers are ordinal references inside the file, not account numbers.

Generated files under `fixtures/` are a separate code contract for the event scorer. They are not meter exports and they are not part of the 40,428-row total. Each generated directory’s `manifest.json` records the seed, split, timezone, configuration hash, MIT licence, and CSV checksums.

`benchmark.json` and the data columns of a CSV exported from the demo stay under CC BY-SA 4.0. WaterLens code stays MIT.
