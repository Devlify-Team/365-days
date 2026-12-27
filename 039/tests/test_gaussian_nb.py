import math
import unittest

from gaussian_nb import GaussianNB


class GaussianNBTests(unittest.TestCase):
    @staticmethod
    def data():
        X = [[-2.0, -1.0], [-1.0, -2.0], [-1.5, -1.0], [2.0, 1.0], [1.0, 2.0], [1.5, 1.0]]
        y = ["cold", "cold", "cold", "warm", "warm", "warm"]
        return X, y

    def test_learns_separated_classes_and_returns_probabilities(self):
        X, y = self.data()
        model = GaussianNB().fit(X, y)
        self.assertEqual(model.predict(X), y)
        probabilities = model.predict_proba([[-1.2, -1.2], [1.2, 1.2]])
        self.assertGreater(probabilities[0][model.classes_.index("cold")], 0.99)
        self.assertGreater(probabilities[1][model.classes_.index("warm")], 0.99)
        for row in probabilities:
            self.assertAlmostEqual(sum(row), 1.0)

    def test_class_order_and_priors_are_stable_and_reflect_counts(self):
        model = GaussianNB().fit([[0.0], [1.0], [2.0], [3.0]], ["z", "a", "a", "a"])
        self.assertEqual(model.classes_, ("a", "z"))
        self.assertEqual(model.class_prior_, (0.75, 0.25))
        self.assertEqual(model.class_count_, {"z": 1, "a": 3})

    def test_smooths_constant_features_and_supports_single_class(self):
        model = GaussianNB().fit([[2.0, 5.0], [2.0, 5.0]], ["only", "only"])
        self.assertTrue(all(value > 0.0 for value in model.var_["only"]))
        self.assertEqual(model.predict([[2.0, 5.0], [100.0, -100.0]]), ["only", "only"])
        self.assertEqual(model.predict_proba([[2.0, 5.0]]), [[1.0]])

    def test_log_probabilities_are_normalized(self):
        X, y = self.data()
        model = GaussianNB().fit(X, y)
        for row in model.predict_log_proba([[0.0, 0.0], [2.0, 1.0]]):
            self.assertAlmostEqual(math.fsum(math.exp(value) for value in row), 1.0)

    def test_rejects_bad_shapes_and_non_finite_data(self):
        with self.assertRaisesRegex(ValueError, "same number of samples"):
            GaussianNB().fit([[0.0], [1.0]], ["one"])
        with self.assertRaisesRegex(ValueError, "same number of features"):
            GaussianNB().fit([[0.0], [1.0, 2.0]], ["a", "b"])
        with self.assertRaisesRegex(ValueError, "finite"):
            GaussianNB().fit([[float("inf")]], ["a"])
        with self.assertRaisesRegex(ValueError, "NaN"):
            GaussianNB().fit([[0.0]], [float("nan")])

    def test_rejects_unhashable_labels_and_bad_smoothing(self):
        with self.assertRaisesRegex(ValueError, "hashable"):
            GaussianNB().fit([[0.0]], [["label"]])
        with self.assertRaisesRegex(ValueError, "var_smoothing"):
            GaussianNB(var_smoothing=-1.0)
        with self.assertRaisesRegex(ValueError, "var_smoothing"):
            GaussianNB(var_smoothing=float("inf"))

    def test_prediction_requires_fit_and_matching_feature_count(self):
        with self.assertRaisesRegex(RuntimeError, "fit the model"):
            GaussianNB().predict([[0.0]])
        model = GaussianNB().fit([[0.0, 1.0]], ["x"])
        with self.assertRaisesRegex(ValueError, "same number of features"):
            model.predict([[0.0]])


if __name__ == "__main__":
    unittest.main()
