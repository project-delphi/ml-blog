import itertools

import numpy as np
import pandas as pd
import pytest
from contrasting import data, effects, rbridge, report, simulate, twosample
from scipy import stats


def brute_force_delta(a, b):
    pairs = list(itertools.product(a, b))
    return (sum(x > y for x, y in pairs) - sum(x < y for x, y in pairs)) / len(pairs)


def test_cliffs_delta_matches_pair_counting():
    rng = np.random.default_rng(0)
    a, b = rng.normal(0.5, 1, 40), rng.integers(-2, 3, 30)  # ties included
    assert effects.cliffs_delta(a, b) == pytest.approx(brute_force_delta(a, b))


def test_cohens_d_on_a_known_shift():
    a, b = np.array([1.0, 2, 3, 4, 5]), np.array([1.0, 2, 3, 4, 5]) - 1
    assert effects.cohens_d(a, b) == pytest.approx(1 / np.std(a, ddof=1))


def test_effects_are_signed_towards_a():
    a, b = np.arange(10) + 5.0, np.arange(10.0)
    assert effects.cohens_d(a, b) > 0
    assert effects.auc(a, b) > 0.5
    assert effects.detection_log_odds([1, 1, 1, 0], [0, 0, 0, 1]) > 0


def test_profile_table_layout():
    df = pd.DataFrame({"x": [1.0, 2, 3, 4], "y": [0.0, 0, 1, 1]})
    table = effects.profile_table(df, ["a", "a", "b", "b"], ["x", "y"])
    assert list(table.columns) == ["a", "b", "All"]
    assert table.loc["n"].tolist() == ["2", "2", "4"]
    assert table.loc["x", "a"] == "1.5 (0.7)"


def test_null_generators_are_seeded():
    X1, l1 = simulate.cluster_null(100, 5, 2, seed=3)
    X2, l2 = simulate.cluster_null(100, 5, 2, seed=3)
    assert np.array_equal(X1, X2) and np.array_equal(l1, l2)
    X, g = simulate.shifted_groups(10, 4, shift=2.0, informative=1, seed=0)
    assert X.shape == (10, 4) and g.sum() == 5


def test_report_returns_plain_strings():
    assert report.num(np.float64(0.123456)) == "0.12"
    assert report.pval(1e-5) == "p < 0.001"
    assert report.span([0.11, 0.114]) == "0.11"
    assert report.span([0.1, 0.3]) == "0.10–0.30"


def test_penguins_is_committed_and_complete():
    df = data.penguins()
    assert set(data.PENGUIN_FEATURES) <= set(df.columns)
    assert df[data.PENGUIN_FEATURES].notna().all().all()
    assert set(df["species"].cat.categories) == {"Adelie", "Chinstrap", "Gentoo"}


@pytest.mark.skipif(not rbridge.available(), reason="no Rscript")
def test_selective_test_is_less_extreme_than_naive_on_a_null():
    X, _ = simulate.cluster_null(60, 2, 2, seed=1)
    out = rbridge.hier_selective_test(X, k=3, k1=1, k2=2)
    assert len(out["labels"]) == 60
    assert out["naive_pval"] < 0.05  # clustering then testing "finds" a difference
    assert out["pval"] > out["naive_pval"]


def test_loaders_return_fresh_objects():
    a = data.penguins()
    a.loc[0, "bill_length_mm"] = -1.0
    assert data.penguins().loc[0, "bill_length_mm"] != -1.0


def _r_has(pkg):
    if not rbridge.available():
        return False
    import subprocess

    code = f'cat(requireNamespace("{pkg}", quietly=TRUE))'
    out = subprocess.run(
        [str(rbridge.rscript()), "-e", code], capture_output=True, text=True
    )
    return out.stdout.strip() == "TRUE"


@pytest.mark.skipif(not _r_has("CADET"), reason="CADET not installed")
def test_kmeans_feature_tests_shapes_and_null_behaviour():
    X = simulate.null_blob(60, 3, seed=2)
    (out,) = rbridge.kmeans_feature_tests([X], k=2, sig=1.0, seed=1)
    assert out["clusters"].shape == (60,) and set(out["clusters"]) == {1, 2}
    assert out["p_naive"].shape == out["p_selective"].shape == (3,)
    assert ((out["p_selective"] >= 0) & (out["p_selective"] <= 1)).all()


