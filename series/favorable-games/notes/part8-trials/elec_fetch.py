"""Spike: fetch ELEC2 (OpenML 151) and describe it."""

import sys
from pathlib import Path

from sklearn.datasets import fetch_openml

home = Path(sys.argv[1])
home.mkdir(parents=True, exist_ok=True)
b = fetch_openml(data_id=151, as_frame=True, data_home=str(home), parser="auto")
df = b.frame
print(df.shape)
print(df.dtypes.to_string())
print(df.head(3).to_string())
print(df["class"].value_counts().to_string())
d = b.details
for k in (
    "name",
    "version",
    "licence",
    "upload_date",
    "default_target_attribute",
    "original_data_url",
    "citation",
    "collection_date",
):
    print(k, "=", d.get(k))
print(b.DESCR[:1500])
