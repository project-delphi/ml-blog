"""A mixture of experts that behaves like any other scikit-learn model.

    model = MixtureOfExpertsRegressor(n_experts=4, random_state=0).fit(X, y)
    model.predict(X)       # the experts' answers, averaged with the gate's weights
    model.gate_weights(X)  # those weights: one row per input, one column per expert

`expert` and `gate` take any scikit-learn model whose fit accepts sample_weight; a gate
or a classifying expert also needs predict_proba. Scale the inputs first, as you would
for a logistic regression. All this needs scikit-learn 1.10 or newer.
"""

import warnings

import numpy as np
from scipy.special import logsumexp, softmax
from scipy.stats import norm
from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin, clone
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import pairwise_distances_argmin
from sklearn.utils import check_random_state
from sklearn.utils.multiclass import check_classification_targets
from sklearn.utils.validation import check_is_fitted, validate_data

TINY = 1e-12  # keeps logs finite, and leaves something to learn for an unused expert
# scikit-learn's usual penalties suit the classifier. On small data they would flatten the
# regressor's steep lines and blur its handovers, so those get a light one.
LIGHT = 0.01


class MixtureOfExperts(BaseEstimator):
    """What the classifier and the regressor share: the gate and the training loop.

    Training starts over n_init times. Each run takes max_iter rounds at most, and stops
    sooner if less than tol of the credit changes hands in a round.
    """

    def __init__(
        self,
        expert=None,
        gate=None,
        n_experts=2,
        n_init=5,
        max_iter=2000,
        tol=3e-4,
        random_state=None,
    ):
        self.expert = expert
        self.gate = gate
        self.n_experts = n_experts
        self.n_init = n_init
        self.max_iter = max_iter
        self.tol = tol
        self.random_state = random_state

    def _train(self, X, y, expert, gate):
        """Train from n_init different starts, and keep the run with the best score."""
        for setting in ("n_experts", "n_init", "max_iter"):
            if getattr(self, setting) < 1:
                raise ValueError(f"{setting} must be 1 or more.")
        expert = expert if self.expert is None else self.expert
        gate = gate if self.gate is None else self.gate
        rng, best = check_random_state(self.random_state), None
        for _ in range(self.n_init if self.n_experts > 1 else 1):
            self._train_once(X, y, expert, gate, rng)
            if best is None or self.scores_[-1] > best["scores_"][-1]:
                best = vars(self).copy()
        vars(self).update(best)
        self.n_iter_ = len(self.scores_)
        if not self.converged_:
            message = "Credit was still changing hands after max_iter rounds."
            warnings.warn(message, ConvergenceWarning)
        return self

    def _train_once(self, X, y, expert, gate, rng):
        # 1. Start with a guess: each expert has more credit for one group of similar rows.
        credit = self._first_credit(X, rng) + TINY
        K = self.n_experts
        self.experts_ = [untrained(expert, rng) for _ in range(K)]
        self.gate_ = untrained(gate, rng)
        self.scores_, self.converged_ = [], False
        while len(self.scores_) < self.max_iter and not self.converged_:
            # 2. Fit the experts: each learns from all the rows, weighted by its credit.
            for expert, its_credit in zip(self.experts_, credit.T.copy()):
                expert.fit(X, y, sample_weight=its_credit)
            # 3. Fit the gate: it learns to tell, from the inputs alone, who has the credit.
            if K > 1:
                row, who = real_shares(credit)
                self.gate_.fit(X[row], who, sample_weight=credit[row, who])
            # 4. Share the credit out again: the gate's weight for an expert, times the
            #    chance that this expert gave to the right answer. (As sums of logs.)
            log_share = np.log(self._weights(X) + TINY) + self._log_chance(X, y, credit)
            before, credit = credit, softmax(log_share, axis=1) + TINY
            self.scores_.append(logsumexp(log_share, axis=1).mean())
            # 5. Repeat, until hardly any credit changes hands.
            moved = np.abs(credit - before).sum(axis=1).mean() / 2
            self.converged_ = moved < self.tol

    def _first_credit(self, X, rng):
        """Pick a row at random for each expert; every row leans towards the nearest pick."""
        shuffled = X[rng.permutation(len(X))]
        # Two equal picks would leave one expert without a group, so take different ones.
        _, first_seen = np.unique(shuffled, axis=0, return_index=True)
        picks = shuffled[np.sort(first_seen)[: self.n_experts]]
        nearest = np.eye(self.n_experts)[pairwise_distances_argmin(X, picks)]
        # Half the credit goes there, and all share the rest. A gate with many inputs could
        # learn a firmer guess by heart, and nothing would move after that.
        return nearest / 2 + 0.5 / self.n_experts

    def _weights(self, X):
        if len(self.experts_) == 1:
            return np.ones((len(X), 1))
        return self.gate_.predict_proba(X)

    def _checked(self, X):
        check_is_fitted(self)
        return validate_data(self, X, reset=False)

    def gate_weights(self, X):
        """How much each expert counts: one row per input, one column per expert."""
        return self._weights(self._checked(X))


