"""A compact AdaBoost classifier built from decision stumps."""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any


def _features(values: Sequence[Sequence[float]], width: int | None = None) -> tuple[list[list[float]], int]:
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


def _midpoint(lower: float, upper: float) -> float:
    """Return a finite threshold between adjacent sorted feature values."""
    if lower < 0.0 < upper:
        threshold = lower / 2.0 + upper / 2.0
    else:
        threshold = lower + (upper - lower) / 2.0
    return threshold if lower <= threshold < upper else lower


@dataclass(frozen=True)
class _Stump:
    feature_index: int | None
    threshold: float | None
    polarity: int

    def predict_one(self, row: Sequence[float]) -> int:
        if self.feature_index is None:
            return self.polarity
        if self.threshold is None:
            raise RuntimeError("fitted stump is missing its threshold")
        return self.polarity if row[self.feature_index] <= self.threshold else -self.polarity


class AdaBoostClassifier:
    """Binary AdaBoost using weighted-error decision stumps.

    The class uses the discrete AdaBoost.M1 update with labels mapped to -1/+1.
    Feature values must be finite numbers. Labels may be any two distinct values;
    ``classes_[0]`` maps to -1 and ``classes_[1]`` maps to +1.
    """

    def __init__(self, n_estimators: int = 20, learning_rate: float = 1.0) -> None:
        if isinstance(n_estimators, bool) or not isinstance(n_estimators, int) or n_estimators < 1:
            raise ValueError("n_estimators must be a positive integer")
        if isinstance(learning_rate, bool) or not isinstance(learning_rate, (int, float)):
            raise ValueError("learning_rate must be a positive finite number")
        if not math.isfinite(learning_rate) or learning_rate <= 0:
            raise ValueError("learning_rate must be a positive finite number")
        self.n_estimators = n_estimators
        self.learning_rate = float(learning_rate)
        self.classes_: list[Any] = []
        self.n_features_in_: int | None = None
        self.estimators_: list[_Stump] = []
        self.estimator_weights_: list[float] = []
        self.estimator_errors_: list[float] = []

    def _best_stump(
        self,
        features: list[list[float]],
        targets: list[int],
        weights: list[float],
    ) -> tuple[_Stump, float]:
        best_stump = _Stump(None, None, -1)
        best_error = math.fsum(weight for weight, target in zip(weights, targets) if target != -1)
        for polarity in (1, -1):
            error = math.fsum(weight for weight, target in zip(weights, targets) if target != polarity)
            if error < best_error:
                best_stump = _Stump(None, None, polarity)
                best_error = error

        for feature_index in range(len(features[0])):
            distinct = sorted({row[feature_index] for row in features})
            for lower, upper in zip(distinct, distinct[1:]):
                threshold = _midpoint(lower, upper)
                for polarity in (1, -1):
                    error = math.fsum(
                        weight
                        for row, target, weight in zip(features, targets, weights)
                        if (polarity if row[feature_index] <= threshold else -polarity) != target
                    )
                    if error < best_error:
                        best_stump = _Stump(feature_index, threshold, polarity)
                        best_error = error
        return best_stump, best_error

    def fit(self, X: Sequence[Sequence[float]], y: Sequence[Any]) -> "AdaBoostClassifier":
        features, width = _features(X)
        if isinstance(y, (str, bytes)) or not isinstance(y, Sequence) or not y:
            raise ValueError("y must be a non-empty sequence with exactly two classes")
        if len(features) != len(y):
            raise ValueError("X and y must contain the same number of samples")

        classes: list[Any] = []
        try:
            for label in y:
                if label not in classes:
                    classes.append(label)
        except Exception as error:
            raise ValueError("labels must be comparable values") from error
        if len(classes) != 2:
            raise ValueError("AdaBoostClassifier requires exactly two classes")
        targets = [1 if label == classes[1] else -1 for label in y]

        log_weights = [-math.log(len(targets))] * len(targets)
        estimators: list[_Stump] = []
        estimator_weights: list[float] = []
        estimator_errors: list[float] = []

        for _ in range(self.n_estimators):
            largest = max(log_weights)
            normalizer = largest + math.log(math.fsum(math.exp(value - largest) for value in log_weights))
            weights = [math.exp(value - normalizer) for value in log_weights]
            stump, error = self._best_stump(features, targets, weights)
            if error >= 0.5:
                break

            clipped_error = max(error, 1e-15)
            alpha = self.learning_rate * 0.5 * math.log((1.0 - clipped_error) / clipped_error)
            estimators.append(stump)
            estimator_weights.append(alpha)
            estimator_errors.append(error)

            predictions = [stump.predict_one(row) for row in features]
            log_weights = [
                log_weight - alpha * target * prediction
                for log_weight, target, prediction in zip(log_weights, targets, predictions)
            ]
            if error <= 1e-15:
                break

        self.classes_ = classes
        self.n_features_in_ = width
        self.estimators_ = estimators
        self.estimator_weights_ = estimator_weights
        self.estimator_errors_ = estimator_errors
        return self

    def decision_function(self, X: Sequence[Sequence[float]]) -> list[float]:
        if self.n_features_in_ is None:
            raise RuntimeError("fit the model before making predictions")
        features, _ = _features(X, self.n_features_in_)
        return [
            math.fsum(alpha * stump.predict_one(row) for stump, alpha in zip(self.estimators_, self.estimator_weights_))
            for row in features
        ]

    def predict(self, X: Sequence[Sequence[float]]) -> list[Any]:
        scores = self.decision_function(X)
        return [self.classes_[1] if score > 0.0 else self.classes_[0] for score in scores]
