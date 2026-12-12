"""
Flask Backend API Server for the Social Media Advertisement Analytics Dashboard.

Serves static assets from `frontend/` and dynamic analytics JSON/CSV endpoints
computed directly from `backend/output/cleaned_social_media_advertisement.csv`.
"""

from __future__ import annotations

import io
from pathlib import Path
from typing import Any

import pandas as pd
from flask import Flask, Response, jsonify, request, send_from_directory

from backend.eda import AGE_GROUP_ORDER, get_interest_columns
from backend.preprocessing import CLEANED_CSV_PATH

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

COUNTRY_COORDS: dict[str, dict[str, Any]] = {
    "United States": {"iso": "US", "lat": 39.8, "lon": -98.5},
    "Canada": {"iso": "CA", "lat": 56.1, "lon": -106.3},
    "Mexico": {"iso": "MX", "lat": 23.6, "lon": -102.5},
    "Brazil": {"iso": "BR", "lat": -14.2, "lon": -51.9},
    "United Kingdom": {"iso": "UK", "lat": 54.5, "lon": -3.4},
    "France": {"iso": "FR", "lat": 46.2, "lon": 2.2},
    "Germany": {"iso": "DE", "lat": 51.2, "lon": 10.4},
    "India": {"iso": "IN", "lat": 20.6, "lon": 78.9},
    "Japan": {"iso": "JP", "lat": 36.2, "lon": 138.3},
    "Australia": {"iso": "AU", "lat": -25.3, "lon": 133.8},
}


def load_cleaned_dataframe(csv_path: Path = CLEANED_CSV_PATH) -> pd.DataFrame:
    """Load the cleaned CSV dataset into memory with safe typing."""
    if not csv_path.exists():
        raise FileNotFoundError(
            f"Cleaned dataset not found at {csv_path}. Run `python -m backend.preprocessing` first."
        )
    df = pd.read_csv(csv_path, dtype={"user_id": str, "record_id": str}, keep_default_na=False)
    df["user_age"] = pd.to_numeric(df["user_age"], errors="coerce").fillna(0).astype(int)
    df["is_minor"] = df["is_minor"].astype(str).str.lower() == "true"
    return df


DF_CLEAN = load_cleaned_dataframe()
INTEREST_COLS = get_interest_columns(DF_CLEAN)
INTEREST_NAMES = [c.replace("interest_", "") for c in INTEREST_COLS]

app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="")


def apply_dashboard_filters(df: pd.DataFrame, args: Any) -> pd.DataFrame:
    """Apply gender, age_group, country, location, interest, and search query filters."""
    filtered = df

    gender = args.get("gender", "all")
    age_group = args.get("age_group", "all")
    country = args.get("country", "all")
    location = args.get("location", "").strip()
    interest = args.get("interest", "all")
    search = args.get("search", "").strip().lower()

    if gender and gender != "all":
        filtered = filtered[filtered["user_gender"] == gender]
    if age_group and age_group != "all":
        filtered = filtered[filtered["age_group"] == age_group]
    if country and country != "all":
        filtered = filtered[filtered["country"] == country]
    if location and location.lower() != "all":
        filtered = filtered[filtered["location"].str.lower().str.contains(location.lower(), regex=False)]
    if interest and interest != "all":
        col = f"interest_{interest.lower()}"
        if col in filtered.columns:
            filtered = filtered[filtered[col] == 1]
    if search:
        mask = (
            filtered["user_id"].str.lower().str.contains(search, regex=False)
            | filtered["record_id"].str.lower().str.contains(search, regex=False)
            | filtered["country"].str.lower().str.contains(search, regex=False)
            | filtered["location"].str.lower().str.contains(search, regex=False)
            | filtered["interests"].str.lower().str.contains(search, regex=False)
            | filtered["customer_segment"].str.lower().str.contains(search, regex=False)
        )
        filtered = filtered[mask]

    return filtered


@app.route("/")
def serve_index() -> Response:
    """Serve the frontend dashboard entry page."""
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/api/filters")
def api_filters() -> Response:
    """Return available filter options calculated from the cleaned dataset."""
    top_locations = DF_CLEAN["location"].value_counts().head(200).index.tolist()
    return jsonify(
        {
            "genders": ["Male", "Female", "Other"],
            "age_groups": AGE_GROUP_ORDER,
            "countries": sorted(DF_CLEAN["country"].unique().tolist()),
            "top_locations": top_locations,
            "total_locations": int(DF_CLEAN["location"].nunique()),
            "interests": INTEREST_NAMES,
        }
    )


