"""The splitter keeps the future out, and the assertions notice when code does not."""

import numpy as np
import pytest
from ts_metrics_eval import baselines, splits
from ts_metrics_eval.models import LagModel
from ts_metrics_eval.seeds import rng
from ts_metrics_eval.synth import Spec, generate


def test_expanding_window_grows_and_never_reaches_the_test_block():
    folds = list(splits.rolling_origin(100, 12, initial=40, step=6))
    assert [f.origin for f in folds] == list(range(39, 88, 6))
    for k, fold in enumerate(folds):
        splits.assert_ordered(fold, 100)
        assert fold.lo == 0
        assert len(fold.train) == 40 + 6 * k
        assert fold.test[0] == fold.origin + 1 and len(fold.test) == 12


def test_sliding_window_keeps_its_length():
    folds = list(splits.rolling_origin(100, 12, initial=40, step=6, window=30))
    assert {len(f.train) for f in folds} == {30}
    assert folds[0].lo == 10 and folds[-1].train[-1] == folds[-1].origin


def test_gap_leaves_out_the_steps_between_training_and_test():
    for fold in splits.rolling_origin(60, 5, initial=20, step=5, gap=3):
        splits.assert_ordered(fold, 60)
        assert fold.test[0] - fold.train[-1] == 4
        assert fold.test[-1] <= 59


def test_the_last_fold_ends_inside_the_series():
    folds = list(splits.rolling_origin(50, 7, initial=10))
    assert folds[-1].test[-1] == 49
    assert len(folds) == 50 - 7 - 10 + 1


def test_bad_arguments_are_refused():
    with pytest.raises(ValueError):
        list(splits.rolling_origin(50, 0, initial=10))
    with pytest.raises(ValueError):
        list(splits.rolling_origin(50, 5, initial=10, window=20))


def test_random_folds_partition_the_rows_and_mix_past_with_future():
    parts = splits.kfold_random(100, 5, "test")
    assert sorted(np.concatenate(parts).tolist()) == list(range(100))
    # Every test fold has training rows on both sides of it: that is the leak.
    for test in parts:
        train = np.setdiff1d(np.arange(100), test)
        assert train.min() < test.max() and train.max() > test.min()


def test_assert_ordered_refuses_an_overlap():
    with pytest.raises(splits.LeakageError):
        splits.assert_ordered(splits.Fold(lo=0, origin=30, gap=-2, horizon=5))
    with pytest.raises(splits.LeakageError):
        splits.assert_ordered(splits.Fold(lo=0, origin=30, gap=0, horizon=5), n=33)


def test_labels_after_the_origin_are_refused():
    origin, h = 50, 6
    # The careless table: every row made before the origin. The label of a row
    # made at s lies at s + h, so the last h - 1 rows are labelled after the origin.
    made_at = np.arange(10, origin)
    with pytest.raises(splits.LeakageError, match="5 training labels"):
        splits.assert_labels_known(made_at + h, origin)
    # The purged table: those h - 1 rows are gone.
    purged = made_at[made_at + h <= origin]
    assert len(made_at) - len(purged) == h - 1
    splits.assert_labels_known(purged + h, origin)


def test_a_step_fitted_outside_the_training_window_is_refused():
    fold = splits.Fold(lo=10, origin=40, gap=0, horizon=5)
    splits.assert_fitted_on(np.arange(10, 41), fold)
    with pytest.raises(splits.LeakageError):
        splits.assert_fitted_on(np.arange(0, 60), fold)


# ------------------------------------------------- the scramble-the-future test


def series():
    return generate(Spec(n=160, period=12, trend=0.01, season=0.2, ar=0.5), "blind").y


@pytest.mark.parametrize("name", ["naive", "seasonal", "drift", "mean"])
def test_baselines_do_not_see_the_future(name):
    make = {
        "naive": lambda train, h: baselines.naive(train, h),
        "seasonal": lambda train, h: baselines.seasonal_naive(train, h, 12),
        "drift": lambda train, h: baselines.drift(train, h),
        "mean": lambda train, h: baselines.rolling_mean(train, h, 12),
    }[name]
    splits.assert_future_blind(lambda y, t: make(y[: t + 1], 6), series(), 100, 6, name)


