"""A compact k-means clustering implementation with k-means++ seeding."""

from __future__ import annotations

import math
import random
from collections.abc import Sequence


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


def _squared_distance(left: Sequence[float], right: Sequence[float]) -> float:
    try:
        result = math.fsum((a - b) ** 2 for a, b in zip(left, right))
    except OverflowError as error:
        raise ValueError("distance overflow; rescale feature values") from error
    if not math.isfinite(result):
        raise ValueError("distance overflow; rescale feature values")
    return result


def _mean(rows: Sequence[Sequence[float]], width: int) -> list[float]:
    try:
        return [math.fsum(row[index] for row in rows) / len(rows) for index in range(width)]
    except OverflowError as error:
        raise ValueError("centroid calculation overflowed; rescale feature values") from error


class KMeans:
    """Partition finite numeric observations into ``n_clusters`` groups.

    Initialization uses seeded k-means++ sampling. Lloyd's assignment/update
    steps continue until the largest squared centroid shift is at most
    ``tol ** 2`` or ``max_iter`` iterations have completed. Empty clusters keep
    their prior centroid for that iteration.
    """

    def __init__(
        self,
        n_clusters: int = 3,
        max_iter: int = 300,
        tol: float = 1e-4,
        random_state: int | None = 0,
    ) -> None:
        if isinstance(n_clusters, bool) or not isinstance(n_clusters, int) or n_clusters < 1:
            raise ValueError("n_clusters must be a positive integer")
        if isinstance(max_iter, bool) or not isinstance(max_iter, int) or max_iter < 1:
            raise ValueError("max_iter must be a positive integer")
        if isinstance(tol, bool) or not isinstance(tol, (int, float)) or not math.isfinite(tol) or tol < 0:
            raise ValueError("tol must be a finite non-negative number")
        if random_state is not None and (
            isinstance(random_state, bool) or not isinstance(random_state, int) or random_state < 0
        ):
            raise ValueError("random_state must be a non-negative integer or None")
        self.n_clusters = n_clusters
        self.max_iter = max_iter
        self.tol = float(tol)
        self.random_state = random_state
        self.cluster_centers_: list[tuple[float, ...]] | None = None
        self.labels_: list[int] | None = None
        self.inertia_: float | None = None
        self.n_iter_: int | None = None
        self.n_features_in_: int | None = None

    def _initialize(self, features: list[list[float]]) -> list[list[float]]:
        distinct = list(dict.fromkeys(tuple(row) for row in features))
        if len(distinct) < self.n_clusters:
            raise ValueError("n_clusters cannot exceed the number of distinct observations")
        rng = random.Random(self.random_state)
        chosen = [rng.randrange(len(features))]
        centers = [features[chosen[0]][:]]
        while len(centers) < self.n_clusters:
            distances = [
                min(_squared_distance(row, center) for center in centers)
                for row in features
            ]
            total = math.fsum(distances)
            if total <= 0.0:
                candidate = next(index for index, row in enumerate(features) if tuple(row) not in {tuple(c) for c in centers})
            else:
                candidate = rng.choices(range(len(features)), weights=distances, k=1)[0]
                if any(features[candidate] == center for center in centers):
                    candidate = next(index for index, row in enumerate(features) if tuple(row) not in {tuple(c) for c in centers})
            centers.append(features[candidate][:])
        return centers

    def _assign(self, features: list[list[float]], centers: list[list[float]]) -> tuple[list[int], list[float]]:
        labels: list[int] = []
        distances: list[float] = []
        for row in features:
            cluster, distance = min(
                enumerate(_squared_distance(row, center) for center in centers),
                key=lambda item: item[1],
            )
            labels.append(cluster)
            distances.append(distance)
        return labels, distances

    def fit(self, X: Sequence[Sequence[float]]) -> "KMeans":
        features, width = _matrix(X)
        if self.n_clusters > len(features):
            raise ValueError("n_clusters cannot exceed the number of samples")
        centers = self._initialize(features)
        labels: list[int] = []
        n_iter = 0
        for n_iter in range(1, self.max_iter + 1):
            labels, _ = self._assign(features, centers)
            groups = [[row for row, label in zip(features, labels) if label == cluster] for cluster in range(self.n_clusters)]
            updated = [
                _mean(group, width) if group else centers[cluster][:]
                for cluster, group in enumerate(groups)
            ]
            shifts = [_squared_distance(old, new) for old, new in zip(centers, updated)]
            centers = updated
            if max(shifts, default=0.0) <= self.tol * self.tol:
                break

        labels, distances = self._assign(features, centers)
        inertia = math.fsum(distances)
        if not math.isfinite(inertia):
            raise ValueError("inertia overflowed; rescale feature values")
        self.cluster_centers_ = [tuple(center) for center in centers]
        self.labels_ = labels
        self.inertia_ = inertia
        self.n_iter_ = n_iter
        self.n_features_in_ = width
        return self

    def predict(self, X: Sequence[Sequence[float]]) -> list[int]:
        if self.cluster_centers_ is None or self.n_features_in_ is None:
            raise RuntimeError("fit the model before making predictions")
        features, _ = _matrix(X, self.n_features_in_)
        labels, _ = self._assign(features, [list(center) for center in self.cluster_centers_])
        return labels

    def fit_predict(self, X: Sequence[Sequence[float]]) -> list[int]:
        """Fit the model and return the training cluster assignments."""
        self.fit(X)
        if self.labels_ is None:
            raise RuntimeError("fitting did not produce cluster labels")
        return self.labels_[:]
