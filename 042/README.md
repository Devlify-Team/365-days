# k-means clustering from scratch

- **Day:** 042
- **Month:** 2 — Classical ML Projects
- **Category:** Clustering
- **Primary GitHub:** `ml-from-scratch`
- **Alternative:** scikit-learn
- **Slug:** `k-means-clustering-from-scratch`

A dependency-free Lloyd-style k-means implementation for finite numeric feature vectors. It uses seeded k-means++ initialization, nearest-centroid assignments, mean updates, and reports final inertia.

## Run the example and tests

From this folder, run:

```bash
PYTHONPATH=src python3 examples/cluster.py
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

No third-party packages or downloaded datasets are needed.

## Model in brief

K-means++ chooses the first seed at random, then samples later seeds with probability proportional to each observation's squared distance from its nearest existing centroid. Each Lloyd iteration assigns every observation to its nearest centroid and replaces each non-empty centroid with the mean of its assigned rows. Iteration stops when the largest squared centroid movement is at most `tol ** 2` or `max_iter` is reached. Inertia is the sum of squared distances from observations to their assigned centroid.

Cluster IDs are arbitrary and can change with initialization; set `random_state` to reproduce a run. K-means favors roughly compact, spherical groups and can be sensitive to feature scales and outliers. This small implementation keeps an empty cluster's previous centroid and requires at least `n_clusters` distinct observations. It does not implement sample weights, alternate distance metrics, or automatic scaling. For a production implementation, see [scikit-learn's `KMeans`](https://scikit-learn.org/stable/modules/generated/sklearn.cluster.KMeans.html).
