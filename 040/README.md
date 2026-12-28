# Support vector machine with a linear kernel

- **Day:** 040
- **Month:** 2 — Classical ML Projects
- **Category:** Classification
- **Primary GitHub:** `ml-from-scratch`
- **Alternative:** scikit-learn
- **Slug:** `linear-support-vector-machine`

A dependency-free binary linear support vector classifier trained with full-batch subgradient descent. It minimizes a regularized hinge-loss objective and exposes raw decision scores.

## Run the example and tests

From this folder, run:

```bash
PYTHONPATH=src python3 examples/train.py
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

No third-party packages or downloaded datasets are needed.

## Model in brief

Labels are sorted into `classes_`; the first maps to −1 and the second to +1. The model minimizes `0.5 × ||w||² + C × mean(max(0, 1 − y × (w · x + b)))`. Each batch step uses the hinge-loss subgradient for examples whose margin is below 1. The intercept is not regularized. `decision_function` returns signed distances from the separating hyperplane; positive scores select the second class.

This project implements the primal linear model, not a kernel trick. It does not include multiclass strategies, probability calibration, automatic feature scaling, or optimized solvers. Scaling matters because the hinge objective and margins depend on feature magnitudes. For a maintained implementation with regularization options and optimized solvers, see [scikit-learn's `SVC`](https://scikit-learn.org/stable/modules/generated/sklearn.svm.SVC.html) with a linear kernel.
