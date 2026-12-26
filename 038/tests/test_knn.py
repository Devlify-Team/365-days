import unittest

from knn import KNeighborsClassifier, KNeighborsRegressor


class KNeighborsClassifierTests(unittest.TestCase):
    def test_classifies_by_majority_vote(self):
        X = [[0.0], [1.0], [4.0], [5.0]]
        y = ["left", "left", "right", "right"]
        model = KNeighborsClassifier(n_neighbors=3).fit(X, y)
        self.assertEqual(model.predict([[1.1]]), ["left"])

    def test_class_order_breaks_probability_ties_deterministically(self):
        model = KNeighborsClassifier(n_neighbors=2).fit([[0.0], [2.0]], ["first", "second"])
        self.assertEqual(model.predict([[1.0]]), ["first"])
        self.assertEqual(model.predict_proba([[1.0]]), [[0.5, 0.5]])

    def test_distance_weights_ignore_nonzero_neighbors_when_exact_match_exists(self):
        model = KNeighborsClassifier(n_neighbors=3, weights="distance").fit(
            [[1.0], [1.0], [3.0]], ["match", "match", "other"]
        )
        self.assertEqual(model.predict([[1.0]]), ["match"])
        self.assertEqual(model.predict_proba([[1.0]]), [[1.0, 0.0]])

    def test_kneighbors_returns_sorted_distances_and_stable_indices(self):
        model = KNeighborsClassifier(n_neighbors=2).fit([[3.0], [0.0], [2.0]], [0, 1, 2])
        distances, indices = model.kneighbors([[1.0]])
        self.assertEqual(indices, [[1, 2]])
        self.assertEqual(distances, [[1.0, 1.0]])


class KNeighborsRegressorTests(unittest.TestCase):
    def test_predicts_uniform_neighbor_average(self):
        model = KNeighborsRegressor(n_neighbors=2).fit([[0.0], [2.0]], [0.0, 4.0])
        self.assertEqual(model.predict([[1.0]]), [2.0])

    def test_distance_weighting_uses_inverse_distance(self):
        model = KNeighborsRegressor(n_neighbors=2, weights="distance").fit(
            [[0.0], [3.0]], [0.0, 12.0]
        )
        self.assertAlmostEqual(model.predict([[1.0]])[0], 4.0)

    def test_regression_exact_match_ignores_other_neighbors(self):
        model = KNeighborsRegressor(n_neighbors=2, weights="distance").fit(
            [[1.0], [2.0]], [7.0, 100.0]
        )
        self.assertEqual(model.predict([[1.0]]), [7.0])


class InputValidationTests(unittest.TestCase):
    def test_rejects_invalid_parameters(self):
        with self.assertRaisesRegex(ValueError, "n_neighbors"):
            KNeighborsClassifier(n_neighbors=0)
        with self.assertRaisesRegex(ValueError, "weights"):
            KNeighborsRegressor(weights="bad")

    def test_rejects_bad_training_shapes_and_targets(self):
        with self.assertRaisesRegex(ValueError, "same number of samples"):
            KNeighborsClassifier().fit([[0.0], [1.0]], ["only one"])
        with self.assertRaisesRegex(ValueError, "finite"):
            KNeighborsRegressor().fit([[0.0]], [float("nan")])
        with self.assertRaisesRegex(ValueError, "same number of features"):
            KNeighborsClassifier().fit([[0.0], [1.0, 2.0]], [0, 1])

    def test_rejects_invalid_queries_and_too_many_neighbors(self):
        model = KNeighborsClassifier(n_neighbors=2).fit([[0.0], [1.0]], [0, 1])
        with self.assertRaisesRegex(ValueError, "cannot exceed"):
            model.kneighbors([[0.0]], n_neighbors=3)
        with self.assertRaisesRegex(ValueError, "same number of features"):
            model.predict([[0.0, 1.0]])
        with self.assertRaisesRegex(ValueError, "finite"):
            model.predict([[float("inf")]])

    def test_prediction_requires_fit(self):
        with self.assertRaisesRegex(RuntimeError, "fit the model"):
            KNeighborsRegressor().predict([[0.0]])


if __name__ == "__main__":
    unittest.main()
