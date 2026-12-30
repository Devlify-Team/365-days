"""Cluster three synthetic groups with deterministic k-means++ initialization."""

from kmeans import KMeans


X = [[-5.0, -5.0], [-4.0, -5.0], [0.0, 4.0], [1.0, 4.0], [5.0, -4.0], [6.0, -4.0]]
model = KMeans(n_clusters=3, random_state=7).fit(X)

print(f"Iterations: {model.n_iter_}")
print(f"Inertia: {model.inertia_:.3f}")
for point, cluster in zip(X, model.labels_):
    print(f"point={point} cluster={cluster}")
print(f"Centroids: {model.cluster_centers_}")
