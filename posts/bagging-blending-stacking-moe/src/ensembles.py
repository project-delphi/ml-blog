"""The four methods, a few lines each. The post prints these functions as they stand.

`X` holds one image per row (784 pixels between 0 and 1) and `y` its label (0 to 9).
A model is anything with scikit-learn's `fit` and `predict_proba`.
"""

import numpy as np
import torch
from sklearn.base import clone
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import (
    StratifiedKFold,
    cross_val_predict,
    train_test_split,
)
from torch import nn


def bagging(model, X, y, X_new, copies, rng):
    """Train each copy on its own redraw of the images, then average the answers."""
    total = 0
    for _ in range(copies):
        rows = rng.integers(len(y), size=len(y))  # with replacement: some repeat
        total = total + clone(model).fit(X[rows], y[rows]).predict_proba(X_new)
    return total / copies


def answers(members, X):
    """Every member's ten chances for each image, side by side."""
    return np.hstack([member.predict_proba(X) for member in members])


def blending(models, X, y, seed):
    """Members learn from four fifths of the images, the combiner from the rest."""
    X_train, X_held, y_train, y_held = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=seed
    )
    members = [clone(model).fit(X_train, y_train) for model in models]
    combiner = LogisticRegression(max_iter=1000)
    combiner.fit(answers(members, X_held), y_held)
    return members, combiner


def stacking(models, X, y, seed):
    """Hold out each fifth in turn, so the combiner learns from every image."""
    folds = StratifiedKFold(5, shuffle=True, random_state=seed)
    held_out = [
        cross_val_predict(model, X, y, cv=folds, method="predict_proba")
        for model in models
    ]
    combiner = LogisticRegression(max_iter=1000)
    combiner.fit(np.hstack(held_out), y)
    members = [clone(model).fit(X, y) for model in models]  # again, on every image
    return members, combiner


class MixtureOfExperts(nn.Module):
    """Every expert is a logistic regression, and so is the gate."""

    def __init__(self, experts, pixels=784, labels=10):
        super().__init__()
        self.experts = nn.ModuleList(nn.Linear(pixels, labels) for _ in range(experts))
        self.gate = nn.Linear(pixels, experts)

    def parts(self, X):
        weights = self.gate(X).softmax(dim=1)  # one weight per expert, for this image
        chances = torch.stack([expert(X).softmax(dim=1) for expert in self.experts], 1)
        return weights, chances

    def forward(self, X):
        weights, chances = self.parts(X)
        return (weights[:, :, None] * chances).sum(dim=1)


def train(model, X, y, epochs=20):
    """One loss trains the experts and the gate together."""
    optimiser = torch.optim.Adam(model.parameters())
    for _ in range(epochs):
        for batch in torch.randperm(len(y)).split(128):
            chance_of_truth = model(X[batch])[torch.arange(len(batch)), y[batch]]
            loss = -chance_of_truth.clamp_min(1e-12).log().mean()
            optimiser.zero_grad()
            loss.backward()
            optimiser.step()
    return model
