"""Compare simple k-nearest neighbors classification and regression."""

from knn import KNeighborsClassifier, KNeighborsRegressor


classification_X = [[0.0, 0.0], [0.0, 1.0], [2.0, 0.0], [2.0, 1.0]]
classification_y = ["blue", "blue", "orange", "orange"]
classifier = KNeighborsClassifier(n_neighbors=3).fit(classification_X, classification_y)
print("Classification:", classifier.predict([[0.5, 0.5], [1.8, 0.4]]))
print("Class probabilities:", classifier.predict_proba([[0.5, 0.5], [1.8, 0.4]]))

regression_X = [[0.0], [1.0], [2.0], [3.0]]
regression_y = [0.0, 1.0, 4.0, 9.0]
regressor = KNeighborsRegressor(n_neighbors=2, weights="distance").fit(regression_X, regression_y)
print("Regression:", regressor.predict([[1.5], [2.5]]))
