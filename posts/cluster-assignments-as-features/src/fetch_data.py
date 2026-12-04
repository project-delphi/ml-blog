"""Write the California housing table the post reads at render time.

scikit-learn downloads this data set on first use, so a render would otherwise
need the network. Run once from the repo root:

    .venv-replearn/bin/python posts/cluster-assignments-as-features/src/fetch_data.py
"""

import tempfile
from pathlib import Path

from sklearn.datasets import fetch_california_housing

OUT = Path(__file__).resolve().parents[1] / "data" / "california_housing.csv.gz"

with tempfile.TemporaryDirectory() as home:
    frame = fetch_california_housing(data_home=home, as_frame=True).frame
OUT.parent.mkdir(exist_ok=True)
frame.to_csv(OUT, index=False, float_format="%.6g")
print(OUT, frame.shape, f"{OUT.stat().st_size / 1e3:.0f} kB")
