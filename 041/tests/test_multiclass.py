import unittest

from multiclass import MulticlassPerceptron


class MulticlassPerceptronTests(unittest.TestCase):
    @staticmethod
    def data():
        X = [
            [-2.0, 0.0], [-1.5, -0.2],
            [2.0, 0.0], [1.5, -0.2],
            [0.0, 2.0], [0.0, 1.5],
        ]
        y = ["west", "west", "east", "east", "north", "north"]
        return X, y

    def test_one_vs_rest_learns_three_separable_classes(self):
        X, y = self.data()
        model = MulticlassPerceptron(strategy="ovr", epochs=100).fit(X, y)
        self.assertEqual(model.predict(X), y)
        self.assertEqual(len(model.models_), 3)
        self.assertEqual(len(model.decision_function(X)), len(y))

    def test_one_vs_one_learns_three_separable_classes(self):
        X, y = self.data()
        model = MulticlassPerceptron(strategy="ovo", epochs=100).fit(X, y)
        self.assertEqual(model.predict(X), y)
        self.assertEqual(len(model.models_), 3)
        self.assertEqual(len(model.decision_function(X)[0]), 3)

    def test_class_order_and_ties_are_deterministic(self):
        X, y = self.data()
        model = MulticlassPerceptron(strategy="ovr").fit(X, y)
        self.assertEqual(model.classes_, ("east", "north", "west"))
        self.assertEqual(model.predict(X), model.predict(X))

    def test_supports_unhashable_feature_rows_but_requires_hashable_labels(self):
        with self.assertRaisesRegex(ValueError, "hashable"):
            MulticlassPerceptron().fit([[0.0], [1.0]], [["a"], ["b"]])

    def test_rejects_bad_shapes_non_finite_features_and_single_class(self):
        with self.assertRaisesRegex(ValueError, "same number of samples"):
            MulticlassPerceptron().fit([[0.0], [1.0]], ["one"])
        with self.assertRaisesRegex(ValueError, "same number of features"):
            MulticlassPerceptron().fit([[0.0], [1.0, 2.0]], ["a", "b"])
        with self.assertRaisesRegex(ValueError, "finite"):
            MulticlassPerceptron().fit([[float("nan")]], ["a", "b"])
        with self.assertRaisesRegex(ValueError, "at least two classes"):
            MulticlassPerceptron().fit([[0.0], [1.0]], ["same", "same"])

    def test_rejects_invalid_parameters_and_predict_before_fit(self):
        with self.assertRaisesRegex(ValueError, "strategy"):
            MulticlassPerceptron(strategy="ovr-ovo")
        with self.assertRaisesRegex(ValueError, "learning_rate"):
            MulticlassPerceptron(learning_rate=0)
        with self.assertRaisesRegex(ValueError, "epochs"):
            MulticlassPerceptron(epochs=0)
        with self.assertRaisesRegex(RuntimeError, "fit the model"):
            MulticlassPerceptron().predict([[0.0]])

    def test_rejects_prediction_with_wrong_feature_count(self):
        X, y = self.data()
        model = MulticlassPerceptron().fit(X, y)
        with self.assertRaisesRegex(ValueError, "same number of features"):
            model.predict([[0.0]])


if __name__ == "__main__":
    unittest.main()
