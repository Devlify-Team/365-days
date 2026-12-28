"""Train a small linear SVM on a synthetic two-class dataset."""

from linear_svm import LinearSVM


X = [[-2.0, -1.0], [-1.0, -1.0], [-1.0, 0.0], [1.0, 0.0], [1.0, 1.0], [2.0, 1.0]]
y = ["left", "left", "left", "right", "right", "right"]

model = LinearSVM(C=1.0, learning_rate=0.01, epochs=500).fit(X, y)
print(f"Classes: {model.classes_}")
print(f"Final objective: {model.objective_history_[-1]:.4f}")
for features, target, prediction, score in zip(X, y, model.predict(X), model.decision_function(X)):
    print(f"features={features} target={target} prediction={prediction} score={score:.3f}")
