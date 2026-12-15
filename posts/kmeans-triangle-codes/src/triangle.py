"""The triangle-code encoders, in plain numpy.

A k-means codebook gives K centroids c_1..c_K for x in R^d. Every encoding in
this post is a function of one vector of distances

    z_k = ||x - c_k||_2,          mu(z) = (1/K) sum_k z_k,

so the centroids are fitted once and all the codes below are read off the same
Z. Three encoders:

    one-hot   h_k(x) = 1 if k = argmin_j z_j else 0
    triangle  f_k(x) = max(0, mu(z) - z_k)
    RBF       r_k(x) = exp(-z_k^2 / (2 sigma^2))

and two post-code normalizations of the triangle code, `row_l2` (scale each row
to unit L2 norm) and `ColumnZ` (standardize each column on training statistics).
A fourth encoder swaps the threshold of the triangle code for the median,

    triangle_median  f~_k(x) = max(0, m(z) - z_k),  m(z) = median_k z_k,

which fixes the active count instead of letting it vary; see the note after the
L1 identity below.

`f_k` is positive exactly for the centroids nearer than average, so the number
of active units is

    a(x) = #{k : f_k(x) > 0} = #{k : z_k < mu(z)},

and, writing MAD(z) = (1/K) sum_k |z_k - mu(z)| for the mean absolute deviation
from the mean (not from the median), the L1 mass of the code is

    ||f(x)||_1 = sum_k max(0, mu - z_k) = K/2 * MAD(z),

because the K distances are centred on mu, so the deviations below it and above
it sum to the same total magnitude: sum_{z<mu} (mu - z) = sum_{z>mu} (z - mu),
and the two halves together are K * MAD. The widget shows both numbers side by
side; `src/check_model.js` verifies the identity.

The identity is specific to the mean. The median code `f~` activates
floor(K/2) units for every x (with distinct distances: exactly half the
centroids are nearer than the median), but its L1 mass is not K/2 * MAD from
the median, because a median balances only the *count* of points either side and
not the *sum* of their deviations. `triangle_median` exists to separate the two
effects: same sparsity, different threshold.

Pure numpy, no state. Imported by the post and by run_experiments.py:

    .venv-replearn/bin/python -c "import sys; sys.path.insert(0, 'posts/kmeans-triangle-codes/src'); import triangle"
"""

import numpy as np


def _as_float(A):
    """Float32 in, float32 out; anything else becomes float64."""
    A = np.asarray(A)
    if A.dtype == np.float32:
        return A
    return A.astype(np.float64)


def distances(X, C):
    """Squared-distance expansion, z[i, k] = ||x_i - c_k||_2.

    ||x - c||^2 = ||x||^2 - 2 x.c + ||c||^2, clipped at 0 before the square
    root so that rounding never asks for the root of a small negative number.
    One matrix product instead of a (n, K, d) difference array.
    """
    X = _as_float(X)
    C = _as_float(C)
    x2 = np.einsum("ij,ij->i", X, X)[:, None]
    c2 = np.einsum("ij,ij->i", C, C)[None, :]
    d2 = x2 - 2.0 * (X @ C.T) + c2
    np.maximum(d2, 0.0, out=d2)
    return np.sqrt(d2, out=d2)


def mu(z):
    """Mean distance to the K centroids, (1/K) sum_k z_k."""
    return np.asarray(z).mean(axis=-1, keepdims=True)


def onehot(Z):
    """h_k(x) = 1 if k = argmin_j z_j else 0."""
    Z = np.asarray(Z)
    H = np.zeros_like(Z)
    H[np.arange(Z.shape[0]), np.argmin(Z, axis=1)] = 1
    return H


def triangle(Z):
    """f_k(x) = max(0, mu(z) - z_k): a unit is active when it is closer than average."""
    Z = np.asarray(Z)
    return np.maximum(mu(Z) - Z, 0)


def median(z):
    """m(z) = median_k z_k, the threshold of the median-triangle code."""
    return np.median(np.asarray(z), axis=-1, keepdims=True)


def triangle_median(Z):
    """f~_k(x) = max(0, m(z) - z_k): active exactly when z_k is below the median.

    With distinct distances this leaves floor(K/2) active units for every x:
    K/2 when K is even, (K-1)/2 when K is odd, where the median centroid itself
    contributes 0.
    """
    Z = np.asarray(Z)
    return np.maximum(median(Z) - Z, 0)


def rbf(Z, sigma):
    """r_k(x) = exp(-z_k^2 / (2 sigma^2))."""
    Z = np.asarray(Z)
    return np.exp(-(Z * Z) / (2.0 * float(sigma) ** 2))


def row_l2(F):
    """Scale each row to unit L2 norm; an all-zero row is left at zero."""
    F = np.asarray(F)
    nrm = np.sqrt(np.einsum("ij,ij->i", F, F))
    safe = np.where(nrm > 0, nrm, 1.0)
    return F / safe[:, None]


def active_fraction(F):
    """Fraction of entries of F that are strictly positive."""
    F = np.asarray(F)
    return float(np.count_nonzero(F > 0) / F.size)


def active_count(Z):
    """a(x) = #{k : z_k < mu(z)}, one integer per row of Z."""
    Z = np.asarray(Z)
    return np.count_nonzero(Z < mu(Z), axis=1)


def mad(Z):
    """MAD(z) = (1/K) sum_k |z_k - mu(z)|, the mean absolute deviation from mu."""
    Z = np.asarray(Z)
    return np.abs(Z - mu(Z)).mean(axis=-1)


def sigma_for(Z, scale=1.0):
    """Sigma = scale * median, over the rows of Z, of the nearest-centroid distance."""
    Z = np.asarray(Z)
    return float(scale) * float(np.median(Z.min(axis=1)))


class ColumnZ:
    """Standardize each code column on training statistics.

    fit stores mean and std per column with the std floored at 1e-12, so a
    column that is constant on the training split (an inactive centroid) maps
    its training rows to 0 instead of dividing by zero. A test row with a
    nonzero value in such a column is divided by 1e-12 and becomes huge;
    StandardScaler would use a scale of 1 there. The sweep ran with this
    version, so it stays as it is.
    """

    def __init__(self):
        self.mean_ = None
        self.std_ = None

    def fit(self, F):
        F = _as_float(F)
        self.mean_ = F.mean(axis=0)
        self.std_ = np.maximum(F.std(axis=0), 1e-12)
        return self

    def transform(self, F):
        if self.mean_ is None:
            raise RuntimeError("ColumnZ.transform before fit")
        return (F - self.mean_) / self.std_

    def fit_transform(self, F):
        return self.fit(F).transform(F)
