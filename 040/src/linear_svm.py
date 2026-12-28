"""A small binary linear SVM trained with full-batch subgradient descent."""

from __future__ import annotations

import math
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


def _positive_int(value: int, name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError(f"{name} must be a positive integer")


def _positive_float(value: float, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a positive finite number")
    if not math.isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be a positive finite number")
    return float(value)


class LinearSVM:
    """Binary linear support vector classifier using the primal hinge objective.

    The minimized objective is ``0.5 * ||w||² + C * mean(hinge_loss)``.
    The intercept is not regularized. ``classes_[0]`` maps to -1 and
    ``classes_[1]`` maps to +1.
    """

    def __init__(self, C: float = 1.0, learning_rate: float = 0.01, epochs: int = 500) -> None:
        self.C = _positive_float(C, "C")
        self.learning_rate = _positive_float(learning_rate, "learning_rate")
        _positive_int(epochs, "epochs")
        self.epochs = epochs
        self.classes_: tuple[Hashable, ...] = ()
        self.coef_: tuple[float, ...] | None = None
        self.intercept_: float | None = None
        self.n_features_in_: int | None = None
        self.objective_history_: list[float] = []

    def _objective(
        self,
        features: list[list[float]],
        targets: list[float],
        weights: list[float],
        intercept: float,
    ) -> float:
        norm = math.fsum(value * value for value in weights)
        losses = []
        for row, target in zip(features, targets):
            score = math.fsum(weight * value for weight, value in zip(weights, row)) + intercept
            losses.append(max(0.0, 1.0 - target * score))
        return 0.5 * norm + self.C * math.fsum(losses) / len(targets)

    def fit(self, X: Sequence[Sequence[float]], y: Sequence[Hashable]) -> "LinearSVM":
        features, width = _matrix(X)
        if isinstance(y, (str, bytes)) or not isinstance(y, Sequence) or not y:
            raise ValueError("y must be a non-empty sequence of two class labels")
        if len(features) != len(y):
            raise ValueError("X and y must contain the same number of samples")
        labels = list(y)
        try:
            for label in labels:
                hash(label)
        except TypeError as error:
            raise ValueError("class labels must be hashable") from error
        classes = tuple(sorted(set(labels), key=_label_key))
        if len(classes) != 2:
            raise ValueError("LinearSVM requires exactly two classes")
        targets = [1.0 if label == classes[1] else -1.0 for label in labels]

        weights = [0.0] * width
        intercept = 0.0
        history = [self._objective(features, targets, weights, intercept)]
        sample_count = len(targets)
        for _ in range(self.epochs):
            gradient_weights = weights.copy()
            gradient_intercept = 0.0
            for row, target in zip(features, targets):
                score = math.fsum(weight * value for weight, value in zip(weights, row)) + intercept
                margin = target * score
                if margin < 1.0:
                    for index, value in enumerate(row):
                        gradient_weights[index] -= self.C * target * value / sample_count
                    gradient_intercept -= self.C * target / sample_count
            weights = [weight - self.learning_rate * gradient for weight, gradient in zip(weights, gradient_weights)]
            intercept -= self.learning_rate * gradient_intercept
            objective = self._objective(features, targets, weights, intercept)
            if not math.isfinite(objective) or not all(math.isfinite(value) for value in (*weights, intercept)):
                raise ValueError("training diverged; reduce learning_rate or rescale features")
            history.append(objective)

        self.classes_ = classes
        self.coef_ = tuple(weights)
        self.intercept_ = intercept
        self.n_features_in_ = width
        self.objective_history_ = history
        return self

    def decision_function(self, X: Sequence[Sequence[float]]) -> list[float]:
        if self.coef_ is None or self.intercept_ is None or self.n_features_in_ is None:
            raise RuntimeError("fit the model before making predictions")
        features, _ = _matrix(X, self.n_features_in_)
        scores = [math.fsum(weight * value for weight, value in zip(self.coef_, row)) + self.intercept_ for row in features]
        if not all(math.isfinite(score) for score in scores):
            raise ValueError("prediction score overflowed; rescale features")
        return scores

    def predict(self, X: Sequence[Sequence[float]]) -> list[Hashable]:
        scores = self.decision_function(X)
        return [self.classes_[1] if score > 0.0 else self.classes_[0] for score in scores]
