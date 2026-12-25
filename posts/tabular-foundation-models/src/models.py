"""The five models behind one interface: make(name, seed, device) -> fit, proba.

Foundation models run at their package defaults. TabDPT's `predict` averages eight
passes by default while its `predict_proba` makes one, so this uses the method that
returns the eight-pass probabilities.
"""

import hashlib
import os

os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")

FOUNDATION = ["TabPFN-2", "TabICL", "TabDPT", "Causilo"]


def make(name: str, seed: int = 0, device: str = "cpu", **options):
    """Return an unfitted estimator, imported only when asked for."""
    if name == "CatBoost":
        from catboost import CatBoostClassifier

        return CatBoostClassifier(
            random_seed=seed, verbose=False, allow_writing_files=False, **options
        )
    if name == "TabPFN":
        from tabpfn import TabPFNClassifier

        return TabPFNClassifier(random_state=seed, device=device, **options)
    if name == "TabPFN-2":
        from tabpfn import TabPFNClassifier
        from tabpfn.constants import ModelVersion

        return TabPFNClassifier.create_default_for_version(
            ModelVersion.V2, random_state=seed, device=device, **options
        )
    if name == "TabICL":
        from tabicl import TabICLClassifier

        return TabICLClassifier(random_state=seed, device=device, **options)
    if name == "TabDPT":
        from tabdpt import TabDPTClassifier

        model = TabDPTClassifier(device=device, verbose=False, **options)
        model.ensemble_seed = seed
        return model
    if name == "Causilo":
        from causilo import CausiloClassifier

        return CausiloClassifier(random_state=seed, device=device, **options)
    raise ValueError(name)


def proba(model, X):
    """Return P(sick) for each row of X."""
    if hasattr(model, "ensemble_predict_proba"):
        return model.ensemble_predict_proba(X, seed=model.ensemble_seed)[:, 1]
    return model.predict_proba(X)[:, 1]


def networks(estimator) -> list:
    """Return every distinct torch module held anywhere inside an estimator."""
    import torch

    found, seen, queue = [], set(), [estimator]
    while queue:
        item = queue.pop()
        if id(item) in seen:
            continue
        seen.add(id(item))
        if isinstance(item, torch.nn.Module):
            found.append(item)
        elif isinstance(item, dict):
            queue.extend(item.values())
        elif isinstance(item, (list, tuple, set)):
            queue.extend(item)
        elif hasattr(item, "__dict__") and not isinstance(item, type):
            queue.extend(vars(item).values())
    return found


def fingerprint(estimator) -> tuple[str, int]:
    """Return a SHA-256 over all network weights, and how many there are.

    A network's blocks can be reachable by several routes, so each tensor is taken
    once, by identity, and the hash does not depend on the order they are found in.
    """
    weights = {id(w): w for net in networks(estimator) for w in net.parameters()}
    parts = sorted(
        hashlib.sha256(w.detach().cpu().float().numpy().tobytes()).digest()
        for w in weights.values()
    )
    count = sum(w.numel() for w in weights.values())
    return hashlib.sha256(b"".join(parts)).hexdigest(), count