class MixtureOfExpertsClassifier(ClassifierMixin, MixtureOfExperts):
    """The experts pick a label: logistic regressions, unless you say otherwise."""

    def fit(self, X, y):
        X, y = validate_data(self, X, y, ensure_min_samples=self.n_experts)
        check_classification_targets(y)
        self.classes_, y = np.unique(y, return_inverse=True)
        return self._train(X, y, linear_classifier(), linear_classifier())

    def _log_chance(self, X, y, credit):
        rows = np.arange(len(y))
        chances = [expert.predict_proba(X)[rows, y] for expert in self.experts_]
        return np.log(np.column_stack(chances) + TINY)

    def predict_proba(self, X):
        X = self._checked(X)
        pairs = zip(self._weights(X).T, self.experts_)
        return sum(
            weight[:, None] * expert.predict_proba(X) for weight, expert in pairs
        )

    def predict(self, X):
        chances = self.predict_proba(X)
        return self.classes_[chances.argmax(axis=1)]


class MixtureOfExpertsRegressor(RegressorMixin, MixtureOfExperts):
    """The experts predict a number: straight lines, unless you say otherwise."""

    def fit(self, X, y):
        X, y = validate_data(
            self, X, y, y_numeric=True, ensure_min_samples=self.n_experts
        )
        return self._train(X, y, Ridge(LIGHT), linear_classifier(LIGHT))

    def _log_chance(self, X, y, credit):
        # An expert's noise is how far off it usually is, on the rows it gets credit for.
        # One imaginary row, missed by a tenth of y's spread, keeps an expert from staking
        # everything on a few rows that it happens to fit exactly.
        miss = y[:, None] - self._answers(X)
        squares = (credit * miss**2).sum(axis=0) + (y.std() / 10 + TINY) ** 2
        self.noise_ = np.sqrt(squares / (credit.sum(axis=0) + 1))
        return norm.logpdf(miss, scale=self.noise_)

    def _answers(self, X):
        return np.column_stack([expert.predict(X) for expert in self.experts_])

    def expert_answers(self, X):
        """What each expert would say on its own: one column per expert."""
        return self._answers(self._checked(X))

    def predict(self, X):
        X = self._checked(X)
        return (self._weights(X) * self._answers(X)).sum(axis=1)


def untrained(model, rng):
    """A fresh copy. If it leaves anything to chance, random_state now settles that too."""
    copy = clone(model)
    seeds = {
        name: rng.randint(2**31 - 1)
        for name, value in copy.get_params().items()
        if name.endswith("random_state") and value is None
    }
    return copy.set_params(**seeds)


def real_shares(credit):
    """Which row shares its credit with which expert, skipping shares near zero."""
    least = np.minimum(1e-6, credit.max(axis=0))  # but every expert keeps a row
    return np.nonzero(credit >= least)


def linear_classifier(alpha=1.0):
    """A logistic regression that starts each round where the last one stopped."""
    return LogisticRegression(alpha=alpha, solver="newton-cholesky", warm_start=True)
