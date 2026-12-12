"""Customer segmentation using NumPy K-Means++ clustering, SVD PCA visualization, and persona profiling."""

import json
import os
from pathlib import Path
from typing import Any

from src.config import FIGURES_DIR, PROCESSED_DIR, ensure_directories, get_interest_columns

os.environ.setdefault("MPLCONFIGDIR", str(PROCESSED_DIR / ".mplcache"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

sns.set_theme(style="whitegrid", context="notebook")


def _standardize(X: np.ndarray) -> np.ndarray:
    """Zero-mean, unit-variance standardization."""
    mean = X.mean(axis=0)
    std = X.std(axis=0)
    std = np.where(std == 0, 1.0, std)
    return (X - mean) / std


def _kmeans_pp_init(X: np.ndarray, k: int, rng: np.random.Generator) -> np.ndarray:
    """Initialize K centroids using K-Means++ probabilistic seeding."""
    n = X.shape[0]
    centroids = np.empty((k, X.shape[1]), dtype=float)
    first_idx = int(rng.integers(0, n))
    centroids[0] = X[first_idx]
    closest_sq = np.sum((X - centroids[0]) ** 2, axis=1)

    for c in range(1, k):
        total = closest_sq.sum()
        if total <= 0:
            idx = int(rng.integers(0, n))
        else:
            probs = closest_sq / total
            idx = int(rng.choice(n, p=probs))
        centroids[c] = X[idx]
        dist_sq = np.sum((X - centroids[c]) ** 2, axis=1)
        closest_sq = np.minimum(closest_sq, dist_sq)
    return centroids


def fit_kmeans(
    X: np.ndarray, k: int, n_init: int = 15, max_iter: int = 150, random_state: int = 42
) -> tuple[np.ndarray, float, np.ndarray]:
    """Fit K-Means++ clustering across n_init restarts and return (labels, inertia, centroids)."""
    rng = np.random.default_rng(random_state)
    best_inertia = float("inf")
    best_labels = np.zeros(X.shape[0], dtype=int)
    best_centroids = np.zeros((k, X.shape[1]), dtype=float)

    for _ in range(n_init):
        centroids = _kmeans_pp_init(X, k, rng)
        for _ in range(max_iter):
            # Squared Euclidean distances (N x K)
            dists = np.sum((X[:, None, :] - centroids[None, :, :]) ** 2, axis=2)
            labels = np.argmin(dists, axis=1)
            new_centroids = np.array(
                [X[labels == j].mean(axis=0) if np.any(labels == j) else centroids[j] for j in range(k)]
            )
            if np.allclose(new_centroids, centroids, atol=1e-5):
                centroids = new_centroids
                break
            centroids = new_centroids

        dists = np.sum((X[:, None, :] - centroids[None, :, :]) ** 2, axis=2)
        labels = np.argmin(dists, axis=1)
        inertia = float(np.sum(dists[np.arange(X.shape[0]), labels]))
        if inertia < best_inertia:
            best_inertia = inertia
            best_labels = labels
            best_centroids = centroids

    return best_labels, best_inertia, best_centroids


def compute_silhouette(
    X: np.ndarray, labels: np.ndarray, sample_size: int = 3000, random_state: int = 42
) -> float:
    """Compute mean silhouette score on a deterministic sample using vectorized distances."""
    rng = np.random.default_rng(random_state)
    n = X.shape[0]
    if n > sample_size:
        idx = rng.choice(n, size=sample_size, replace=False)
        Xs, ls = X[idx], labels[idx]
    else:
        Xs, ls = X, labels

    # Pairwise Euclidean distance matrix
    sq_norms = np.sum(Xs ** 2, axis=1, keepdims=True)
    dist_sq = np.maximum(sq_norms + sq_norms.T - 2.0 * (Xs @ Xs.T), 0.0)
    dist_mat = np.sqrt(dist_sq)

    unique_labels = np.unique(ls)
    if len(unique_labels) < 2:
        return 0.0

    sil_vals = np.zeros(len(Xs), dtype=float)
    for i in range(len(Xs)):
        own_label = ls[i]
        own_mask = ls == own_label
        own_count = int(own_mask.sum())
        a_i = float(dist_mat[i, own_mask].sum() / (own_count - 1)) if own_count > 1 else 0.0

        b_i = float("inf")
        for other_label in unique_labels:
            if other_label == own_label:
                continue
            other_mask = ls == other_label
            if np.any(other_mask):
                b_i = min(b_i, float(dist_mat[i, other_mask].mean()))

        denom = max(a_i, b_i)
        sil_vals[i] = (b_i - a_i) / denom if denom > 0 else 0.0

    return float(sil_vals.mean())


def compute_pca_2d(X: np.ndarray) -> tuple[np.ndarray, list[float]]:
    """Project standardized features onto 2 principal components via SVD."""
    X_centered = X - X.mean(axis=0)
    _, S, Vt = np.linalg.svd(X_centered, full_matrices=False)
    coords = X_centered @ Vt[:2].T
    var = (S ** 2) / (X.shape[0] - 1)
    explained_ratio = (var[:2] / var.sum()).tolist()
    return coords, explained_ratio


def _build_persona_label(
    top_interests: list[str],
    mean_age: float,
    dominant_age_group: str,
    minor_pct: float,
) -> tuple[str, str, str]:
    """Derive a descriptive persona name, summary, and campaign playbook from cluster stats."""
    primary = top_interests[0].title()
    secondary = top_interests[1].title() if len(top_interests) > 1 else ""

    if mean_age < 22:
        tier = "Gen-Z"
    elif mean_age < 30:
        tier = "Millennial"
    elif mean_age < 40:
        tier = "Prime Adult"
    else:
        tier = "Established"

    name = f"{tier} {primary} & {secondary} Enthusiasts" if secondary else f"{tier} {primary} Enthusiasts"

    compliance_note = (
        "Includes under-18 users; enforce age-gating on restricted verticals."
        if minor_pct >= 10.0
        else "Predominantly adult audience suitable for full-funnel conversion campaigns."
    )
    summary = (
        f"Anchored in the {dominant_age_group} cohort (avg age {mean_age:.1f}) with strong affinity "
        f"for {', '.join(i.title() for i in top_interests[:3])}. {compliance_note}"
    )
    playbook = (
        f"Lead with short-form {primary.lower()} + {secondary.lower() if secondary else primary.lower()} "
        f"creatives; bundle cross-sell offers across {', '.join(top_interests[:3])}."
    )
    return name, summary, playbook


def run_segmentation(
    features_path: Path = PROCESSED_DIR / "users_features.csv",
    n_clusters: int | None = None,
) -> dict[str, Any]:
    """Evaluate K-Means clustering (K=3..9), fit final segments, and export profiles + plots."""
    ensure_directories()
    df = pd.read_csv(features_path, dtype={"user_id": str})

    interest_cols = get_interest_columns(df)
    interest_names = [c.replace("interest_", "") for c in interest_cols]

    feature_cols = ["user_age"] + interest_cols
    X_scaled = _standardize(df[feature_cols].to_numpy(dtype=float))

    # Evaluate K=3..9
    k_values = list(range(3, 10))
    inertias = []
    silhouettes = []
    for k in k_values:
        labels, inertia, _ = fit_kmeans(X_scaled, k=k, n_init=10, random_state=42)
        inertias.append(round(inertia, 2))
        silhouettes.append(round(compute_silhouette(X_scaled, labels, sample_size=3000, random_state=42), 4))

    if n_clusters is None:
        candidate_indices = [i for i, k in enumerate(k_values) if 5 <= k <= 7]
        best_idx = max(candidate_indices, key=lambda idx: silhouettes[idx])
        n_clusters = k_values[best_idx]

    # Plot Elbow & Silhouette curves
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
    axes[0].plot(k_values, inertias, marker="o", color="#2563EB", linewidth=2)
    axes[0].set_title("K-Means Elbow Curve (Inertia)", fontweight="bold")
    axes[0].set_xlabel("Number of Clusters (K)")
    axes[0].set_ylabel("Inertia")

    axes[1].plot(k_values, silhouettes, marker="s", color="#10B981", linewidth=2)
    axes[1].axvline(n_clusters, color="#EF4444", linestyle="--", label=f"Selected K = {n_clusters}")
    axes[1].set_title("Silhouette Score by Cluster Count", fontweight="bold")
    axes[1].set_xlabel("Number of Clusters (K)")
    axes[1].set_ylabel("Silhouette Score")
    axes[1].legend()
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "07_segmentation_elbow_silhouette.png", dpi=180)
    plt.close()

    # Final K-Means fit
    labels, _, _ = fit_kmeans(X_scaled, k=n_clusters, n_init=20, random_state=42)
    df["segment_id"] = labels

    global_rates = df[interest_cols].mean()
    profiles: list[dict[str, Any]] = []
    id_to_name: dict[int, str] = {}
    used_names: set[str] = set()

    for seg_id in sorted(df["segment_id"].unique()):
        sub = df[df["segment_id"] == seg_id]
        seg_rates = sub[interest_cols].mean()
        lift = (seg_rates / global_rates).sort_values(ascending=False)
        top_cols = lift.head(3).index.tolist()
        top_interests = [c.replace("interest_", "") for c in top_cols]

        mean_age = float(sub["user_age"].mean())
        dominant_ag = str(sub["age_group"].value_counts().idxmax())
        minor_pct = float(sub["is_minor"].mean() * 100)

        persona_name, summary, playbook = _build_persona_label(
            top_interests, mean_age, dominant_ag, minor_pct
        )
        if persona_name in used_names:
            persona_name = f"{persona_name} (Seg {seg_id + 1})"
        used_names.add(persona_name)
        id_to_name[int(seg_id)] = persona_name

        gender_dist = {k: int(v) for k, v in sub["user_gender"].value_counts().items()}
        top_countries = [
            {"country": str(k), "count": int(v), "pct": round(v / len(sub) * 100, 1)}
            for k, v in sub["country"].value_counts().head(3).items()
        ]

        profiles.append(
            {
                "segment_id": int(seg_id),
                "segment_name": persona_name,
                "size": int(len(sub)),
                "share_pct": round(len(sub) / len(df) * 100, 2),
                "mean_age": round(mean_age, 2),
                "median_age": float(sub["user_age"].median()),
                "dominant_age_group": dominant_ag,
                "minor_pct": round(minor_pct, 2),
                "avg_interest_count": round(float(sub["interest_count"].mean()), 2),
                "top_interests": [
                    {
                        "interest": c.replace("interest_", ""),
                        "adoption_pct": round(float(seg_rates[c] * 100), 1),
                        "lift": round(float(lift[c]), 2),
                    }
                    for c in lift.head(4).index
                ],
                "gender_counts": gender_dist,
                "top_countries": top_countries,
                "summary": summary,
                "playbook": playbook,
            }
        )

    df["segment_name"] = df["segment_id"].map(id_to_name)

    # PCA 2D visualization + Cluster Interest Lift Heatmap
    coords, explained_ratio = compute_pca_2d(X_scaled)
    df["pca_1"] = coords[:, 0]
    df["pca_2"] = coords[:, 1]

    fig, axes = plt.subplots(1, 2, figsize=(16, 6.2))
    sample_df = df.sample(n=min(3000, len(df)), random_state=42)
    sns.scatterplot(
        data=sample_df,
        x="pca_1",
        y="pca_2",
        hue="segment_name",
        palette="tab10",
        alpha=0.65,
        s=28,
        ax=axes[0],
    )
    axes[0].set_title(
        f"Customer Segments in PCA Space (Var Explained: {sum(explained_ratio) * 100:.1f}%)",
        fontweight="bold",
    )
    axes[0].set_xlabel(f"PC1 ({explained_ratio[0] * 100:.1f}%)")
    axes[0].set_ylabel(f"PC2 ({explained_ratio[1] * 100:.1f}%)")
    axes[0].legend(title="Persona", fontsize=8, loc="best")

    lift_matrix = (df.groupby("segment_name")[interest_cols].mean() / global_rates).round(2)
    lift_matrix.columns = [c.title() for c in interest_names]
    sns.heatmap(
        lift_matrix,
        annot=True,
        fmt=".2f",
        cmap="YlOrRd",
        center=1.0,
        ax=axes[1],
        cbar_kws={"label": "Interest Lift vs Global Baseline"},
    )
    axes[1].set_title("Segment-by-Interest Lift Matrix (>1.0 = Over-Indexed)", fontweight="bold")
    axes[1].set_xlabel("Interest")
    axes[1].set_ylabel("")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "08_segmentation_pca_and_profiles.png", dpi=180)
    plt.close()

    out_csv = PROCESSED_DIR / "users_segmented.csv"
    df.drop(columns=["pca_1", "pca_2"]).to_csv(out_csv, index=False)

    seg_summary = {
        "selected_k": int(n_clusters),
        "evaluation": [
            {"k": k, "inertia": inert, "silhouette": sil}
            for k, inert, sil in zip(k_values, inertias, silhouettes)
        ],
        "pca_variance_explained_pct": round(float(sum(explained_ratio) * 100), 2),
        "segments": sorted(profiles, key=lambda x: x["size"], reverse=True),
    }
    out_json = PROCESSED_DIR / "segment_profiles.json"
    out_json.write_text(json.dumps(seg_summary, indent=2), encoding="utf-8")

    print(f"Segmentation complete (K={n_clusters}). Saved {out_csv} and {out_json}")
    return seg_summary


def main() -> None:
    """Run segmentation pipeline."""
    run_segmentation()


if __name__ == "__main__":
    main()
