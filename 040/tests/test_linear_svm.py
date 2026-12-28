import unittest

from linear_svm import LinearSVM


class LinearSVMTests(unittest.TestCase):
    @staticmethod
    def data():
        X = [[-2.0, -1.0], [-1.0, -1.0], [1.0, 1.0], [2.0, 1.0]]
        y = ["left", "left", "right", "right"]
        return X, y

    def test_learns_linearly_separable_classes(self):
        X, y = self.data()
        model = LinearSVM(learning_rate=0.01, epochs=500).fit(X, y)
        self.assertEqual(model.predict(X), y)
        scores = model.decision_function(X)
        self.assertTrue(all(score < 0 for score in scores[:2]))
        self.assertTrue(all(score > 0 for score in scores[2:]))

    def test_objective_decreases_and_history_includes_initial_value(self):
        X, y = self.data()
        model = LinearSVM(epochs=100).fit(X, y)
        self.assertEqual(len(model.objective_history_), 101)
        self.assertLess(model.objective_history_[-1], model.objective_history_[0])

    def test_fit_is_deterministic(self):
        X, y = self.data()
        first = LinearSVM(epochs=50).fit(X, y)
        second = LinearSVM(epochs=50).fit(X, y)
        self.assertEqual(first.coef_, second.coef_)
        self.assertEqual(first.intercept_, second.intercept_)
        self.assertEqual(first.objective_history_, second.objective_history_)

    def test_supports_single_feature_and_stable_class_order(self):
        model = LinearSVM(epochs=300).fit([[-2.0], [-1.0], [1.0], [2.0]], ["z", "z", "a", "a"])
        self.assertEqual(model.classes_, ("a", "z"))
        self.assertEqual(model.n_features_in_, 1)
        self.assertEqual(model.predict([[-2.0], [2.0]]), ["z", "a"])

    def test_rejects_bad_shapes_and_non_binary_labels(self):
        with self.assertRaisesRegex(ValueError, "same number of samples"):
            LinearSVM().fit([[0.0], [1.0]], ["one"])
        with self.assertRaisesRegex(ValueError, "same number of features"):
            LinearSVM().fit([[0.0], [1.0, 2.0]], ["a", "b"])
        with self.assertRaisesRegex(ValueError, "finite"):
            LinearSVM().fit([[float("nan")]], ["a", "b"])
        with self.assertRaisesRegex(ValueError, "exactly two classes"):
            LinearSVM().fit([[0.0], [1.0], [2.0]], ["a", "b", "c"])

    def test_rejects_invalid_parameters_and_prediction_before_fit(self):
        with self.assertRaisesRegex(ValueError, "C"):
            LinearSVM(C=0)
        with self.assertRaisesRegex(ValueError, "learning_rate"):
            LinearSVM(learning_rate=float("inf"))
        with self.assertRaisesRegex(ValueError, "epochs"):
            LinearSVM(epochs=0)
        with self.assertRaisesRegex(RuntimeError, "fit the model"):
            LinearSVM().predict([[0.0]])

    def test_rejects_prediction_with_wrong_feature_count(self):
        model = LinearSVM().fit([[0.0], [1.0]], ["a", "b"])
        with self.assertRaisesRegex(ValueError, "same number of features"):
            model.predict([[0.0, 1.0]])


if __name__ == "__main__":
    unittest.main()
