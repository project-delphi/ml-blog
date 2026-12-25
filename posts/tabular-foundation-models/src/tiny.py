"""Give the eight-patient table to the real models, and hash their weights.

Each model is fitted twice, on the tiny table and on 617 hospital patients. If `fit`
trained anything, the two sets of weights would differ.
"""

import json
import warnings
from pathlib import Path

import numpy as np
from heart import FEATURES, load
from models import FOUNDATION, fingerprint, make, proba

warnings.filterwarnings("ignore")
CACHE = Path(__file__).resolve().parents[1] / "cache"

ANGINA = np.array([[0], [1], [0], [0], [1], [1]], "float32")
DISEASE = np.array([0, 1, 0, 0, 0, 1])
HIDDEN = np.array([[1], [0]], "float32")  # one sick, one healthy


def main():
    """Write each model's two probabilities and whether its weights ever moved."""
    patients = load()
    elsewhere = (patients.hospital != "Cleveland").to_numpy()
    X, y = patients[FEATURES].to_numpy("float32"), patients.sick.to_numpy()
    results = {}
    for name in FOUNDATION:
        model = make(name, 0, "cpu")
        model.fit(ANGINA, DISEASE)
        hashes = [fingerprint(model)]
        p = proba(model, HIDDEN)
        hashes.append(fingerprint(model))
        model.fit(X[elsewhere], y[elsewhere])
        hashes.append(fingerprint(model))
        proba(model, X[~elsewhere])
        hashes.append(fingerprint(model))
        results[name] = {
            "p_sick": [round(float(v), 4) for v in p],
            "loss": round(float(-(np.log(p[0]) + np.log(1 - p[1])) / 2), 4),
            "parameters": hashes[0][1],
            "weights_sha256": hashes[0][0],
            "weights_unchanged": len(set(hashes)) == 1,
        }
        print(name, results[name], flush=True)
    (CACHE / "tiny.json").write_text(json.dumps(results, indent=1) + "\n")


if __name__ == "__main__":
    main()
