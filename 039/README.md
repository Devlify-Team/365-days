# Gaussian Naive Bayes from scratch

- **Day:** 039
- **Month:** 2 — Classical ML Projects
- **Category:** Classification
- **Primary GitHub:** `ml-from-scratch`
- **Alternative:** scikit-learn
- **Slug:** `gaussian-naive-bayes-from-scratch`

A dependency-free classifier that models each numeric feature as a Gaussian distribution within each class. It combines feature likelihoods with class priors in log space and returns predictions and normalized probabilities.

## Run the example and tests

From this folder, run:

```bash
PYTHONPATH=src python3 examples/train.py
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

No third-party packages or downloaded datasets are needed.

## Model in brief

For class `c` and feature `j`, training estimates the class-specific mean and population variance. For a query feature value `xⱼ`, the Gaussian log likelihood is `−½[log(2πσ²ⱼc) + (xⱼ−μⱼc)²/σ²ⱼc]`. The model adds these feature log likelihoods to the log class prior, then normalizes with log-sum-exp for `predict_proba`.

The “naive” assumption is conditional independence of features within a class. Gaussian Naive Bayes can still be a useful baseline when this assumption is imperfect, but correlated features can make its probabilities overconfident. `var_smoothing` adds a small fraction of the largest global feature variance to prevent zero-variance features from breaking the likelihood calculation. This implementation accepts finite numeric features and hashable labels; it does not support missing values or sample weights. For a maintained version, see [scikit-learn's `GaussianNB`](https://scikit-learn.org/stable/modules/generated/sklearn.naive_bayes.GaussianNB.html).
