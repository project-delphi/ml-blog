"""Bayesian CART: Metropolis-Hastings over single trees, leaves integrated out.

The model is Chipman, George and McCulloch (1998), as their 2001 chapter "The
Practical Implementation of Bayesian Model Selection" (section 4) sets it out:

- a node at depth d splits with probability alpha * (1 + d) ** -beta;
- its rule is a uniformly chosen available predictor, then a uniformly chosen
  available cut, where available means at least `min_leaf` rows on either side;
- leaves are conjugate: Normal means with one inverse-gamma noise variance for a
  numeric target, Beta(1, 1) probabilities for a binary one.

The moves are theirs (grow, prune, change, swap) plus a short-range shift of one
cut. They also recommend restarting from the one-leaf tree, because a chain
settles in a local mode: `sample` averages `chains` such restarts equally.

Cuts live on the grid of distinct training values, coded 0..K-1 per predictor. A
cut c sends codes <= c to the left; on new rows its threshold is the midpoint
between training values c and c + 1.
"""

from math import lgamma, log, sqrt

import numpy as np
from numba import njit

GAUSS, BERN = 0, 1
MAX_DEPTH = 60
# grow, prune, change, swap, shift
MOVES = np.array([0.25, 0.25, 0.25, 0.10, 0.15])


@njit(cache=True)
def _valid_range(col, rows, start, stop, m, small, large):
    """Cuts c with lo <= c < hi leave at least m of the rows on either side."""
    if stop - start < 2 * m:
        return 0, 0
    for k in range(m):
        small[k] = 2147483647
        large[k] = -1
    for i in range(start, stop):
        c = col[rows[i]]
        if c < small[m - 1]:
            k = m - 1
            while k > 0 and small[k - 1] > c:
                small[k] = small[k - 1]
                k -= 1
            small[k] = c
        if c > large[m - 1]:
            k = m - 1
            while k > 0 and large[k - 1] < c:
                large[k] = large[k - 1]
                k -= 1
            large[k] = c
    return small[m - 1], large[m - 1]


@njit(cache=True)
def _is_valid(j, codes, maxtie, rows, start, stop, m, small, large):
    """Whether predictor j has an available cut for these rows."""
    # The rows from the m-th smallest to the m-th largest can only all be tied if
    # some value repeats that often, so most predictors need no scan.
    if maxtie[j] < stop - start - 2 * m + 2:
        return True
    lo, hi = _valid_range(codes[j], rows, start, stop, m, small, large)
    return hi > lo


@njit(cache=True)
def _count_valid(codes, maxtie, rows, start, stop, m, small, large):
    if stop - start < 2 * m:
        return 0
    nv = 0
    for j in range(codes.shape[0]):
        if _is_valid(j, codes, maxtie, rows, start, stop, m, small, large):
            nv += 1
    return nv


@njit(cache=True)
def _splittable(codes, maxtie, rows, start, stop, m, small, large):
    if stop - start < 2 * m:
        return False
    for j in range(codes.shape[0]):
        if _is_valid(j, codes, maxtie, rows, start, stop, m, small, large):
            return True
    return False


@njit(cache=True)
def _draw_rule(codes, maxtie, rows, start, stop, m, small, large, nv):
    """A rule from the prior: a uniform valid predictor, then a uniform valid cut."""
    k = np.random.randint(nv)
    for j in range(codes.shape[0]):
        if _is_valid(j, codes, maxtie, rows, start, stop, m, small, large):
            if k == 0:
                lo, hi = _valid_range(codes[j], rows, start, stop, m, small, large)
                return j, lo + np.random.randint(hi - lo), hi - lo
            k -= 1
    return -1, -1, 0


@njit(cache=True)
def _leaf_terms(kind, n, sy, syy, a, lg):
    """Log marginal likelihood of a leaf, and its share of the pooled residual sum."""
    if kind == BERN:
        n1 = int(sy + 0.5)
        return lg[n1 + 1] + lg[n - n1 + 1] - lg[n + 2], 0.0
    mean = sy / n
    ss = syy - n * mean * mean + n * a / (n + a) * mean * mean
    return 0.5 * (log(a) - log(n + a)), ss


@njit(cache=True)
def _pooled(kind, n, nu, lam, ss):
    """The part of the Gaussian marginal likelihood that pools every leaf."""
    if kind == BERN:
        return 0.0
    return -0.5 * (n + nu) * log(nu * lam + ss)


