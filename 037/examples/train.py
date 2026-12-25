"""Fit a small AdaBoost classifier to a synthetic two-feature dataset."""

from adaboost import AdaBoostClassifier


X = [[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [2.0, 1.0], [2.0, 0.0], [3.0, 1.0]]
y = ["blue", "blue", "blue", "orange", "orange", "orange"]

model = AdaBoostClassifier(n_estimators=10, learning_rate=0.8).fit(X, y)
print(f"Classes: {model.classes_}")
print(f"Weak learners fitted: {len(model.estimators_)}")
print(f"Weighted training errors: {[round(error, 3) for error in model.estimator_errors_]}")
for features, actual, predicted in zip(X, y, model.predict(X)):
    print(f"features={features} target={actual} prediction={predicted}")
