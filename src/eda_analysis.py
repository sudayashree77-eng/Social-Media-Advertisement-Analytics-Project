"""Exploratory Data Analysis (EDA) and Matplotlib/Seaborn visualization generator."""

import json
import os
from pathlib import Path
from typing import Any

from src.config import AGE_GROUP_ORDER, FIGURES_DIR, PROCESSED_DIR, ensure_directories, get_interest_columns

os.environ.setdefault("MPLCONFIGDIR", str(PROCESSED_DIR / ".mplcache"))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

sns.set_theme(style="whitegrid", context="notebook")
PALETTE = ["#2563EB", "#0EA5E9", "#10B981", "#F59E0B", "#EF4444", "#8B5CF6"]


def run_eda(
    features_path: Path = PROCESSED_DIR / "users_features.csv",
    exploded_path: Path = PROCESSED_DIR / "user_interests_exploded.csv",
) -> dict[str, Any]:
    """Compute EDA metrics and generate publication-quality Matplotlib/Seaborn charts."""
    ensure_directories()

    df = pd.read_csv(features_path, dtype={"user_id": str})
    exploded = pd.read_csv(exploded_path, dtype={"user_id": str})

    df["age_group"] = pd.Categorical(df["age_group"], categories=AGE_GROUP_ORDER, ordered=True)
    interest_cols = get_interest_columns(df)
    interest_names = [c.replace("interest_", "") for c in interest_cols]

    # 1. Age & Gender Distribution
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))
    sns.histplot(df["user_age"], bins=25, kde=True, color="#2563EB", ax=axes[0])
    axes[0].axvline(df["user_age"].mean(), color="#EF4444", linestyle="--", linewidth=1.8,
                    label=f"Mean: {df['user_age'].mean():.2f}")
    axes[0].axvline(df["user_age"].median(), color="#10B981", linestyle=":", linewidth=2.0,
                    label=f"Median: {df['user_age'].median():.0f}")
    axes[0].set_title("User Age Distribution (n = 10,000)", fontweight="bold")
    axes[0].set_xlabel("User Age")
    axes[0].set_ylabel("User Count")
    axes[0].legend()

    ag_gender = pd.crosstab(df["age_group"], df["user_gender"])[["Male", "Female", "Other"]]
    ag_gender.plot(kind="bar", stacked=True, color=["#2563EB", "#EC4899", "#8B5CF6"], ax=axes[1])
    axes[1].set_title("Age Group Composition by Gender", fontweight="bold")
    axes[1].set_xlabel("Age Group")
    axes[1].set_ylabel("Users")
    axes[1].tick_params(axis="x", rotation=0)
    axes[1].legend(title="Gender")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "01_age_and_gender_distribution.png", dpi=180)
    plt.close()

    # 2. Country & Macro-Region Distribution
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))
    country_counts = df["country"].value_counts().sort_values(ascending=True)
    bars = axes[0].barh(country_counts.index, country_counts.values, color="#0EA5E9")
    axes[0].set_title("Audience Volume by Country", fontweight="bold")
    axes[0].set_xlabel("Number of Users")
    for bar in bars:
        w = bar.get_width()
        axes[0].text(w + 35, bar.get_y() + bar.get_height() / 2,
                     f"{int(w):,} ({w / len(df) * 100:.1f}%)", va="center", fontsize=9)
    axes[0].set_xlim(0, country_counts.max() * 1.25)

    region_counts = df["macro_region"].value_counts()
    axes[1].pie(
        region_counts.values,
        labels=[f"{k}\n({v:,} | {v / len(df) * 100:.1f}%)" for k, v in region_counts.items()],
        colors=["#2563EB", "#10B981", "#F59E0B", "#8B5CF6"],
        startangle=140,
        wedgeprops={"edgecolor": "white", "linewidth": 2},
    )
    axes[1].set_title("Macro-Region Audience Share", fontweight="bold")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "02_country_and_region_distribution.png", dpi=180)
    plt.close()

    # 3. Country x Age Group Heatmap (Row %)
    country_ag_pct = pd.crosstab(df["country"], df["age_group"], normalize="index") * 100
    country_order = df["country"].value_counts().index
    country_ag_pct = country_ag_pct.loc[country_order]

    plt.figure(figsize=(11, 6))
    sns.heatmap(country_ag_pct, annot=True, fmt=".1f", cmap="YlGnBu", cbar_kws={"label": "Share within Country (%)"})
    plt.title("Age Group Share (%) Across Top Markets", fontweight="bold")
    plt.xlabel("Age Group")
    plt.ylabel("Country (Ordered by Total Volume)")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "03_country_age_heatmap.png", dpi=180)
    plt.close()

    # 4. Interest Popularity & Interest Count per User
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))
    int_counts = exploded["interest"].value_counts().sort_values(ascending=True)
    bars = axes[0].barh(int_counts.index.str.title(), int_counts.values, color="#10B981")
    axes[0].set_title("Interest Category Reach (Total Mentions)", fontweight="bold")
    axes[0].set_xlabel("Users with Interest")
    for bar in bars:
        w = bar.get_width()
        axes[0].text(w + 18, bar.get_y() + bar.get_height() / 2,
                     f"{int(w):,} ({w / len(df) * 100:.1f}%)", va="center", fontsize=8.5)
    axes[0].set_xlim(0, int_counts.max() * 1.25)

    ic_dist = df["interest_count"].value_counts().sort_index()
    bars2 = axes[1].bar(ic_dist.index.astype(str), ic_dist.values, color=["#2563EB", "#0EA5E9", "#8B5CF6"], width=0.55)
    axes[1].set_title("Interests per User Distribution", fontweight="bold")
    axes[1].set_xlabel("Number of Interests Listed")
    axes[1].set_ylabel("Number of Users")
    for bar in bars2:
        h = bar.get_height()
        axes[1].text(bar.get_x() + bar.get_width() / 2, h + 60,
                     f"{int(h):,}\n({h / len(df) * 100:.1f}%)", ha="center", fontsize=9)
    axes[1].set_ylim(0, ic_dist.max() * 1.18)
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "04_interest_popularity_and_count.png", dpi=180)
    plt.close()

    # 5. Interest Penetration (%) by Age Group and Gender
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))
    age_int_pct = df.groupby("age_group", observed=False)[interest_cols].mean() * 100
    age_int_pct.columns = [c.title() for c in interest_names]
    sns.heatmap(age_int_pct.T, annot=True, fmt=".1f", cmap="RdPu", ax=axes[0],
                cbar_kws={"label": "Adoption Rate (%)"})
    axes[0].set_title("Interest Adoption (%) by Age Group", fontweight="bold")
    axes[0].set_xlabel("Age Group")
    axes[0].set_ylabel("Interest")

    gender_int_pct = df.groupby("user_gender")[interest_cols].mean() * 100
    gender_int_pct.columns = [c.title() for c in interest_names]
    sns.heatmap(gender_int_pct.T, annot=True, fmt=".1f", cmap="Blues", ax=axes[1],
                cbar_kws={"label": "Adoption Rate (%)"})
    axes[1].set_title("Interest Adoption (%) by Gender", fontweight="bold")
    axes[1].set_xlabel("Gender")
    axes[1].set_ylabel("")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "05_interest_by_age_and_gender_heatmap.png", dpi=180)
    plt.close()

    # 6. Interest Co-occurrence Matrix
    mat = df[interest_cols].values
    cooc = mat.T @ mat
    cooc_df = pd.DataFrame(cooc, index=[c.title() for c in interest_names],
                           columns=[c.title() for c in interest_names])
    mask = np.eye(len(interest_names), dtype=bool)
    cooc_offdiag = cooc_df.mask(mask)

    plt.figure(figsize=(11, 8.5))
    sns.heatmap(cooc_offdiag, annot=True, fmt=".0f", cmap="OrRd",
                cbar_kws={"label": "Shared Users (Co-occurrence Count)"})
    plt.title("Interest Co-Occurrence Matrix (Shared Users Across Pairings)", fontweight="bold")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "06_interest_cooccurrence_heatmap.png", dpi=180)
    plt.close()

    # Compute top co-occurring pairs
    pair_list = []
    for i in range(len(interest_names)):
        for j in range(i + 1, len(interest_names)):
            count = int(cooc[i, j])
            p_i = mat[:, i].mean()
            p_j = mat[:, j].mean()
            p_ij = count / len(df)
            lift = round(float(p_ij / (p_i * p_j)), 3) if p_i * p_j > 0 else 0.0
            pair_list.append({
                "pair": f"{interest_names[i]} + {interest_names[j]}",
                "count": count,
                "share_pct": round(p_ij * 100, 2),
                "lift": lift,
            })
    pair_list.sort(key=lambda x: x["count"], reverse=True)

    summary: dict[str, Any] = {
        "total_records": int(len(df)),
        "minor_count": int(df["is_minor"].sum()),
        "adult_count": int((~df["is_minor"]).sum()),
        "age_stats": {
            "mean": round(float(df["user_age"].mean()), 2),
            "median": float(df["user_age"].median()),
            "std": round(float(df["user_age"].std()), 2),
            "min": int(df["user_age"].min()),
            "max": int(df["user_age"].max()),
        },
        "gender_counts": {k: int(v) for k, v in df["user_gender"].value_counts().items()},
        "age_group_counts": {str(k): int(v) for k, v in df["age_group"].value_counts().sort_index().items()},
        "country_counts": {k: int(v) for k, v in df["country"].value_counts().items()},
        "macro_region_counts": {k: int(v) for k, v in df["macro_region"].value_counts().items()},
        "interest_counts": {k: int(v) for k, v in exploded["interest"].value_counts().items()},
        "top_10_cooccurring_pairs": pair_list[:10],
        "bottom_5_cooccurring_pairs": pair_list[-5:],
        "age_group_interest_pct": age_int_pct.round(2).to_dict(orient="index"),
        "gender_interest_pct": gender_int_pct.round(2).to_dict(orient="index"),
    }

    summary_path = PROCESSED_DIR / "eda_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"EDA summary written to {summary_path}")
    print(f"Saved 6 EDA figures to {FIGURES_DIR}")
    return summary


def main() -> None:
    """Run EDA pipeline."""
    run_eda()


if __name__ == "__main__":
    main()
