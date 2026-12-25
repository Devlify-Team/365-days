import unittest

from adaboost import AdaBoostClassifier


class AdaBoostClassifierTests(unittest.TestCase):
    def test_fits_separable_binary_data_with_zero_error_stump(self):
        X = [[0.0], [1.0], [2.0], [3.0]]
        y = ["low", "low", "high", "high"]
        model = AdaBoostClassifier(n_estimators=10).fit(X, y)
        self.assertEqual(model.predict(X), y)
        self.assertEqual(len(model.estimators_), 1)
        self.assertEqual(model.estimator_errors_, [0.0])
        self.assertGreater(model.estimator_weights_[0], 0.0)
        self.assertEqual(model.classes_, ["low", "high"])

    def test_handles_numeric_labels_and_multiple_features(self):
        X = [[0, 0], [0, 1], [2, 0], [2, 1]]
        y = [0, 0, 1, 1]
        model = AdaBoostClassifier().fit(X, y)
        self.assertEqual(model.predict(X), y)
        self.assertEqual(len(model.decision_function(X)), len(y))
        self.assertEqual(model.n_features_in_, 2)

    def test_constant_features_fall_back_to_majority_class(self):
        X = [[3.0], [3.0], [3.0], [3.0]]
        y = ["majority", "majority", "majority", "minority"]
        model = AdaBoostClassifier(n_estimators=5).fit(X, y)
        self.assertEqual(model.predict(X), ["majority"] * 4)
        self.assertEqual(len(model.estimators_), 1)

    def test_fit_is_deterministic(self):
        X = [[0.0], [1.0], [2.0], [3.0], [4.0]]
        y = [0, 1, 0, 1, 1]
        first = AdaBoostClassifier(n_estimators=8).fit(X, y)
        second = AdaBoostClassifier(n_estimators=8).fit(X, y)
        self.assertEqual(first.predict(X), second.predict(X))
        self.assertEqual(first.estimator_errors_, second.estimator_errors_)
        self.assertEqual(first.estimator_weights_, second.estimator_weights_)

    def test_rejects_bad_shapes_non_finite_features_and_non_binary_labels(self):
        with self.assertRaisesRegex(ValueError, "same number of samples"):
            AdaBoostClassifier().fit([[0.0], [1.0]], [0])
        with self.assertRaisesRegex(ValueError, "same number of features"):
            AdaBoostClassifier().fit([[0.0], [1.0, 2.0]], [0, 1])
        with self.assertRaisesRegex(ValueError, "finite"):
            AdaBoostClassifier().fit([[float("nan")]], [0, 1])
        with self.assertRaisesRegex(ValueError, "exactly two classes"):
            AdaBoostClassifier().fit([[0.0], [1.0], [2.0]], [0, 1, 2])

    def test_rejects_invalid_parameters_and_prediction_before_fit(self):
        with self.assertRaisesRegex(ValueError, "n_estimators"):
            AdaBoostClassifier(n_estimators=0)
        with self.assertRaisesRegex(ValueError, "learning_rate"):
            AdaBoostClassifier(learning_rate=0)
        with self.assertRaisesRegex(RuntimeError, "fit the model"):
            AdaBoostClassifier().predict([[0.0]])


if __name__ == "__main__":
    unittest.main()
