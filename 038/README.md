# k-nearest neighbors classifier and regressor

- **Day:** 038
- **Month:** 2 — Classical ML Projects
- **Category:** Classification and regression
- **Primary GitHub:** `ml-from-scratch`
- **Alternative:** scikit-learn
- **Slug:** `k-nearest-neighbors-classifier-and-regressor`

A dependency-free implementation of k-nearest neighbors for classification and regression. It ranks training rows by Euclidean distance, then uses either uniform voting or inverse-distance weights.

## Run the example and tests

From this folder, run:

```bash
PYTHONPATH=src python3 examples/train.py
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

No third-party packages or downloaded datasets are needed.

## Model in brief

For each query, the implementation computes Euclidean distances to all training rows, sorts neighbors by distance and then original row order, and selects the nearest `n_neighbors`. The classifier returns class probabilities and chooses the highest-probability class; ties follow first-seen training-label order. The regressor returns the weighted mean of neighbor targets. With `weights="distance"`, each nonzero-distance neighbor receives weight `1 / distance`; exact matches take precedence, with multiple exact matches averaged equally.

KNN stores the training data and performs work at prediction time. It can be slow and memory-intensive for large datasets. Euclidean distance is sensitive to feature scales, so scale features using training data only when units differ. This educational version supports finite numeric features and does not implement missing values, categorical distances, approximate neighbor search, or advanced metrics. For a maintained implementation, see [scikit-learn's nearest neighbors guide](https://scikit-learn.org/stable/modules/neighbors.html).
