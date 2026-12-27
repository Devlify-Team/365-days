"""A compact, dependency-free Gaussian Naive Bayes classifier."""

from __future__ import annotations

import math
from collections import Counter
from collections.abc import Hashable, Sequence


def _matrix(values: Sequence[Sequence[float]], width: int | None = None) -> tuple[list[list[float]], int]:
    if isinstance(values, (str, bytes)) or not isinstance(values, Sequence) or not values:
        raise ValueError("X must be a non-empty sequence of feature rows")
    rows: list[list[float]] = []
    for index, row in enumerate(values, start=1):
        if isinstance(row, (str, bytes)) or not isinstance(row, Sequence) or not row:
            raise ValueError(f"X row {index} must be a non-empty sequence")
        if width is None:
            width = len(row)
        if len(row) != width:
            raise ValueError("all rows must have the same number of features")
        try:
            converted = [float(value) for value in row]
        except (TypeError, ValueError) as error:
            raise ValueError(f"X row {index} must contain numeric values") from error
        if not all(math.isfinite(value) for value in converted):
            raise ValueError("X must contain only finite values")
        rows.append(converted)
    return rows, int(width)


def _label_key(label: Hashable) -> tuple[str, str]:
    label_type = type(label)
    return label_type.__qualname__, repr(label)


class GaussianNB:
    """Classification with a Gaussian likelihood per feature and class.

    Each feature is modeled independently within a class. ``var_smoothing``
    adds a small fraction of the largest global feature variance to every
    class-feature variance to keep constant features numerically well behaved.
    """

    def __init__(self, var_smoothing: float = 1e-9) -> None:
        if isinstance(var_smoothing, bool) or not isinstance(var_smoothing, (int, float)):
            raise ValueError("var_smoothing must be a finite non-negative number")
        if not math.isfinite(var_smoothing) or var_smoothing < 0:
            raise ValueError("var_smoothing must be a finite non-negative number")
        self.var_smoothing = float(var_smoothing)
        self.classes_: tuple[Hashable, ...] = ()
        self.class_count_: dict[Hashable, int] = {}
        self.class_prior_: tuple[float, ...] = ()
        self.theta_: dict[Hashable, tuple[float, ...]] = {}
        self.var_: dict[Hashable, tuple[float, ...]] = {}
        self.epsilon_: float | None = None
        self.n_features_in_: int | None = None

    def fit(self, X: Sequence[Sequence[float]], y: Sequence[Hashable]) -> "GaussianNB":
        features, width = _matrix(X)
        if isinstance(y, (str, bytes)) or not isinstance(y, Sequence) or not y:
            raise ValueError("y must be a non-empty sequence of hashable labels")
        if len(features) != len(y):
            raise ValueError("X and y must contain the same number of samples")
        labels = list(y)
        try:
            for label in labels:
                hash(label)
        except TypeError as error:
            raise ValueError("class labels must be hashable") from error
        for label in labels:
            try:
                if label != label:
                    raise ValueError("class labels must not contain NaN")
            except TypeError as error:
                raise ValueError("class labels must support equality checks") from error

        classes = tuple(sorted(set(labels), key=_label_key))
        counts = Counter(labels)
        means: dict[Hashable, tuple[float, ...]] = {}
        raw_variances: dict[Hashable, tuple[float, ...]] = {}
        global_variances: list[float] = []
        for feature_index in range(width):
            column = [row[feature_index] for row in features]
            mean = math.fsum(column) / len(column)
            variance = math.fsum((value - mean) ** 2 for value in column) / len(column)
            global_variances.append(variance)
        scale = max(global_variances, default=0.0)
        epsilon = self.var_smoothing * scale

        for label in classes:
            rows = [row for row, target in zip(features, labels) if target == label]
            class_means: list[float] = []
            class_vars: list[float] = []
            for feature_index in range(width):
                column = [row[feature_index] for row in rows]
                mean = math.fsum(column) / len(column)
                variance = math.fsum((value - mean) ** 2 for value in column) / len(column)
                class_means.append(mean)
                class_vars.append(variance)
            means[label] = tuple(class_means)
            raw_variances[label] = tuple(class_vars)

        adjusted_epsilon = epsilon if epsilon > 0.0 else math.ulp(1.0)
        adjusted = {
            label: tuple(max(variance, adjusted_epsilon) for variance in raw_variances[label])
            for label in classes
        }
        self.classes_ = classes
        self.class_count_ = dict(counts)
        self.class_prior_ = tuple(counts[label] / len(labels) for label in classes)
        self.theta_ = means
        self.var_ = adjusted
        self.epsilon_ = adjusted_epsilon
        self.n_features_in_ = width
        return self

    def _joint_log_likelihood(self, X: Sequence[Sequence[float]]) -> list[list[float]]:
        if self.n_features_in_ is None or self.epsilon_ is None:
            raise RuntimeError("fit the model before making predictions")
        features, _ = _matrix(X, self.n_features_in_)
        results: list[list[float]] = []
        for row in features:
            class_scores: list[float] = []
            for label, prior in zip(self.classes_, self.class_prior_):
                score = math.log(prior)
                for value, mean, variance in zip(row, self.theta_[label], self.var_[label]):
                    difference = value - mean
                    term = -0.5 * (math.log(2.0 * math.pi * variance) + (difference * difference) / variance)
                    score += term
                class_scores.append(score)
            results.append(class_scores)
        return results

    def predict_log_proba(self, X: Sequence[Sequence[float]]) -> list[list[float]]:
        """Return normalized log probabilities in ``classes_`` order."""
        scores = self._joint_log_likelihood(X)
        normalized: list[list[float]] = []
        for row in scores:
            maximum = max(row)
            log_total = maximum + math.log(math.fsum(math.exp(score - maximum) for score in row))
            normalized.append([score - log_total for score in row])
        return normalized

    def predict_proba(self, X: Sequence[Sequence[float]]) -> list[list[float]]:
        """Return normalized class probabilities in ``classes_`` order."""
        return [[math.exp(value) for value in row] for row in self.predict_log_proba(X)]

    def predict(self, X: Sequence[Sequence[float]]) -> list[Hashable]:
        scores = self._joint_log_likelihood(X)
        return [self.classes_[max(range(len(row)), key=row.__getitem__)] for row in scores]
