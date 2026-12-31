"""Unit tests for agglomerative hierarchical clustering."""

import unittest

from hierarchical import AgglomerativeClustering


class TestAgglomerativeClustering(unittest.TestCase):
    def setUp(self) -> None:
        self.blobs = [
            [0.0, 0.0],
            [0.2, 0.1],
            [5.0, 5.0],
            [5.2, 5.1],
            [10.0, 0.0],
            [10.1, 0.2],
        ]

    def test_recovers_separated_clusters_for_all_linkages(self) -> None:
        for linkage in ("single", "complete", "average"):
            with self.subTest(linkage=linkage):
                model = AgglomerativeClustering(n_clusters=3, linkage=linkage)
                labels = model.fit_predict(self.blobs)
                self.assertEqual(labels, [0, 0, 1, 1, 2, 2])
                self.assertEqual(model.n_features_in_, 2)
                self.assertIsNotNone(model.merges_)
                assert model.merges_ is not None
                self.assertEqual(len(model.merges_), len(self.blobs) - 1)
                self.assertEqual(model.merges_[-1].size, len(self.blobs))

    def test_single_vs_complete_distance_ordering(self) -> None:
        points = [[0.0], [1.0], [4.0], [5.0]]
        single = AgglomerativeClustering(n_clusters=2, linkage="single").fit(points)
        complete = AgglomerativeClustering(n_clusters=2, linkage="complete").fit(points)
        average = AgglomerativeClustering(n_clusters=2, linkage="average").fit(points)
        assert single.merges_ and complete.merges_ and average.merges_
        self.assertAlmostEqual(single.merges_[-1].distance, 3.0)
        self.assertAlmostEqual(complete.merges_[-1].distance, 5.0)
        self.assertAlmostEqual(average.merges_[-1].distance, 4.0)

    def test_n_clusters_equals_n_samples(self) -> None:
        points = [[0.0, 0.0], [1.0, 1.0], [2.0, 2.0]]
        model = AgglomerativeClustering(n_clusters=3)
        labels = model.fit_predict(points)
        self.assertEqual(labels, [0, 1, 2])

    def test_validation_errors(self) -> None:
        with self.assertRaises(ValueError):
            AgglomerativeClustering(n_clusters=0)
        with self.assertRaises(ValueError):
            AgglomerativeClustering(linkage="ward")
        with self.assertRaises(ValueError):
            AgglomerativeClustering(n_clusters=3).fit([[0.0], [1.0]])
        with self.assertRaises(ValueError):
            AgglomerativeClustering(n_clusters=1).fit([])
        with self.assertRaises(ValueError):
            AgglomerativeClustering(n_clusters=1).fit([[0.0, 1.0], [2.0]])
        with self.assertRaises(ValueError):
            AgglomerativeClustering(n_clusters=1).fit([[float("nan"), 1.0]])


if __name__ == "__main__":
    unittest.main()
