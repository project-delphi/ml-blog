"""Download MNIST and Fashion-MNIST once, and check the files against known hashes.

From the post's folder (42 MB, a few seconds):

    ../../.venv-going-bayesian-images/bin/python src/fetch_data.py

The files land in `data/`, which git ignores.

Sources: MNIST (LeCun, Cortes and Burges), from the mirror PyTorch uses, and Fashion-MNIST
(Zalando Research, MIT licence), from its own bucket.
"""

import gzip
import hashlib
import urllib.request
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parents[1] / "data"
ADDRESS = {
    "digits": "https://ossci-datasets.s3.amazonaws.com/mnist/",
    "clothes": "http://fashion-mnist.s3-website.eu-central-1.amazonaws.com/",
}
FILES = {
    "train_x": "train-images-idx3-ubyte.gz",
    "train_y": "train-labels-idx1-ubyte.gz",
    "test_x": "t10k-images-idx3-ubyte.gz",
    "test_y": "t10k-labels-idx1-ubyte.gz",
}
MD5 = {  # as published by torchvision for both sets
    ("digits", "train_x"): "f68b3c2dcbeaaa9fbdd348bbdeb94873",
    ("digits", "train_y"): "d53e105ee54ea40749a09fcbcd1e9432",
    ("digits", "test_x"): "9fb629c4189551a2d022fa330f9573f3",
    ("digits", "test_y"): "ec29112dd5afa0611ce80d1b7f02629c",
    ("clothes", "train_x"): "8d4fb7e6c68d591d4c3dfef9ec88bf0d",
    ("clothes", "train_y"): "25c81989df183df01b3e8a0aad5dffbe",
    ("clothes", "test_x"): "bef4ecab320f06d8554ea6380940ec79",
    ("clothes", "test_y"): "bb300cfdad3c16e7a12a480ee83cd310",
}


def fetch(data, part):
    path = DATA / f"{data}-{FILES[part]}"
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        with urllib.request.urlopen(ADDRESS[data] + FILES[part], timeout=60) as reply:
            blob = reply.read()
        if hashlib.md5(blob).hexdigest() != MD5[data, part]:
            raise ValueError(f"{path.name} does not match its published hash")
        # A stopped download must not leave a broken file under the final name.
        part_file = path.with_suffix(".part")
        part_file.write_bytes(blob)
        part_file.replace(path)
    return path


def load(data):
    """Images as (rows, 28, 28) bytes and labels 0 to 9, for training and for testing."""
    out = {}
    for part in FILES:
        raw = gzip.decompress(fetch(data, part).read_bytes())
        header = 16 if part.endswith("x") else 8
        values = np.frombuffer(raw, np.uint8, offset=header)
        out[part] = values.reshape(-1, 28, 28) if header == 16 else values.astype(int)
    return out


if __name__ == "__main__":
    for name in ADDRESS:
        d = load(name)
        print(name, d["train_x"].shape, d["test_x"].shape, np.bincount(d["test_y"]))
