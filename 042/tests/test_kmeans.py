import unittest

from kmeans import KMeans


class KMeansTests(unittest.TestCase):
    @staticmethod
    def data():
        return [[-5.0, -5.0], [-4.0, -5.0], [0.0, 4.0], [1.0, 4.0], [5.0, -4.0], [6.0, -4.0]]

    def test_finds_three_compact_clusters(self):
        X = self.data()
        model = KMeans(n_clusters=3, random_state=7).fit(X)
        self.assertEqual(len(set(model.labels_)), 3)
        self.assertLess(model.inertia_, 4.0)
        self.assertEqual(model.predict(X), model.labels_)
        self.assertEqual(len(model.cluster_centers_), 3)

    def test_initialization_and_labels_are_reproducible(self):
        X = self.data()
        first = KMeans(n_clusters=3, random_state=11).fit(X)
        second = KMeans(n_clusters=3, random_state=11).fit(X)
        self.assertEqual(first.cluster_centers_, second.cluster_centers_)
        self.assertEqual(first.labels_, second.labels_)
        self.assertEqual(first.inertia_, second.inertia_)

    def test_fit_predict_returns_a_copy_of_labels(self):
        X = [[0.0], [1.0], [8.0], [9.0]]
        model = KMeans(n_clusters=2, random_state=1)
        labels = model.fit_predict(X)
        labels[0] = 99
        self.assertNotEqual(model.labels_[0], 99)

    def test_convergence_history_and_iteration_bound(self):
        model = KMeans(n_clusters=2, max_iter=1, random_state=0).fit([[0.0], [1.0], [8.0], [9.0]])
        self.assertEqual(model.n_iter_, 1)
        self.assertGreaterEqual(model.inertia_, 0.0)

    def test_rejects_bad_shapes_and_non_finite_values(self):
        with self.assertRaisesRegex(ValueError, "non-empty"):
            KMeans().fit([])
        with self.assertRaisesRegex(ValueError, "same number of features"):
            KMeans().fit([[0.0], [1.0, 2.0]])
        with self.assertRaisesRegex(ValueError, "finite"):
            KMeans().fit([[float("nan")], [1.0]])

    def test_rejects_too_many_clusters_or_too_few_distinct_rows(self):
        with self.assertRaisesRegex(ValueError, "number of samples"):
            KMeans(n_clusters=3).fit([[0.0], [1.0]])
        with self.assertRaisesRegex(ValueError, "distinct observations"):
            KMeans(n_clusters=2).fit([[1.0], [1.0], [1.0]])

    def test_rejects_invalid_parameters_and_prediction_before_fit(self):
        with self.assertRaisesRegex(ValueError, "n_clusters"):
            KMeans(n_clusters=0)
        with self.assertRaisesRegex(ValueError, "max_iter"):
            KMeans(max_iter=0)
        with self.assertRaisesRegex(ValueError, "tol"):
            KMeans(tol=-1.0)
        with self.assertRaisesRegex(ValueError, "random_state"):
            KMeans(random_state=-1)
        with self.assertRaisesRegex(RuntimeError, "fit the model"):
            KMeans().predict([[0.0]])

    def test_rejects_prediction_with_wrong_feature_count(self):
        model = KMeans(n_clusters=2).fit([[0.0], [1.0], [8.0], [9.0]])
        with self.assertRaisesRegex(ValueError, "same number of features"):
            model.predict([[1.0, 2.0]])


if __name__ == "__main__":
    unittest.main()