def test_per_feature_matches_the_one_feature_helpers():
    rng = np.random.default_rng(3)
    A = np.maximum(rng.normal(0.3, 1, (40, 4)), 0)
    B = np.maximum(rng.normal(0.0, 1, (60, 4)), 0)
    out = effects.per_feature(A, B, names=list("wxyz"))
    for j, name in enumerate("wxyz"):
        assert out.loc[name, "d"] == pytest.approx(effects.cohens_d(A[:, j], B[:, j]))
        assert out.loc[name, "auc"] == pytest.approx(effects.auc(A[:, j], B[:, j]))
        detected = A[:, j][A[:, j] > 0]
        assert out.loc[name, "pos_mean_a"] == pytest.approx(detected.mean())
    assert (out["q"] >= out["p"]).all()


def test_per_feature_leaves_constant_features_untested():
    rng = np.random.default_rng(4)
    A = np.column_stack([rng.normal(1, 1, 30), np.zeros(30)])
    B = np.column_stack([rng.normal(0, 1, 30), np.zeros(30)])
    out = effects.per_feature(A, B)
    assert np.isnan(out.loc[1, ["d", "p", "q"]].astype(float)).all()
    assert out.loc[0, "q"] == pytest.approx(out.loc[0, "p"])  # one testable feature


def test_hotelling_with_one_feature_is_the_t_test():
    rng = np.random.default_rng(5)
    a, b = rng.normal(0.4, 1, (30, 1)), rng.normal(0, 1, (45, 1))
    out = twosample.hotelling(a, b)
    t = stats.ttest_ind(a[:, 0], b[:, 0])
    assert out["p"] == pytest.approx(t.pvalue)
    assert out["T2"] == pytest.approx(t.statistic**2)


def test_all_feature_tests_see_a_large_shift_and_not_a_null():
    rng = np.random.default_rng(6)
    a, b = rng.normal(0, 1, (80, 2)), rng.normal(0, 1, (80, 2))
    shifted = b + 1.0
    assert twosample.min_feature_test(a, shifted) < 0.001
    assert twosample.hotelling(a, shifted)["p"] < 0.001
    assert twosample.energy_test(a, shifted, seed=1)["p"] < 0.01
    assert twosample.classifier_test(a, shifted, seed=1)["accuracy"] > 0.7
    assert twosample.hotelling(a, b)["p"] > 0.01


def test_energy_distance_matches_dcor():
    import dcor

    rng = np.random.default_rng(7)
    a, b = rng.normal(0, 1, (25, 3)), rng.normal(0.5, 1.5, (35, 3))
    assert twosample.energy_distance(a, b) == pytest.approx(dcor.energy_distance(a, b))
    ours = twosample.energy_test(a, b, resamples=499, seed=1)["p"]
    theirs = dcor.homogeneity.energy_test(
        a, b, num_resamples=499, random_state=1
    ).pvalue
    assert abs(ours - theirs) < 0.03


def test_cohens_d_columns_matches_cohens_d():
    rng = np.random.default_rng(8)
    A, B = rng.normal(0.5, 1, (20, 3)), rng.normal(0, 2, (30, 3))
    d = effects.cohens_d_columns(A, B)
    assert d == pytest.approx([effects.cohens_d(A[:, j], B[:, j]) for j in range(3)])


def test_stability_selection_splits_twins_and_grouping_rejoins_them():
    from contrasting import select

    rng = np.random.default_rng(9)
    n = 300
    signal = rng.standard_normal(n)
    twin = signal + 0.1 * rng.standard_normal(n)  # nearly a copy of the signal
    noise = rng.standard_normal((n, 4))
    Z = np.column_stack([signal, twin, noise])
    Z = (Z - Z.mean(0)) / Z.std(0)
    y = (signal + 0.5 * rng.standard_normal(n) > 0).astype(int)
    names = ["signal", "twin", "n1", "n2", "n3", "n4"]
    groups = select.correlation_groups(Z, names, cut=0.5)
    assert groups["signal"] == groups["twin"] and groups.nunique() == 5
    alone = select.stability_selection(Z, y, names, C=0.05, seed=1)
    together = select.stability_selection(Z, y, names, C=0.05, seed=1, groups=groups)
    assert together[groups["signal"]] == 1.0
    assert min(alone["signal"], alone["twin"]) < together[groups["signal"]]
    assert alone[["n1", "n2", "n3", "n4"]].max() < 0.5


