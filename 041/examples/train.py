"""Compare one-vs-rest and one-vs-one multiclass perceptrons."""

from multiclass import MulticlassPerceptron


X = [[-2.0, 0.0], [-1.5, -0.2], [2.0, 0.0], [1.5, -0.2], [0.0, 2.0], [0.0, 1.5]]
y = ["west", "west", "east", "east", "north", "north"]
queries = [[-1.8, 0.0], [1.8, 0.0], [0.0, 1.8]]

for strategy in ("ovr", "ovo"):
    model = MulticlassPerceptron(strategy=strategy, epochs=100).fit(X, y)
    print(f"{strategy.upper()} models: {len(model.models_)}; predictions: {model.predict(queries)}")
    print(f"class scores: {model.decision_function(queries)}")