@pytest.mark.parametrize("kind", ["ridge", "gbdt"])
@pytest.mark.parametrize("strategy", ["recursive", "direct"])
def test_lag_models_do_not_see_the_future(kind, strategy):
    model = LagModel(lags=6, period=12, harmonics=1, kind=kind, strategy=strategy)
    splits.assert_future_blind(
        lambda y, t: model.forecast(y[: t + 1], 4), series(), 100, 4, kind, strategy
    )


def test_a_whole_series_scaler_cancels_when_the_model_rescales_its_own_inputs():
    # The scaler sees the future, and the forecast does not move: undoing the
    # scaling on the way out cancels it exactly. A leak has to change the forecast.
    def leaky_naive(y, origin):
        scaled = (y - y.mean()) / y.std()  # statistics of the future too
        return baselines.naive(scaled[: origin + 1], 6) * y.std() + y.mean()

    def leaky_ridge(y, origin):
        scaled = (y - y.mean()) / y.std()
        model = LagModel(
            lags=6, kind="ridge", alpha=50.0
        )  # standardises its lags itself
        return model.forecast(scaled[: origin + 1], 6) * y.std() + y.mean()

    splits.assert_future_blind(leaky_naive, series(), 100, 6, "cancels", atol=1e-6)
    splits.assert_future_blind(leaky_ridge, series(), 100, 6, "cancels", atol=1e-6)


def test_a_whole_series_scaler_is_caught_when_a_penalty_sees_the_scale():
    def leaky(y, origin, alpha=5.0):
        z = (y - y.mean()) / y.std()
        t = np.arange(6, origin + 1)
        X = np.column_stack([np.ones(len(t))] + [z[t - k] for k in range(1, 7)])
        penalty = alpha * np.eye(7)
        penalty[0, 0] = 0.0  # the constant is not shrunk
        beta = np.linalg.solve(X.T @ X + penalty, X.T @ z[t])
        row = np.concatenate([[1.0], z[origin - np.arange(6)]])
        return np.full(6, row @ beta) * y.std() + y.mean()

    with pytest.raises(splits.LeakageError, match="used them"):
        splits.assert_future_blind(leaky, series(), 100, 6, "penalty")


def test_a_trend_fitted_to_the_whole_series_is_caught():
    def leaky(y, origin):
        t = np.arange(len(y))
        slope, level = np.polyfit(t, y, 1)  # the future decides the slope
        rest = y - (level + slope * t)
        ahead = origin + 1 + np.arange(6)
        return baselines.naive(rest[: origin + 1], 6) + level + slope * ahead

    with pytest.raises(splits.LeakageError):
        splits.assert_future_blind(leaky, series(), 100, 6, "trend")


def test_a_centred_smoother_is_caught():
    def leaky(y, origin):
        kernel = np.ones(5) / 5
        smooth = np.convolve(y, kernel, mode="same")  # two steps ahead of each point
        return baselines.naive(smooth[: origin + 1], 6)

    with pytest.raises(splits.LeakageError):
        splits.assert_future_blind(leaky, series(), 100, 6, "smoother")


def test_labels_that_overlap_the_test_block_are_caught():
    def leaky(y, origin, h=6):
        # Direct model for step h, trained on every row made by the origin. The
        # last h - 1 of those rows have labels inside the test block.
        s = np.arange(5, origin + 1)
        X = np.column_stack([y[s - k] for k in range(6)])
        beta, *_ = np.linalg.lstsq(X, y[s + h], rcond=None)
        return np.full(h, y[origin - np.arange(6)] @ beta)

    with pytest.raises(splits.LeakageError):
        splits.assert_future_blind(leaky, series(), 100, 6, "labels")


def test_the_check_is_deterministic():
    gen = rng("test-splits", "noise")
    y = gen.normal(0, 1, 80)
    for _ in range(2):
        splits.assert_future_blind(
            lambda s, t: baselines.naive(s[: t + 1], 3), y, 50, 3, "x"
        )
