"""Dependency-free agglomerative hierarchical clustering for numeric vectors."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence

VALID_LINKAGES = ("single", "complete", "average")


@dataclass(frozen=True)
class MergeStep:
    """One merge recorded during agglomerative clustering."""

    left: int
    right: int
    distance: float
    size: int


def _validate_matrix(X: Sequence[Sequence[float]]) -> list[list[float]]:
    if not isinstance(X, Sequence) or isinstance(X, (str, bytes)) or len(X) == 0:
        raise ValueError("X must be a non-empty sequence of numeric feature rows.")

    rows: list[list[float]] = []
    width: int | None = None
    for row_index, raw_row in enumerate(X):
        if (
            not isinstance(raw_row, Sequence)
            or isinstance(raw_row, (str, bytes))
            or len(raw_row) == 0
        ):
            raise ValueError(f"Row {row_index} must be a non-empty sequence of numbers.")
        if width is None:
            width = len(raw_row)
        elif len(raw_row) != width:
            raise ValueError("All rows in X must have the same number of features.")

        row: list[float] = []
        for col_index, value in enumerate(raw_row):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(
                    f"Value at row {row_index}, column {col_index} must be a real number."
                )
            number = float(value)
            if not math.isfinite(number):
                raise ValueError(
                    f"Value at row {row_index}, column {col_index} must be finite."
                )
            row.append(number)
        rows.append(row)

    return rows


def _euclidean_distance(a: Sequence[float], b: Sequence[float]) -> float:
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


class AgglomerativeClustering:
    """Bottom-up hierarchical clustering with Euclidean distance.

    Supports ``single``, ``complete``, and ``average`` linkage criteria.
    Merge history is stored as a list of :class:`MergeStep` records using
    standard dendrogram node IDs (``0..n_samples-1`` for leaves, and
    ``n_samples + step`` for merged clusters).
    """

    def __init__(self, n_clusters: int = 2, linkage: str = "average") -> None:
        if isinstance(n_clusters, bool) or not isinstance(n_clusters, int) or n_clusters < 1:
            raise ValueError("n_clusters must be a positive integer.")
        if linkage not in VALID_LINKAGES:
            raise ValueError(f"linkage must be one of {VALID_LINKAGES}, got {linkage!r}.")

        self.n_clusters = n_clusters
        self.linkage = linkage
        self.labels_: list[int] | None = None
        self.merges_: list[MergeStep] | None = None
        self.n_features_in_: int | None = None

    def _cluster_distance(
        self,
        members_a: Sequence[int],
        members_b: Sequence[int],
        pairwise: Sequence[Sequence[float]],
    ) -> float:
        if self.linkage == "single":
            return min(pairwise[i][j] for i in members_a for j in members_b)
        if self.linkage == "complete":
            return max(pairwise[i][j] for i in members_a for j in members_b)
        total = sum(pairwise[i][j] for i in members_a for j in members_b)
        return total / (len(members_a) * len(members_b))

    def fit(self, X: Sequence[Sequence[float]]) -> AgglomerativeClustering:
        """Fit agglomerative clustering to ``X`` and record merge history."""
        rows = _validate_matrix(X)
        n_samples = len(rows)
        if self.n_clusters > n_samples:
            raise ValueError("n_clusters cannot exceed the number of samples in X.")

        pairwise: list[list[float]] = [
            [_euclidean_distance(rows[i], rows[j]) for j in range(n_samples)]
            for i in range(n_samples)
        ]

        # Active clusters map dendrogram node_id -> list of original row indices.
        active: dict[int, list[int]] = {i: [i] for i in range(n_samples)}
        merges: list[MergeStep] = []
        next_node_id = n_samples
        labels_at_target: list[int] | None = None

        if len(active) == self.n_clusters:
            labels_at_target = self._assign_labels(active, n_samples)

        while len(active) > 1:
            node_ids = list(active.keys())
            best_pair: tuple[int, int] | None = None
            best_distance = math.inf

            for idx_a in range(len(node_ids)):
                node_a = node_ids[idx_a]
                members_a = active[node_a]
                for idx_b in range(idx_a + 1, len(node_ids)):
                    node_b = node_ids[idx_b]
                    distance = self._cluster_distance(members_a, active[node_b], pairwise)
                    if distance < best_distance:
                        best_distance = distance
                        best_pair = (node_a, node_b)

            assert best_pair is not None
            left, right = best_pair
            merged_members = active.pop(left) + active.pop(right)
            active[next_node_id] = merged_members
            merges.append(
                MergeStep(
                    left=left,
                    right=right,
                    distance=best_distance,
                    size=len(merged_members),
                )
            )
            next_node_id += 1

            if len(active) == self.n_clusters:
                labels_at_target = self._assign_labels(active, n_samples)

        assert labels_at_target is not None
        self.labels_ = labels_at_target
        self.merges_ = merges
        self.n_features_in_ = len(rows[0])
        return self

    def fit_predict(self, X: Sequence[Sequence[float]]) -> list[int]:
        """Fit the model on ``X`` and return cluster labels."""
        self.fit(X)
        assert self.labels_ is not None
        return list(self.labels_)

    @staticmethod
    def _assign_labels(active: dict[int, list[int]], n_samples: int) -> list[int]:
        labels = [-1] * n_samples
        # Sort clusters by their smallest member index for deterministic IDs.
        ordered = sorted(active.values(), key=min)
        for cluster_id, members in enumerate(ordered):
            for sample_index in members:
                labels[sample_index] = cluster_id
        return labels
