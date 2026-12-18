"""Two learners who bet their beliefs on the even-money coin, against Kelly (Part 5).

A bettor who splits the fortune (b, 1 - b) over heads and tails at even money multiplies
it by 2b on a head and by 2(1 - b) on a tail: by twice the chance they gave the outcome.
Over n tosses those chances multiply, by the chain rule, to the chance the bettor's beliefs
gave the whole run, so Kelly's lead S*_n / S_n is the run's true chance divided by the
learner's. For both learners here that depends on the run only through its head count h.

- The plug-in learner believes Laplace's rule, (heads + 1)/(tosses + 2), and backs tails
  when tails looks likelier. Its chance of a run with h heads in n tosses is
  h! (n - h)! / (n + 1)!, so the lead is (n + 1) C(n, h) p^h q^(n - h): n + 1 times the
  chance of the head count the run threw.
- The two-coin learner knows the coin lands heads with chance p or with chance q, starts at
  50:50 and updates by Bayes' rule. Its chance of a run is (p^h q^t + q^h p^t) / 2, so the
  lead is 2 / (1 + (q/p)^(h - t)), never more than 2.

The shortfall at toss k is the gap between Kelly's growth rate and the growth rate of the
split the learner chose, which on this coin is KL(p || the learner's belief). Its average
over the first k - 1 tosses, summed over k, is Kelly's average log lead (the tower rule).
Leads are natural logs. widgets/favkit.js computes the same quantities for the widget, and
tests/test_favkit_parity.py holds the two to agree.
"""

from __future__ import annotations

import numpy as np
from scipy.stats import binom

LEARNERS = ("plugin", "twocoin")


def plugin_belief(k, h):
    """The plug-in learner's chance of heads on the next toss, after h heads in k tosses."""
    return (np.asarray(h, float) + 1) / (np.asarray(k, float) + 2)


def two_coin_belief(k, h, p):
    """The two-coin learner's chance of heads next, after h heads in k tosses.

    Its weight on the coin that favours heads is 1 / (1 + (q/p)^(h - t)), with t = k - h.
    """
    x = (2 * np.asarray(h, float) - k) * np.log((1 - p) / p)
    w = np.exp(-np.logaddexp(0.0, x))
    return p * w + (1 - p) * (1 - w)


def belief(learner, k, h, p):
    if learner == "plugin":
        return plugin_belief(k, h)
    if learner == "twocoin":
        return two_coin_belief(k, h, p)
    raise ValueError(learner)


def plugin_log_lead(n, h, p):
    """log(S*_n / S_n) for the plug-in learner: log(n + 1) + log P(h heads in n tosses)."""
    return np.log(n + 1) + binom.logpmf(h, n, p)


def two_coin_log_lead(n, h, p):
    """log(S*_n / S_n) for the two-coin learner: log 2 - log(1 + (q/p)^(h - t))."""
    x = (2 * np.asarray(h, float) - n) * np.log((1 - p) / p)
    return np.log(2.0) - np.logaddexp(0.0, x)


def log_lead(learner, n, h, p):
    if learner == "plugin":
        return plugin_log_lead(n, h, p)
    if learner == "twocoin":
        return two_coin_log_lead(n, h, p)
    raise ValueError(learner)


def follow(heads, p):
    """Bet toss by toss and return log(S*_k / S_k) after every toss, for both learners.

    ``heads`` is a 0/1 array of tosses. This multiplies the fortunes play by play, with no
    formula for the lead, so it checks the closed forms above.
    """
    heads = np.asarray(heads, int)
    q = 1 - p
    out = {}
    for learner in LEARNERS:
        log_s = log_kelly = 0.0
        h = 0
        leads = np.empty(len(heads))
        for k, x in enumerate(heads):
            b = float(belief(learner, k, h, p))  # the chance of heads it stakes by
            log_s += np.log(2 * b) if x else np.log(2 * (1 - b))
            log_kelly += np.log(2 * p) if x else np.log(2 * q)
            h += x
            leads[k] = log_kelly - log_s
        out[learner] = leads
    return out


def average_log_lead(learner, n, p):
    """Kelly's average log lead after n tosses, exactly: a sum over the head count."""
    h = np.arange(n + 1)
    return float(np.sum(binom.pmf(h, n, p) * log_lead(learner, n, h, p)))


def belief_gap(learner, k, h, p):
    """P minus the learner's belief, computed so that a gap of 1e-30 keeps its digits.

    The two-coin learner's belief is p - (p - q)(1 - w), and 1 - w is taken in logs.
    """
    if learner == "plugin":
        return p - plugin_belief(k, h)
    x = (2 * np.asarray(h, float) - k) * np.log((1 - p) / p)
    return (2 * p - 1) * np.exp(x - np.logaddexp(0.0, x))


def kl_from_gap(a, g):
    """KL(a || a - g) for Bernoulli chances, accurate however small the gap g is.

    Written as -a log(1 - g/a) - (1 - a) log(1 + g/(1 - a)), whose first-order terms cancel;
    below |g| = 1e-4 the series in g, from its square term on, replaces it.
    """
    g = np.asarray(g, float)
    b = 1 - a
    series = sum(
        (g**m / m) * (1 / a ** (m - 1) + (-1) ** m / b ** (m - 1)) for m in range(2, 7)
    )
    with np.errstate(divide="ignore", invalid="ignore"):
        direct = -a * np.log1p(-g / a) - b * np.log1p(g / b)
    return np.where(np.abs(g) < 1e-4, series, direct)


def average_shortfall(learner, k, p):
    """The learner's average shortfall on toss k: E KL(p || its belief after k - 1 tosses)."""
    n = k - 1
    h = np.arange(n + 1)
    return float(
        np.sum(binom.pmf(h, n, p) * kl_from_gap(p, belief_gap(learner, n, h, p)))
    )


def median_lead(learner, n, p):
    """The median of Kelly's lead S*_n / S_n over the head count after n tosses."""
    h = np.arange(n + 1)
    values = log_lead(learner, n, h, p)
    chances = binom.pmf(h, n, p)
    order = np.argsort(values, kind="stable")
    cumulative = np.cumsum(chances[order])
    return float(
        np.exp(values[order][np.searchsorted(cumulative, 0.5 * cumulative[-1])])
    )


def max_plugin_lead(n, p):
    """The largest lead over the plug-in learner after n tosses: n + 1 times the likeliest chance."""
    h = np.arange(n + 1)
    return float(np.exp(plugin_log_lead(n, h, p).max()))
