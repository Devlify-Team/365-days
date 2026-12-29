"""Multiclass decomposition strategies built from binary perceptrons."""

from __future__ import annotations

import math
from collections.abc import Hashable, Sequence
from itertools import combinations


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


class MulticlassPerceptron:
    """Classify multiple classes with one-vs-rest or one-vs-one models.

    Each binary submodel is an online linear perceptron. Class order is stable
    and based on label type and representation. In OVR, the class with the
    largest raw margin wins. In OVO, pairwise votes win; ties use normalized
    margin totals and then stable class order.
    """

    def __init__(self, strategy: str = "ovr", learning_rate: float = 1.0, epochs: int = 100) -> None:
        if strategy not in {"ovr", "ovo"}:
            raise ValueError("strategy must be 'ovr' or 'ovo'")
        self.strategy = strategy
        self.learning_rate = _positive_float(learning_rate, "learning_rate")
        _positive_int(epochs, "epochs")
        self.epochs = epochs
        self.classes_: tuple[Hashable, ...] = ()
        self.n_features_in_: int | None = None
        self.models_: dict[Hashable | tuple[Hashable, Hashable], tuple[tuple[float, ...], float]] = {}

    def _fit_binary(
        self,
        features: list[list[float]],
        targets: list[int],
    ) -> tuple[tuple[float, ...], float]:
        weights = [0.0] * len(features[0])
        intercept = 0.0
        for _ in range(self.epochs):
            mistakes = 0
            for row, target in zip(features, targets):
                score = math.fsum(weight * value for weight, value in zip(weights, row)) + intercept
                if target * score <= 0.0:
                    weights = [weight + self.learning_rate * target * value for weight, value in zip(weights, row)]
                    intercept += self.learning_rate * target
                    mistakes += 1
            if mistakes == 0:
                break
        if not all(math.isfinite(value) for value in (*weights, intercept)):
            raise ValueError("training diverged; reduce learning_rate or rescale features")
        return tuple(weights), intercept

    @staticmethod
    def _score(row: Sequence[float], model: tuple[tuple[float, ...], float]) -> float:
        weights, intercept = model
        score = math.fsum(weight * value for weight, value in zip(weights, row)) + intercept
        if not math.isfinite(score):
            raise ValueError("prediction score overflowed; rescale features")
        return score

    def fit(self, X: Sequence[Sequence[float]], y: Sequence[Hashable]) -> "MulticlassPerceptron":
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
        classes = tuple(sorted(set(labels), key=_label_key))
        if len(classes) < 2:
            raise ValueError("at least two classes are required")

        models: dict[Hashable | tuple[Hashable, Hashable], tuple[tuple[float, ...], float]] = {}
        if self.strategy == "ovr":
            for positive_class in classes:
                targets = [1 if label == positive_class else -1 for label in labels]
                models[positive_class] = self._fit_binary(features, targets)
        else:
            for negative_class, positive_class in combinations(classes, 2):
                pair_indices = [index for index, label in enumerate(labels) if label in (negative_class, positive_class)]
                pair_features = [features[index] for index in pair_indices]
                targets = [1 if labels[index] == positive_class else -1 for index in pair_indices]
                models[(negative_class, positive_class)] = self._fit_binary(pair_features, targets)

        self.classes_ = classes
        self.n_features_in_ = width
        self.models_ = models
        return self

    def decision_function(self, X: Sequence[Sequence[float]]) -> list[list[float]]:
        """Return class margins for OVR or vote/margin scores for OVO."""
        if self.n_features_in_ is None or not self.models_:
            raise RuntimeError("fit the model before making predictions")
        features, _ = _matrix(X, self.n_features_in_)
        results: list[list[float]] = []
        for row in features:
            if self.strategy == "ovr":
                results.append([self._score(row, self.models_[label]) for label in self.classes_])
                continue
            votes = [0.0] * len(self.classes_)
            margins = [0.0] * len(self.classes_)
            for (negative_class, positive_class), model in self.models_.items():
                score = self._score(row, model)
                norm = math.sqrt(math.fsum(value * value for value in model[0]))
                normalized = score / norm if norm > 0.0 else score
                normalized = math.tanh(normalized)
                negative_index = self.classes_.index(negative_class)
                positive_index = self.classes_.index(positive_class)
                if score > 0.0:
                    votes[positive_index] += 1.0
                else:
                    votes[negative_index] += 1.0
                margins[negative_index] -= normalized
                margins[positive_index] += normalized
            # A vote dominates; normalized margins only resolve vote ties.
            margin_scale = 0.25 / (2.0 * len(self.models_))
            results.append([votes[index] + margins[index] * margin_scale for index in range(len(votes))])
        return results

    def predict(self, X: Sequence[Sequence[float]]) -> list[Hashable]:
        scores = self.decision_function(X)
        return [self.classes_[max(range(len(row)), key=row.__getitem__)] for row in scores]
