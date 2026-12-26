"""Small k-nearest neighbors estimators for numeric feature vectors."""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import Any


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


def _neighbor_count(value: int) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError("n_neighbors must be a positive integer")


def _sample_weights(neighbors: Sequence[tuple[float, int]], mode: str) -> list[float]:
    if mode == "uniform":
        return [1.0] * len(neighbors)
    zero_distance = [distance == 0.0 for distance, _ in neighbors]
    if any(zero_distance):
        # Exact matches dominate; average multiple identical training points.
        return [1.0 if is_zero else 0.0 for is_zero in zero_distance]
    return [1.0 / distance for distance, _ in neighbors]


class _BaseKNeighbors:
    def __init__(self, n_neighbors: int = 5, weights: str = "uniform") -> None:
        _neighbor_count(n_neighbors)
        if weights not in {"uniform", "distance"}:
            raise ValueError("weights must be 'uniform' or 'distance'")
        self.n_neighbors = n_neighbors
        self.weights = weights
        self.X_: list[list[float]] | None = None
        self.n_features_in_: int | None = None

    def _fit_features(self, X: Sequence[Sequence[float]]) -> list[list[float]]:
        features, width = _matrix(X)
        self.X_ = features
        self.n_features_in_ = width
        return features

    def _kneighbors(
        self,
        X: Sequence[Sequence[float]],
        n_neighbors: int | None = None,
    ) -> list[list[tuple[float, int]]]:
        if self.X_ is None or self.n_features_in_ is None:
            raise RuntimeError("fit the model before finding neighbors")
        count = self.n_neighbors if n_neighbors is None else n_neighbors
        _neighbor_count(count)
        if count > len(self.X_):
            raise ValueError("n_neighbors cannot exceed the number of training samples")
        queries, _ = _matrix(X, self.n_features_in_)
        results: list[list[tuple[float, int]]] = []
        for query in queries:
            distances = [(math.dist(query, row), index) for index, row in enumerate(self.X_)]
            if not all(math.isfinite(distance) for distance, _ in distances):
                raise ValueError("distance overflow; rescale feature values")
            results.append(sorted(distances, key=lambda item: (item[0], item[1]))[:count])
        return results

    def kneighbors(
        self,
        X: Sequence[Sequence[float]],
        n_neighbors: int | None = None,
    ) -> tuple[list[list[float]], list[list[int]]]:
        """Return sorted Euclidean distances and training-row indices."""
        neighbors = self._kneighbors(X, n_neighbors)
        return (
            [[distance for distance, _ in row] for row in neighbors],
            [[index for _, index in row] for row in neighbors],
        )


class KNeighborsClassifier(_BaseKNeighbors):
    """Classify rows by a majority vote from nearby training examples."""

    def __init__(self, n_neighbors: int = 5, weights: str = "uniform") -> None:
        super().__init__(n_neighbors, weights)
        self.y_: list[Any] | None = None
        self.classes_: list[Any] = []

    def fit(self, X: Sequence[Sequence[float]], y: Sequence[Any]) -> "KNeighborsClassifier":
        if isinstance(y, (str, bytes)) or not isinstance(y, Sequence) or not y:
            raise ValueError("y must be a non-empty sequence of labels")
        if len(X) != len(y):
            raise ValueError("X and y must contain the same number of samples")
        features = self._fit_features(X)
        classes: list[Any] = []
        for label in y:
            if label not in classes:
                classes.append(label)
        self.y_ = list(y)
        self.classes_ = classes
        return self

    def predict_proba(self, X: Sequence[Sequence[float]]) -> list[list[float]]:
        if self.y_ is None:
            raise RuntimeError("fit the model before making predictions")
        neighbors_by_row = self._kneighbors(X)
        probabilities: list[list[float]] = []
        for neighbors in neighbors_by_row:
            weights = _sample_weights(neighbors, self.weights)
            totals = [0.0] * len(self.classes_)
            for (_, sample_index), weight in zip(neighbors, weights):
                class_index = self.classes_.index(self.y_[sample_index])
                totals[class_index] += weight
            denominator = math.fsum(totals)
            probabilities.append([value / denominator for value in totals])
        return probabilities

    def predict(self, X: Sequence[Sequence[float]]) -> list[Any]:
        probabilities = self.predict_proba(X)
        return [self.classes_[max(range(len(row)), key=row.__getitem__)] for row in probabilities]


class KNeighborsRegressor(_BaseKNeighbors):
    """Predict a numeric target by the mean of nearby training targets."""

    def __init__(self, n_neighbors: int = 5, weights: str = "uniform") -> None:
        super().__init__(n_neighbors, weights)
        self.y_: list[float] | None = None

    def fit(self, X: Sequence[Sequence[float]], y: Sequence[float]) -> "KNeighborsRegressor":
        if isinstance(y, (str, bytes)) or not isinstance(y, Sequence) or not y:
            raise ValueError("y must be a non-empty sequence of finite numeric targets")
        if len(X) != len(y):
            raise ValueError("X and y must contain the same number of samples")
        features = self._fit_features(X)
        try:
            targets = [float(value) for value in y]
        except (TypeError, ValueError) as error:
            raise ValueError("y must contain only finite numeric targets") from error
        if len(features) != len(targets):
            raise ValueError("X and y must contain the same number of samples")
        if not all(math.isfinite(value) for value in targets):
            raise ValueError("y must contain only finite numeric targets")
        self.y_ = targets
        return self

    def predict(self, X: Sequence[Sequence[float]]) -> list[float]:
        if self.y_ is None:
            raise RuntimeError("fit the model before making predictions")
        neighbors_by_row = self._kneighbors(X)
        predictions: list[float] = []
        for neighbors in neighbors_by_row:
            weights = _sample_weights(neighbors, self.weights)
            values = [self.y_[sample_index] for _, sample_index in neighbors]
            denominator = math.fsum(weights)
            try:
                prediction = math.fsum(weight * value for weight, value in zip(weights, values)) / denominator
            except OverflowError as error:
                raise ValueError("weighted target average overflowed") from error
            if not math.isfinite(prediction):
                raise ValueError("weighted target average is not finite")
            predictions.append(prediction)
        return predictions
