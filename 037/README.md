# AdaBoost classifier from scratch

- **Day:** 037
- **Month:** 2 — Classical ML Projects
- **Category:** Ensemble
- **Primary GitHub:** `ml-from-scratch`
- **Alternative:** scikit-learn
- **Slug:** `adaboost-classifier-from-scratch`

A compact, dependency-free binary AdaBoost classifier. It repeatedly fits a decision stump to the current sample weights, gives better stumps more influence, and raises the weight of misclassified examples.

## Run the example and tests

From this folder, run:

```bash
PYTHONPATH=src python3 examples/train.py
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

No third-party packages or downloaded datasets are needed.

## Model in brief

The implementation follows discrete AdaBoost with labels mapped to −1 and +1. For each round it searches numeric feature thresholds and both stump directions, then selects the stump with the lowest weighted classification error. Its vote weight is one half of the log odds of that error, scaled by `learning_rate`. Sample weights are updated in log space to avoid unnecessary numerical underflow. Training stops when no stump beats chance or a stump classifies all training examples correctly.

`classes_[0]` maps to −1 and `classes_[1]` maps to +1; the returned labels use the original values. The project supports exactly two classes and finite numeric features. It does not implement multiclass boosting, missing values, categorical features, sample-weight inputs, pruning, or optimized split search. Decision stumps are intentionally simple weak learners; the example dataset is synthetic and should not be read as a performance benchmark. For a production implementation with broader options, see [scikit-learn's `AdaBoostClassifier`](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.AdaBoostClassifier.html).