@app.route("/api/dashboard")
def api_dashboard() -> Response:
    """Compute and return KPI cards, 7 chart datasets, segments, and matching records."""
    sub = apply_dashboard_filters(DF_CLEAN, request.args)
    n = int(len(sub))

    if n == 0:
        return jsonify(
            {
                "dataset_info": {
                    "source": "cleaned_social_media_advertisement.csv",
                    "total_base_rows": int(len(DF_CLEAN)),
                    "filtered_rows": 0,
                },
                "kpis": {
                    "total_users": 0,
                    "male_users": 0,
                    "female_users": 0,
                    "other_users": 0,
                    "average_age": 0.0,
                    "num_countries": 0,
                    "num_unique_interests": 0,
                },
                "charts": {
                    "gender_distribution": [],
                    "age_group_distribution": [],
                    "country_distribution": [],
                    "top_interests": [],
                    "gender_vs_age_group": [],
                    "interest_distribution": [],
                    "country_geo": [],
                },
                "segments": [],
                "records": [],
            }
        )

    gender_counts = sub["user_gender"].value_counts()
    male_users = int(gender_counts.get("Male", 0))
    female_users = int(gender_counts.get("Female", 0))
    other_users = int(gender_counts.get("Other", 0))

    interest_totals = {name: int(sub[f"interest_{name}"].sum()) for name in INTEREST_NAMES}
    active_interest_count = sum(1 for v in interest_totals.values() if v > 0)

    kpis = {
        "total_users": n,
        "male_users": male_users,
        "female_users": female_users,
        "other_users": other_users,
        "average_age": round(float(sub["user_age"].mean()), 2),
        "num_countries": int(sub["country"].nunique()),
        "num_unique_interests": int(active_interest_count),
    }

    # Chart 1: Gender Distribution (Pie)
    gender_dist = [
        {"label": g, "count": int(gender_counts.get(g, 0)), "pct": round(int(gender_counts.get(g, 0)) / n * 100, 1)}
        for g in ["Male", "Female", "Other"]
        if int(gender_counts.get(g, 0)) > 0
    ]

    # Chart 2 & 5: Age Group Distribution (Bar) & Gender vs Age Group (Stacked Bar)
    ag_ct = pd.crosstab(sub["age_group"], sub["user_gender"]).reindex(AGE_GROUP_ORDER, fill_value=0)
    age_group_dist = []
    gender_vs_age = []
    for ag in AGE_GROUP_ORDER:
        m = int(ag_ct.loc[ag].get("Male", 0))
        f = int(ag_ct.loc[ag].get("Female", 0))
        o = int(ag_ct.loc[ag].get("Other", 0))
        tot = m + f + o
        age_group_dist.append({"age_group": ag, "count": tot, "pct": round(tot / n * 100, 1)})
        gender_vs_age.append({"age_group": ag, "Male": m, "Female": f, "Other": o})

    # Chart 3 & 7: Country-wise Distribution (Bar & Geo Map)
    c_counts = sub["country"].value_counts()
    country_dist = [
        {"country": str(c), "count": int(cnt), "pct": round(int(cnt) / n * 100, 1)}
        for c, cnt in c_counts.items()
    ]
    country_geo = []
    for item in country_dist:
        meta = COUNTRY_COORDS.get(item["country"], {"iso": "--", "lat": 0.0, "lon": 0.0})
        country_geo.append({**item, **meta})

    # Chart 4 & 6: Top Interests (Horizontal Bar) & Customer Interest Distribution (Doughnut)
    sorted_interests = sorted(
        [
            {
                "interest": name.title(),
                "raw": name,
                "count": cnt,
                "pct": round(cnt / n * 100, 1),
            }
            for name, cnt in interest_totals.items()
            if cnt > 0
        ],
        key=lambda x: x["count"],
        reverse=True,
    )

    # Segments
    seg_counts = sub["customer_segment"].value_counts()
    segments = [
        {"segment": str(seg), "count": int(cnt), "pct": round(int(cnt) / n * 100, 1)}
        for seg, cnt in seg_counts.items()
    ]

    # Records preview (up to 30 rows for Search/Explorer table)
    preview_cols = [
        "record_id",
        "user_id",
        "user_gender",
        "user_age",
        "age_group",
        "country",
        "location",
        "interests",
        "customer_segment",
    ]
    records = sub[preview_cols].head(30).to_dict(orient="records")

    return jsonify(
        {
            "dataset_info": {
                "source": "cleaned_social_media_advertisement.csv",
                "total_base_rows": int(len(DF_CLEAN)),
                "filtered_rows": n,
            },
            "kpis": kpis,
            "charts": {
                "gender_distribution": gender_dist,
                "age_group_distribution": age_group_dist,
                "country_distribution": country_dist,
                "top_interests": sorted_interests,
                "gender_vs_age_group": gender_vs_age,
                "interest_distribution": sorted_interests,
                "country_geo": country_geo,
            },
            "segments": segments,
            "records": records,
        }
    )


@app.route("/api/export")
def api_export() -> Response:
    """Download the currently filtered subset of cleaned_social_media_advertisement.csv."""
    sub = apply_dashboard_filters(DF_CLEAN, request.args)
    buf = io.StringIO()
    sub.to_csv(buf, index=False)
    return Response(
        buf.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=filtered_social_media_advertisement.csv"},
    )


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