def test_module_score_finds_planted_features_and_shrinkage_drops_features():
    from contrasting import highdim
    from sklearn.neighbors import NearestCentroid

    rng = np.random.default_rng(10)
    X = rng.standard_normal((40, 300))
    y = np.repeat([0, 1], 20)
    X[y == 1, :5] += 3.0  # five features raised in class 1
    ms = highdim.ModuleScore(k=5).fit(X, y)
    assert set(ms.up_) == set(range(5))
    score = ms.transform(X)[:, 0]
    assert score[y == 1].min() > score[y == 0].max()
    masks = [
        highdim.shrunken_genes(NearestCentroid(shrink_threshold=t).fit(X, y))
        for t in (0.5, 2, 4)
    ]
    kept = [m.sum() for m in masks]
    assert kept[0] > kept[1] > kept[2] >= 1
    assert set(np.flatnonzero(masks[2])) <= set(range(5))  # only planted survive


def test_log_odds_dirichlet_is_antisymmetric_and_shrinks_rare_features():
    from contrasting import text

    a = np.array([500, 50, 5, 1, 1000])
    b = np.array([100, 10, 1, 0, 1000])
    d_ab, z_ab = text.log_odds_dirichlet(a, b)
    d_ba, _ = text.log_odds_dirichlet(b, a)
    assert d_ab == pytest.approx(-d_ba)
    assert d_ab[0] > d_ab[1] > d_ab[2] > 0  # same 5:1 ratio, less evidence, less delta
    assert abs(z_ab[0]) > abs(z_ab[2])


def test_a_prior_from_the_clusters_own_counts_cannot_shrink_one_cluster_features():
    from contrasting import text

    a = np.array([1, 10, 100, 2000.0])  # first three are never seen in cluster B
    b = np.array([0, 0, 0, 2000.0])
    own = 1000 * (a + b) / (a + b).sum()
    d_own, _ = text.log_odds_dirichlet(a, b, prior=own)
    d_flat, _ = text.log_odds_dirichlet(a, b, prior=1.0)
    assert d_own[0] == pytest.approx(d_own[1], rel=0.01)  # seen once = seen ten times
    assert d_flat[0] < d_flat[1] < d_flat[2]


def test_min_attainable_p_matches_fisher_exact():
    from contrasting import text

    n_a, n_b = 30, 20
    for s in (1, 3, 6):
        in_smaller = [[0, n_a], [s, n_b - s]]  # every one of s documents in cluster B
        in_larger = [[s, n_a - s], [0, n_b]]
        fisher = stats.fisher_exact(in_smaller, alternative="less").pvalue
        assert text.min_attainable_p(s, n_a, n_b) == pytest.approx(fisher)
        assert fisher < stats.fisher_exact(in_larger, alternative="greater").pvalue
        assert text.min_attainable_p(s, n_b, n_a) == pytest.approx(fisher)


def test_wasserstein_parts_separate_shift_scale_and_shape():
    from contrasting import shape

    a = np.random.default_rng(0).normal(size=400)
    shifted = shape.wasserstein_parts(a + 2, a)
    assert shifted["location"] == pytest.approx(4) and shifted[
        "shape"
    ] == pytest.approx(0, abs=1e-9)
    scaled = shape.wasserstein_parts(3 * a, a)
    assert scaled["size"] > 0 and scaled["shape"] == pytest.approx(0, abs=1e-9)
    skewed = shape.wasserstein_parts(np.exp(a), a)
    assert skewed["shape"] > 0.05
    for w in (shifted, scaled, skewed):
        assert w["location"] + w["size"] + w["shape"] == pytest.approx(w["total"])


def test_shift_function_recovers_a_pure_shift():
    from contrasting import shape

    a = np.random.default_rng(1).normal(size=300)
    sf = shape.shift_function(a - 1.5, a, resamples=200)
    assert sf["diff"] == pytest.approx(np.full(9, -1.5))
    assert (sf["lo"] <= sf["diff"]).all() and (sf["diff"] <= sf["hi"]).all()


def test_beyond_the_mean_matches_scipy():
    from contrasting import shape

    rng = np.random.default_rng(2)
    a, b = rng.normal(size=50), rng.normal(size=60)
    tests = shape.beyond_the_mean(a, b, resamples=0)
    assert tests["Welch t"] == pytest.approx(
        stats.ttest_ind(a, b, equal_var=False).pvalue
    )
    assert 0.001 <= tests["Anderson-Darling"] <= 0.25


def test_pseudo_observations_ignore_increasing_transforms():
    from contrasting import dependence

    X = np.random.default_rng(3).normal(size=(80, 2))
    U = dependence.pseudo_observations(X)
    assert ((U > 0) & (U < 1)).all()
    assert dependence.pseudo_observations(
        np.c_[np.exp(X[:, 0]), X[:, 1] ** 3]
    ) == pytest.approx(U)


