"""Fit Gaussian Naive Bayes to a small, synthetic two-class dataset."""

from gaussian_nb import GaussianNB


X = [[-2.0, -1.0], [-1.0, -2.0], [-1.5, -1.0], [2.0, 1.0], [1.0, 2.0], [1.5, 1.0]]
y = ["cold", "cold", "cold", "warm", "warm", "warm"]

model = GaussianNB().fit(X, y)
queries = [[-1.2, -1.0], [1.2, 1.1], [0.0, 0.0]]
for features, label, probabilities in zip(queries, model.predict(queries), model.predict_proba(queries)):
    print(f"features={features} prediction={label} probabilities={dict(zip(model.classes_, probabilities))}")