@njit(cache=True)
def _hash_tree(var, cut, left, right):
    """A 64-bit fingerprint of the tree, from its preorder rules (tests only)."""
    h = np.int64(1469598103)
    stack = np.empty(256, np.int64)
    stack[0] = 0
    top = 1
    while top > 0:
        top -= 1
        u = stack[top]
        token = 0 if var[u] < 0 else 1 + (var[u] + 1) * 4096 + cut[u]
        h = h * np.int64(1099511627) + np.int64(token) + np.int64(7)
        if var[u] >= 0:
            stack[top] = right[u]
            stack[top + 1] = left[u]
            top += 2
    return h


@njit(cache=True)
def _run_chain(
    kind, codes, ncodes, maxtie, y, test, logps, log1ps, a, nu, lam, m, burn, keep,
    thin, seed, moves,
):  # fmt: skip
    """One restart from the one-leaf tree."""
    np.random.seed(seed)
    n, n_test = y.size, test.shape[1]
    size = max(2 * (n // m) + 1, 3)
    lg = np.array([0.0] + [lgamma(k) for k in range(1, n + 4)])
    var = np.full(size, -1, np.int64)
    cut = np.zeros(size, np.int64)
    left = np.full(size, -1, np.int64)
    right = np.full(size, -1, np.int64)
    parent = np.full(size, -1, np.int64)
    depth = np.zeros(size, np.int64)
    alive = np.zeros(size, np.bool_)
    cnt = np.zeros(size, np.int64)
    sy, syy = np.zeros(size), np.zeros(size)
    lp, ll, ss = np.zeros(size), np.zeros(size), np.zeros(size)
    # the same terms for a proposed subtree
    cnt2 = np.zeros(size, np.int64)
    sy2, syy2 = np.zeros(size), np.zeros(size)
    lp2, ll2, ss2 = np.zeros(size), np.zeros(size), np.zeros(size)
    node_of = np.zeros(n, np.int64)
    node_of2 = np.zeros(n, np.int64)
    rows, tmp = np.empty(n, np.int64), np.empty(n, np.int64)
    small, large = np.empty(m, np.int64), np.empty(m, np.int64)
    leaves, internals = np.empty(size, np.int64), np.empty(size, np.int64)
    nogs = np.empty(size, np.int64)
    pair_p, pair_c = np.empty(size, np.int64), np.empty(size, np.int64)
    st_node = np.empty(size + 2, np.int64)
    st_lo, st_hi = np.empty(size + 2, np.int64), np.empty(size + 2, np.int64)
    visited = np.empty(size, np.int64)
    inside = np.zeros(size, np.bool_)
    free = np.empty(size, np.int64)
    n_free = 0
    for u in range(size - 1, 0, -1):
        free[n_free] = u
        n_free += 1

    alive[0] = True
    cnt[0] = n
    for i in range(n):
        rows[i] = i
        sy[0] += y[i]
        syy[0] += y[i] * y[i]
    ll[0], ss[0] = _leaf_terms(kind, n, sy[0], syy[0], a, lg)
    if _splittable(codes, maxtie, rows, 0, n, m, small, large):
        lp[0] = log1ps[0]
    total_ss = ss[0]
    leaves[0] = 0
    nb, ni, nw, npair = 1, 0, 0, 0

    pred = np.zeros(n_test)
    draws = np.zeros((keep if kind == GAUSS else 0, n_test), np.float32)
    trace = np.zeros((keep, 2))
    prints = np.zeros(keep, np.int64)
    accepted = np.zeros(5)
    cum = np.cumsum(moves)
    log_gp = log(moves[1] / moves[0])
    leaf_mean, leaf_draw = np.zeros(size), np.zeros(size)
    saved = 0

    for step in range(burn + keep * thin):
        r = np.random.random()
        move = 0
        while move < 4 and r > cum[move]:
            move += 1
        reshape = False

        if move == 0:  # grow: split a leaf with a rule drawn from the prior
            u = leaves[np.random.randint(nb)]
            d = depth[u]
            nr = 0
            for i in range(n):
                if node_of[i] == u:
                    rows[nr] = i
                    nr += 1
            nv = _count_valid(codes, maxtie, rows, 0, nr, m, small, large)
            if nv > 0 and d + 1 < MAX_DEPTH:
                j, c, width = _draw_rule(
                    codes, maxtie, rows, 0, nr, m, small, large, nv
                )
                k, t = 0, 0
                syl = syyl = 0.0
                for i in range(nr):
                    row = rows[i]
                    if codes[j, row] <= c:
                        rows[k] = row
                        k += 1
                        syl += y[row]
                        syyl += y[row] * y[row]
                    else:
                        tmp[t] = row
                        t += 1
                for i in range(t):
                    rows[k + i] = tmp[i]
                syr, syyr = sy[u] - syl, syy[u] - syyl
                lll, ssl = _leaf_terms(kind, k, syl, syyl, a, lg)
                llr, ssr = _leaf_terms(kind, t, syr, syyr, a, lg)
                lpl = lpr = 0.0
                if _splittable(codes, maxtie, rows, 0, k, m, small, large):
                    lpl = log1ps[d + 1]
                if _splittable(codes, maxtie, rows, k, nr, m, small, large):
                    lpr = log1ps[d + 1]
                nw_new = nw + 1
                if parent[u] >= 0:
                    q = parent[u]
                    sib = right[q] if left[q] == u else left[q]
                    if var[sib] < 0:
                        nw_new -= 1
                new_ss = total_ss - ss[u] + ssl + ssr
                # the rule's prior and proposal probabilities cancel
                log_a = (
                    logps[d] + lpl + lpr - log1ps[d]
                    + lll + llr - ll[u]
                    + _pooled(kind, n, nu, lam, new_ss)
                    - _pooled(kind, n, nu, lam, total_ss)
                    + log(nb) - log(nw_new) + log_gp
                )  # fmt: skip
                if log(np.random.random()) < log_a:
                    n_free -= 2
                    ul, ur = free[n_free + 1], free[n_free]
                    for v in (ul, ur):
                        alive[v] = True
                        var[v] = -1
                        parent[v] = u
                        depth[v] = d + 1
                    var[u], cut[u], left[u], right[u] = j, c, ul, ur
                    lp[u] = logps[d] - log(nv) - log(width)
                    ll[u] = ss[u] = 0.0
                    cnt[ul], sy[ul], syy[ul], lp[ul], ll[ul], ss[ul] = (
                        k, syl, syyl, lpl, lll, ssl,
                    )  # fmt: skip
                    cnt[ur], sy[ur], syy[ur], lp[ur], ll[ur], ss[ur] = (
                        t, syr, syyr, lpr, llr, ssr,
                    )  # fmt: skip
                    for i in range(k):
                        node_of[rows[i]] = ul
                    for i in range(k, nr):
                        node_of[rows[i]] = ur
                    total_ss = new_ss
                    reshape = True

        elif move == 1:  # prune: merge a pair of sibling leaves
            if nw > 0:
                u = nogs[np.random.randint(nw)]
                d = depth[u]
                ul, ur = left[u], right[u]
                nm, sm, ssm = cnt[ul] + cnt[ur], sy[ul] + sy[ur], syy[ul] + syy[ur]
                llm, sm_res = _leaf_terms(kind, nm, sm, ssm, a, lg)
                new_ss = total_ss - ss[ul] - ss[ur] + sm_res
                log_a = (
                    log1ps[d] - logps[d] - lp[ul] - lp[ur]
                    + llm - ll[ul] - ll[ur]
                    + _pooled(kind, n, nu, lam, new_ss)
                    - _pooled(kind, n, nu, lam, total_ss)
                    + log(nw) - log(nb - 1) - log_gp
                )  # fmt: skip
                if log(np.random.random()) < log_a:
                    for i in range(n):
                        if node_of[i] == ul or node_of[i] == ur:
                            node_of[i] = u
                    var[u] = -1
                    cnt[u], sy[u], syy[u] = nm, sm, ssm
                    lp[u], ll[u], ss[u] = log1ps[d], llm, sm_res
                    alive[ul] = alive[ur] = False
                    free[n_free], free[n_free + 1] = ul, ur
                    n_free += 2
                    total_ss = new_ss
                    reshape = True

        elif ni > 0 and (move != 3 or npair > 0):  # change, swap or shift a rule
            child = -1
            if move == 3:
                k = np.random.randint(npair)
                u, child = pair_p[k], pair_c[k]
            else:
                u = internals[np.random.randint(ni)]
            # the rows that reach u
            st_node[0] = u
            top, nvis = 1, 0
            while top > 0:
                top -= 1
                v = st_node[top]
                visited[nvis] = v
                nvis += 1
                inside[v] = True
                if var[v] >= 0:
                    st_node[top], st_node[top + 1] = right[v], left[v]
                    top += 2
            nr = 0
            for i in range(n):
                if inside[node_of[i]]:
                    rows[nr] = i
                    nr += 1
            old_lp = old_ll = old_ss = 0.0
            for k in range(nvis):
                v = visited[k]
                inside[v] = False
                old_lp += lp[v]
                old_ll += ll[v]
                old_ss += ss[v]

            old_var, old_cut = var[u], cut[u]
            if move == 2:
                nv = _count_valid(codes, maxtie, rows, 0, nr, m, small, large)
                j, c, width = _draw_rule(
                    codes, maxtie, rows, 0, nr, m, small, large, nv
                )
                var[u], cut[u] = j, c
            elif move == 3:
                var[u], cut[u] = var[child], cut[child]
                var[child], cut[child] = old_var, old_cut
            else:
                w = max(1, ncodes[old_var] // 10)
                delta = 1 + np.random.randint(w)
                cut[u] = old_cut + (delta if np.random.random() < 0.5 else -delta)

            # route the rows through the changed subtree
            ok = True
            new_lp = new_ll = new_ss_sub = 0.0
            st_node[0], st_lo[0], st_hi[0] = u, 0, nr
            top = 1
            while top > 0 and ok:
                top -= 1
                v, s, e = st_node[top], st_lo[top], st_hi[top]
                if var[v] >= 0:
                    j = var[v]
                    lo, hi = _valid_range(codes[j], rows, s, e, m, small, large)
                    if cut[v] < lo or cut[v] >= hi:
                        ok = False
                        break
                    nv = _count_valid(codes, maxtie, rows, s, e, m, small, large)
                    lp2[v] = logps[depth[v]] - log(nv) - log(hi - lo)
                    ll2[v] = ss2[v] = 0.0
                    k, t = s, 0
                    for i in range(s, e):
                        row = rows[i]
                        if codes[j, row] <= cut[v]:
                            rows[k] = row
                            k += 1
                        else:
                            tmp[t] = row
                            t += 1
                    for i in range(t):
                        rows[k + i] = tmp[i]
                    st_node[top], st_lo[top], st_hi[top] = right[v], k, e
                    st_node[top + 1], st_lo[top + 1], st_hi[top + 1] = left[v], s, k
                    top += 2
                else:
                    a1 = a2 = 0.0
                    for i in range(s, e):
                        row = rows[i]
                        a1 += y[row]
                        a2 += y[row] * y[row]
                        node_of2[row] = v
                    cnt2[v], sy2[v], syy2[v] = e - s, a1, a2
                    ll2[v], ss2[v] = _leaf_terms(kind, e - s, a1, a2, a, lg)
                    lp2[v] = 0.0
                    if _splittable(codes, maxtie, rows, s, e, m, small, large):
                        lp2[v] = log1ps[depth[v]]
                new_lp += lp2[v]
                new_ll += ll2[v]
                new_ss_sub += ss2[v]

            take = False
            if ok:
                if move == 2:
                    # drawn from the prior, so the rule at u cancels
                    new_lp -= lp2[u]
                    old_lp -= lp[u]
                new_ss = total_ss - old_ss + new_ss_sub
                log_a = (
                    new_lp - old_lp + new_ll - old_ll
                    + _pooled(kind, n, nu, lam, new_ss)
                    - _pooled(kind, n, nu, lam, total_ss)
                )  # fmt: skip
                take = log(np.random.random()) < log_a
            if take:
                for k in range(nvis):
                    v = visited[k]
                    lp[v], ll[v], ss[v] = lp2[v], ll2[v], ss2[v]
                    if var[v] < 0:
                        cnt[v], sy[v], syy[v] = cnt2[v], sy2[v], syy2[v]
                for i in range(nr):
                    node_of[rows[i]] = node_of2[rows[i]]
                total_ss = new_ss
                accepted[move] += 1
            else:
                if move == 3:
                    var[child], cut[child] = var[u], cut[u]
                var[u], cut[u] = old_var, old_cut

        if reshape:
            accepted[move] += 1
            nb = ni = nw = npair = 0
            total_ss = 0.0  # re-summed here, so rounding cannot accumulate
            for u in range(size):
                if not alive[u]:
                    continue
                total_ss += ss[u]
                if var[u] < 0:
                    leaves[nb] = u
                    nb += 1
                    continue
                internals[ni] = u
                ni += 1
                ul, ur = left[u], right[u]
                if var[ul] < 0 and var[ur] < 0:
                    nogs[nw] = u
                    nw += 1
                for v in (ul, ur):
                    if var[v] >= 0:
                        pair_p[npair], pair_c[npair] = u, v
                        npair += 1

        if step >= burn and (step - burn + 1) % thin == 0:
            sigma = 1.0
            if kind == GAUSS:
                shape = 0.5 * (n + nu)
                sigma = sqrt(
                    0.5 * (nu * lam + total_ss) / np.random.standard_gamma(shape)
                )
            logpost = _pooled(kind, n, nu, lam, total_ss)
            for k in range(nb):
                u = leaves[k]
                if kind == BERN:
                    leaf_mean[u] = (sy[u] + 1.0) / (cnt[u] + 2.0)
                else:
                    leaf_mean[u] = sy[u] / (cnt[u] + a)
                    leaf_draw[u] = (
                        leaf_mean[u]
                        + sigma / sqrt(cnt[u] + a) * np.random.standard_normal()
                    )
                logpost += lp[u] + ll[u]
            for k in range(ni):
                logpost += lp[internals[k]]
            for i in range(n_test):
                u = 0
                while var[u] >= 0:
                    u = left[u] if test[var[u], i] <= cut[u] else right[u]
                pred[i] += leaf_mean[u]
                if kind == GAUSS:
                    draws[saved, i] = leaf_draw[u] + sigma * np.random.standard_normal()
            trace[saved, 0] = logpost
            trace[saved, 1] = nb
            prints[saved] = _hash_tree(var, cut, left, right)
            saved += 1
    return pred / keep, draws, trace, accepted, prints


def encode(x_train, x_test):
    """Code each predictor on the grid of its distinct training values."""
    p = x_train.shape[1]
    train = np.empty((p, len(x_train)), np.int64)
    test = np.empty((p, len(x_test)), np.int64)
    ncodes, maxtie = np.empty(p, np.int64), np.empty(p, np.int64)
    for j in range(p):
        values, train[j], counts = np.unique(
            x_train[:, j], return_inverse=True, return_counts=True
        )
        mid = 0.5 * (values[1:] + values[:-1])
        test[j] = np.searchsorted(mid, x_test[:, j], side="left")
        ncodes[j], maxtie[j] = len(values), counts.max()
    return train, test, ncodes, maxtie


def sample(
    x_train, y_train, x_test, binary, *, alpha=0.95, beta=1.0, min_leaf=5, chains=20,
    burn=1000, keep=100, thin=20, seed=0, nu=3.0, a=0.25, sigma_q=0.9,
):  # fmt: skip
    """Posterior predictive draws and means for `x_test`, over all restarts.

    A numeric target is standardised with the training rows. Its noise prior puts
    probability `sigma_q` on the noise being smaller than the target's own spread,
    and `a` is the weight, in rows, of the prior mean in each leaf.
    """
    from scipy.stats import chi2

    y_train = np.asarray(y_train, float)
    centre, scale = (0.0, 1.0) if binary else (y_train.mean(), y_train.std())
    y = (y_train - centre) / scale
    train, test, ncodes, maxtie = encode(np.asarray(x_train), np.asarray(x_test))
    d = np.arange(MAX_DEPTH + 1)
    ps = alpha * (1.0 + d) ** -beta
    lam = chi2.ppf(1 - sigma_q, nu) / nu
    seeds = np.random.SeedSequence(seed).generate_state(chains)
    out = [
        _run_chain(
            BERN if binary else GAUSS, train, ncodes, maxtie, y, test, np.log(ps),
            np.log1p(-ps), a, nu, lam, min_leaf, burn, keep, thin, int(s), MOVES,
        )
        for s in seeds
    ]  # fmt: skip
    by_chain = centre + scale * np.array([o[0] for o in out])
    return {
        "mean": by_chain.mean(0),
        "by_chain": by_chain,
        "draws": centre + scale * np.concatenate([o[1] for o in out]),
        "logpost": np.array([o[2][:, 0] for o in out]),
        "leaves": np.array([o[2][:, 1] for o in out]),
        "accepted": np.array([o[3] for o in out]) / (burn + keep * thin) / MOVES,
        "prints": np.array([o[4] for o in out]),
    }