def test_fisher_z_test_is_zero_for_equal_correlations_and_symmetric():
    from contrasting import dependence

    same = dependence.fisher_z_test(0.4, 50, 0.4, 80)
    assert same["z"] == pytest.approx(0) and same["p"] == pytest.approx(1)
    ab, ba = (
        dependence.fisher_z_test(0.1, 85, 0.65, 119),
        dependence.fisher_z_test(0.65, 119, 0.1, 85),
    )
    assert ab["z"] == pytest.approx(-ba["z"]) and ab["p"] == pytest.approx(ba["p"])
    assert ab["p"] < 0.001


def test_differential_correlation_lists_every_pair():
    from contrasting import dependence

    rng = np.random.default_rng(4)
    A, B = rng.normal(size=(60, 4)), rng.normal(size=(70, 4))
    table = dependence.differential_correlation(A, B, list("wxyz"))
    assert len(table) == 6
    assert table.loc["w – x", "r_a"] == pytest.approx(
        np.corrcoef(A[:, 0], A[:, 1])[0, 1]
    )


def test_permanova_and_permdisp_match_scikit_bio():
    skbio = pytest.importorskip("skbio")
    from contrasting import multivariate as mv
    from scipy.spatial.distance import cdist
    from skbio.stats.distance import permanova, permdisp

    rng = np.random.default_rng(5)
    A, B = rng.normal(size=(30, 3)), rng.normal(0.4, 1.5, size=(45, 3))
    X = np.vstack([A, B])
    dm = skbio.DistanceMatrix(cdist(X, X), ids=[str(i) for i in range(len(X))])
    groups = ["a"] * len(A) + ["b"] * len(B)
    ref_f = permanova(dm, groups, permutations=0)["test statistic"]
    ref_d = permdisp(dm, groups, test="centroid", permutations=0)["test statistic"]
    assert mv.permanova(A, B, 99)["F"] == pytest.approx(ref_f)
    assert mv.permdisp(A, B, 99)["F"] == pytest.approx(ref_d)


def test_contrastive_directions_reduce_to_pca_and_find_target_only_variance():
    from contrasting import multivariate as mv

    rng = np.random.default_rng(6)
    shared = rng.normal(size=(200, 1)) * [3, 3, 0]
    target = shared + rng.normal(size=(200, 3)) * [0.5, 0.5, 2]
    background = rng.normal(size=(200, 1)) * [3, 3, 0] + rng.normal(size=(200, 3)) * 0.5
    pc, _ = mv.contrastive_directions(target, background, alpha=0)
    cpc, _ = mv.contrastive_directions(target, background, alpha=1)
    top = np.linalg.eigh(np.cov(target, rowvar=False))[1][:, -1]
    assert abs(pc[:, 0] @ top) == pytest.approx(1)
    assert abs(cpc[2, 0]) > 0.95  # the third feature varies in the target only


def test_mmd_witness_is_positive_where_a_is_denser():
    from contrasting import multivariate as mv

    rng = np.random.default_rng(7)
    A, B = rng.normal(-2, 1, size=(100, 2)), rng.normal(2, 1, size=(100, 2))
    w = mv.mmd_witness(np.array([[-2.0, -2.0], [2.0, 2.0]]), A, B)
    assert w[0] > 0 > w[1]


def test_min_feature_test_ignores_features_constant_in_both_groups():
    from contrasting import twosample

    rng = np.random.default_rng(8)
    A, B = rng.normal(2, 1, (40, 3)), rng.normal(0, 1, (40, 3))
    A[:, 2] = B[:, 2] = 0.0
    assert twosample.min_feature_test(A, B) < 1e-6


def test_min_attainable_p_with_more_documents_than_the_smaller_cluster():
    from contrasting import text

    n_a, n_b, s = 10, 1000, 20
    p = text.min_attainable_p(s, n_a, n_b)
    table = [[n_a, 0], [s - n_a, n_b - (s - n_a)]]  # cluster A full of the feature
    assert p > 0
    assert p == pytest.approx(stats.fisher_exact(table, alternative="greater").pvalue)


def test_cohens_d_is_nan_when_both_groups_are_constant():
    from contrasting import effects

    A = np.c_[np.zeros(5), np.arange(5.0)]
    B = np.c_[np.ones(5), np.arange(5.0) + 1]
    d = effects.cohens_d_columns(A, B)
    assert np.isnan(d[0]) and np.isfinite(d[1])


