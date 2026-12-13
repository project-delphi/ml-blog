# Data provenance

The render never downloads. These files are committed; `python/prepare_data.py`
recreates the ones it is named from the sources below. Adult and wine read raw
files you download into `raw/`, which git ignores (URLs in the script's
`RAW_URLS`); Ames and yeast download from OpenML.

| File | Source | Rows | What the series uses it for |
|---|---|---|---|
| `adult.csv.gz` | UCI Adult / Census Income, `adult.data` (Kohavi 1996) | 30,162 complete | categorical inputs with 2 to 41 levels, binary income target |
| `ames.csv` | OpenML `house_prices` (data id 42165, De Cock 2011) | 1,460 | many-level `Neighborhood`, skewed `SalePrice` target |
| `wine.csv` | UCI Wine Quality, red (Cortez et al. 2009) | 1,599 | six-level ordered `quality` target |
| `yeast.csv.gz` | OpenML `yeast` (data id 40597) | 2,417 | 14 binary labels, multi-label targets |

Notes:

- **Adult** is the full training file, `adult.data` from
  `https://archive.ics.uci.edu/ml/machine-learning-databases/adult/adult.data`.
  `prepare_data.py` reads `?` as missing, drops the 2,399 rows with a missing value
  (all in `workclass`, `occupation` or `native_country`), and drops the sampling
  weight `fnlwgt`. It keeps both `education` (text) and `education_num` (its rank).
  `income` is 1 for over $50K: 7,508 of the 30,162 rows.
- **Ames** keeps the columns the posts model; the full OpenML table is 80 columns.
- **Yeast** keeps 40 of its 103 attributes, the 40 with the highest variance, to keep
  the committed file under 400 kB. A part that uses it says so.
