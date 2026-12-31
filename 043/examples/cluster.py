"""Example run of agglomerative hierarchical clustering on three 2D groups."""

from hierarchical import AgglomerativeClustering


def main() -> None:
    points = [
        [0.0, 0.0],
        [0.4, 0.3],
        [0.2, 0.5],
        [5.0, 5.0],
        [5.3, 4.9],
        [5.1, 5.4],
        [10.0, 0.0],
        [10.2, 0.4],
        [9.8, 0.2],
    ]

    for linkage in ("single", "complete", "average"):
        model = AgglomerativeClustering(n_clusters=3, linkage=linkage)
        labels = model.fit_predict(points)
        print(f"linkage={linkage:8s} labels={labels}")
        assert model.merges_ is not None
        last_merge = model.merges_[-1]
        print(
            f"  final merge: ({last_merge.left}, {last_merge.right}) "
            f"distance={last_merge.distance:.3f} size={last_merge.size}"
        )


if __name__ == "__main__":
    main()