def test_numeric_cluster_labels_sort_numerically():
    from contrasting import effects

    assert effects._ordered([10, 2, 1, 0]) == [0, 1, 2, 10]
    assert effects._ordered(["B", "A", "C"]) == ["A", "B", "C"]


def test_copula_tools_ignore_increasing_transforms():
    from contrasting import copula

    A = simulate.copula_pair(120, "gaussian", 0.7, 2)
    B = simulate.copula_pair(120, "clayton", 2.0, 3)
    warped = np.column_stack([np.exp(B[:, 0]), B[:, 1] ** 3])
    assert copula.cvm_statistic(
        copula.pseudo_observations(A), copula.pseudo_observations(B)
    ) == pytest.approx(
        copula.cvm_statistic(
            copula.pseudo_observations(A), copula.pseudo_observations(warped)
        )
    )
    assert copula.tail_dependence(B) == copula.tail_dependence(warped)
    assert copula.corner_counts(B).sum() == len(B)


def test_simulated_copulas_have_their_dependence():
    from contrasting import copula

    g = simulate.copula_pair(4000, "gaussian", 0.7, 0)
    c = simulate.copula_pair(4000, "clayton", simulate.clayton_matching(0.7), 1)
    tau = 2 / np.pi * np.arcsin(0.7)
    assert stats.kendalltau(*g.T)[0] == pytest.approx(tau, abs=0.03)
    assert stats.kendalltau(*c.T)[0] == pytest.approx(tau, abs=0.03)
    assert (
        copula.tail_dependence(c, 0.05)["lower"]
        > copula.tail_dependence(g, 0.05)["lower"]
    )


def test_stein_kernel_is_centred_under_the_model_and_scores_are_gradients():
    from contrasting import stein

    rng = np.random.default_rng(0)
    X = rng.standard_normal((1500, 2))
    K = stein.stein_kernel(X, -X)
    assert (K.sum() - np.trace(K)) / (len(X) * (len(X) - 1)) == pytest.approx(
        0, abs=0.01
    )
    assert stein.ksd(X + 0.5, -(X + 0.5)) > 0.1
    Y = rng.standard_normal((7, 2))
    assert stein.stein_kernel(X[:5], -X[:5], Y, -Y) == pytest.approx(
        stein.stein_kernel(np.vstack([X[:5], Y]), -np.vstack([X[:5], Y]))[:5, 5:]
    )
    shifted = X[:400] + [1.0, 0.0]  # more mass to the right of the model's centre
    w = stein.stein_witness(np.array([[1.0, 0.0], [-1.5, 0.0]]), shifted, X)
    assert w[0] > 0 > w[1]
    data, pt, h, eps = rng.standard_normal((30, 2)), np.array([0.3, -0.2]), 0.4, 1e-6

    def logkde(p):
        return np.log(np.exp(-((data - p) ** 2).sum(1) / (2 * h * h)).sum())

    fd = [(logkde(pt + eps * e) - logkde(pt - eps * e)) / (2 * eps) for e in np.eye(2)]
    assert stein.kde_score(pt[None], data, h)[0] == pytest.approx(fd, rel=1e-5)
    assert stein.gaussian_score(np.zeros((1, 2)), X)[0] == pytest.approx(
        np.linalg.solve(np.cov(X, rowvar=False), X.mean(0)), abs=1e-9
    )


def test_pair_tests_see_what_they_target_and_resampling_has_level():
    from contrasting import copula, resample, stein

    A = simulate.copula_pair(500, "gaussian", 0.7, 5)
    B = simulate.copula_pair(500, "clayton", simulate.clayton_matching(0.7), 6)
    assert copula.copula_test(A, B, 99, 0)["p"] <= 0.05
    wide = simulate.copula_pair(500, "gaussian", 0.7, 6, (1.5, 1.5))
    assert twosample.box_m(A, wide)["p"] < 0.001
    assert stein.ksd_test(A, wide, "gaussian", 99, 0)["p"] <= 0.05
    assert copula.copula_test(A, wide, 99, 0)["p"] > 0.05
    pool = simulate.copula_pair(4000, "gaussian", 0.5, 7)
    rates = resample.rejection_rates(
        {"t": lambda A, B, s: stats.ttest_ind(A[:, 0], B[:, 0]).pvalue},
        pool,
        m=50,
        draws=200,
    )
    assert rates["t"] < 0.1
    shifted = resample.rejection_rates(
        {"t": lambda A, B, s: stats.ttest_ind(A[:, 0], B[:, 0]).pvalue},
        pool,
        pool + 1,
        m=50,
    )
    assert shifted["t"] > 0.9
