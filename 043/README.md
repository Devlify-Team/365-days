# Hierarchical clustering from scratch

- **Day:** 043
- **Month:** 2 — Classical ML Projects
- **Category:** Clustering
- **Primary GitHub:** `ml-from-scratch`
- **Alternative:** scikit-learn
- **Slug:** `hierarchical-clustering-from-scratch`

A dependency-free agglomerative hierarchical clustering implementation for finite numeric feature vectors. It supports `single`, `complete`, and `average` linkage with Euclidean distance and records the full bottom-up merge history.

## Run the example and tests

From this folder, run:

```bash
PYTHONPATH=src python3 examples/cluster.py
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

No third-party packages or downloaded datasets are needed.

## Model in brief

Each observation begins as its own singleton cluster. At every step, the algorithm merges the pair of active clusters with the smallest linkage distance:

- `single`: minimum pairwise Euclidean distance between members
- `complete`: maximum pairwise Euclidean distance between members
- `average`: mean pairwise Euclidean distance between members

Merging continues until one root cluster remains, producing `n_samples - 1` `MergeStep` records (`left`, `right`, `distance`, `size`). Cluster labels are extracted at the step where `n_clusters` active clusters remain, ordered deterministically by each cluster's smallest member index.

This small implementation uses pairwise distance recomputation over lists and is intended for learning and small datasets. It does not implement Ward linkage, alternate metrics, or sparse inputs. For a production implementation, see [scikit-learn's `AgglomerativeClustering`](https://scikit-learn.org/stable/modules/generated/sklearn.cluster.AgglomerativeClustering.html).
