"""Flask web application and analytics API for Social Media Advertisement Analytics."""

import io
import json
from typing import Any

import numpy as np
import pandas as pd
from flask import Flask, Response, jsonify, render_template, request, send_from_directory

from src.config import AGE_GROUP_ORDER, FIGURES_DIR, PROCESSED_DIR, get_interest_columns

app = Flask(__name__)

# Load processed analytical artifacts at startup
SEGMENTED_PATH = PROCESSED_DIR / "users_segmented.csv"
AUDIT_PATH = PROCESSED_DIR / "data_audit_report.json"
EDA_PATH = PROCESSED_DIR / "eda_summary.json"
SEG_PROFILES_PATH = PROCESSED_DIR / "segment_profiles.json"


def _load_data() -> tuple[pd.DataFrame, dict[str, Any], dict[str, Any], dict[str, Any]]:
    df = pd.read_csv(SEGMENTED_PATH, dtype={"user_id": str, "record_id": str})
    df["age_group"] = pd.Categorical(df["age_group"], categories=AGE_GROUP_ORDER, ordered=True)
    df["is_minor"] = df["is_minor"].astype(bool)
    df["is_duplicate_user_id"] = df["is_duplicate_user_id"].astype(bool)

    audit = json.loads(AUDIT_PATH.read_text(encoding="utf-8"))
    eda = json.loads(EDA_PATH.read_text(encoding="utf-8"))
    seg_profiles = json.loads(SEG_PROFILES_PATH.read_text(encoding="utf-8"))
    return df, audit, eda, seg_profiles


DF_MASTER, AUDIT_DATA, EDA_DATA, SEG_PROFILES = _load_data()
INTEREST_COLS = get_interest_columns(DF_MASTER)
INTEREST_NAMES = [c.replace("interest_", "") for c in INTEREST_COLS]


def _apply_filters(df: pd.DataFrame, args: Any) -> pd.DataFrame:
    filtered = df
    country = args.get("country", "all")
    gender = args.get("gender", "all")
    age_group = args.get("age_group", "all")
    interest = args.get("interest", "all")
    segment = args.get("segment", "all")
    exclude_minors = args.get("exclude_minors", "false").lower() == "true"

    if country and country != "all":
        filtered = filtered[filtered["country"] == country]
    if gender and gender != "all":
        filtered = filtered[filtered["user_gender"] == gender]
    if age_group and age_group != "all":
        filtered = filtered[filtered["age_group"] == age_group]
    if interest and interest != "all":
        col = f"interest_{interest.lower()}"
        if col in filtered.columns:
            filtered = filtered[filtered[col] == 1]
    if segment and segment != "all":
        filtered = filtered[filtered["segment_name"] == segment]
    if exclude_minors:
        filtered = filtered[~filtered["is_minor"]]

    return filtered


def _top_cooccurrences(sub: pd.DataFrame, top_n: int = 8) -> list[dict[str, Any]]:
    if len(sub) == 0:
        return []
    mat = sub[INTEREST_COLS].to_numpy(dtype=int)
    cooc = mat.T @ mat
    pairs = []
    for i in range(len(INTEREST_NAMES)):
        for j in range(i + 1, len(INTEREST_NAMES)):
            cnt = int(cooc[i, j])
            if cnt > 0:
                pairs.append(
                    {
                        "pair": f"{INTEREST_NAMES[i].title()} + {INTEREST_NAMES[j].title()}",
                        "count": cnt,
                        "pct": round(cnt / len(sub) * 100, 1),
                    }
                )
    pairs.sort(key=lambda x: x["count"], reverse=True)
    return pairs[:top_n]


@app.route("/")
def index() -> str:
    """Render the interactive analytics dashboard."""
    return render_template("index.html")


@app.route("/figures/<path:filename>")
def serve_figure(filename: str) -> Response:
    """Serve static Matplotlib/Seaborn figures from reports/figures/."""
    return send_from_directory(FIGURES_DIR, filename)


@app.route("/api/filters")
def get_filters() -> Response:
    """Return available filter values for dashboard dropdowns."""
    return jsonify(
        {
            "countries": sorted(DF_MASTER["country"].unique().tolist()),
            "genders": ["Male", "Female", "Other"],
            "age_groups": AGE_GROUP_ORDER,
            "interests": INTEREST_NAMES,
            "segments": [s["segment_name"] for s in SEG_PROFILES["segments"]],
        }
    )


@app.route("/api/dashboard")
def get_dashboard() -> Response:
    """Return filtered KPIs, demographic, geographic, interest, and segment analytics."""
    sub = _apply_filters(DF_MASTER, request.args)
    n = len(sub)
    total_base = len(DF_MASTER)

    if n == 0:
        return jsonify(
            {
                "kpis": {
                    "total_users": 0,
                    "share_of_base_pct": 0.0,
                    "unique_user_ids": 0,
                    "avg_age": 0.0,
                    "median_age": 0.0,
                    "minor_count": 0,
                    "minor_pct": 0.0,
                    "top_country": "N/A",
                    "top_age_group": "N/A",
                    "top_interest": "N/A",
                    "avg_interests_per_user": 0.0,
                },
                "demographics": {"age_groups": [], "genders": []},
                "geography": {"countries": [], "macro_regions": []},
                "interests": {"frequencies": [], "interest_count_dist": [], "top_cooccurrences": []},
                "segments": [],
                "segment_meta": SEG_PROFILES,
                "audit": AUDIT_DATA,
            }
        )

    # KPIs
    int_totals = {name: int(sub[f"interest_{name}"].sum()) for name in INTEREST_NAMES}
    top_interest = max(int_totals.items(), key=lambda x: x[1])[0].title()
    top_country = str(sub["country"].value_counts().idxmax())
    top_age_group = str(sub["age_group"].value_counts().idxmax())

    kpis = {
        "total_users": int(n),
        "share_of_base_pct": round(n / total_base * 100, 1),
        "unique_user_ids": int(sub["user_id"].nunique()),
        "avg_age": round(float(sub["user_age"].mean()), 1),
        "median_age": round(float(sub["user_age"].median()), 1),
        "minor_count": int(sub["is_minor"].sum()),
        "minor_pct": round(float(sub["is_minor"].mean() * 100), 1),
        "top_country": top_country,
        "top_age_group": top_age_group,
        "top_interest": top_interest,
        "avg_interests_per_user": round(float(sub["interest_count"].mean()), 2),
    }

    # Demographics
    ag_ct = pd.crosstab(sub["age_group"], sub["user_gender"]).reindex(AGE_GROUP_ORDER, fill_value=0)
    age_groups_data = []
    for ag in AGE_GROUP_ORDER:
        row = ag_ct.loc[ag] if ag in ag_ct.index else pd.Series(dtype=int)
        male = int(row.get("Male", 0))
        female = int(row.get("Female", 0))
        other = int(row.get("Other", 0))
        age_groups_data.append(
            {
                "age_group": ag,
                "total": male + female + other,
                "Male": male,
                "Female": female,
                "Other": other,
            }
        )

    g_counts = sub["user_gender"].value_counts()
    genders_data = [
        {
            "gender": g,
            "count": int(g_counts.get(g, 0)),
            "pct": round(float(g_counts.get(g, 0)) / n * 100, 1),
        }
        for g in ["Male", "Female", "Other"]
    ]

    # Geography
    c_grp = (
        sub.groupby("country", observed=True)
        .agg(
            count=("record_id", "count"),
            avg_age=("user_age", "mean"),
            minor_pct=("is_minor", "mean"),
            macro_region=("macro_region", "first"),
        )
        .sort_values("count", ascending=False)
    )
    countries_data = [
        {
            "country": str(idx),
            "count": int(r["count"]),
            "pct": round(int(r["count"]) / n * 100, 1),
            "avg_age": round(float(r["avg_age"]), 1),
            "minor_pct": round(float(r["minor_pct"]) * 100, 1),
            "macro_region": str(r["macro_region"]),
        }
        for idx, r in c_grp.iterrows()
    ]

    reg_counts = sub["macro_region"].value_counts()
    macro_regions_data = [
        {"region": str(k), "count": int(v), "pct": round(int(v) / n * 100, 1)}
        for k, v in reg_counts.items()
    ]

    # Interests
    freq_list = sorted(
        [
            {
                "interest": name.title(),
                "raw": name,
                "count": cnt,
                "pct": round(cnt / n * 100, 1),
            }
            for name, cnt in int_totals.items()
        ],
        key=lambda x: x["count"],
        reverse=True,
    )

    ic_counts = sub["interest_count"].value_counts().sort_index()
    ic_dist = [
        {"interest_count": int(k), "users": int(v), "pct": round(int(v) / n * 100, 1)}
        for k, v in ic_counts.items()
    ]

    # Segments within filtered view
    seg_counts = sub["segment_name"].value_counts()
    segments_data = []
    for prof in SEG_PROFILES["segments"]:
        sname = prof["segment_name"]
        scnt = int(seg_counts.get(sname, 0))
        segments_data.append(
            {
                "segment_id": prof["segment_id"],
                "segment_name": sname,
                "filtered_count": scnt,
                "filtered_pct": round(scnt / n * 100, 1),
                "global_size": prof["size"],
                "global_share_pct": prof["share_pct"],
                "mean_age": prof["mean_age"],
                "dominant_age_group": prof["dominant_age_group"],
                "minor_pct": prof["minor_pct"],
                "top_interests": prof["top_interests"],
                "top_countries": prof["top_countries"],
                "summary": prof["summary"],
                "playbook": prof["playbook"],
            }
        )

    return jsonify(
        {
            "kpis": kpis,
            "demographics": {"age_groups": age_groups_data, "genders": genders_data},
            "geography": {"countries": countries_data, "macro_regions": macro_regions_data},
            "interests": {
                "frequencies": freq_list,
                "interest_count_dist": ic_dist,
                "top_cooccurrences": _top_cooccurrences(sub),
            },
            "segments": segments_data,
            "segment_meta": {
                "selected_k": SEG_PROFILES["selected_k"],
                "evaluation": SEG_PROFILES["evaluation"],
                "pca_variance_explained_pct": SEG_PROFILES["pca_variance_explained_pct"],
            },
            "audit": AUDIT_DATA,
        }
    )


@app.route("/api/audience-builder", methods=["POST"])
def audience_builder() -> Response:
    """Estimate reachable audience size and profile for custom multi-criteria targeting."""
    payload = request.get_json(silent=True) or {}
    countries = payload.get("countries", [])
    genders = payload.get("genders", [])
    age_groups = payload.get("age_groups", [])
    interests = [i.lower() for i in payload.get("interests", [])]
    interest_mode = payload.get("interest_mode", "any")
    exclude_minors = bool(payload.get("exclude_minors", True))

    sub = DF_MASTER
    if countries:
        sub = sub[sub["country"].isin(countries)]
    if genders:
        sub = sub[sub["user_gender"].isin(genders)]
    if age_groups:
        sub = sub[sub["age_group"].isin(age_groups)]
    if exclude_minors:
        sub = sub[~sub["is_minor"]]
    if interests:
        cols = [f"interest_{i}" for i in interests if f"interest_{i}" in sub.columns]
        if cols:
            if interest_mode == "all":
                sub = sub[sub[cols].sum(axis=1) == len(cols)]
            else:
                sub = sub[sub[cols].sum(axis=1) >= 1]

    n = len(sub)
    if n == 0:
        return jsonify(
            {
                "reachable_users": 0,
                "share_of_total_pct": 0.0,
                "avg_age": 0.0,
                "top_segments": [],
                "top_interests": [],
                "top_countries": [],
                "recommendation": "No users match this exact combination. Broaden interest mode to ANY or add more markets.",
            }
        )

    top_segments = [
        {"segment_name": str(k), "count": int(v), "pct": round(int(v) / n * 100, 1)}
        for k, v in sub["segment_name"].value_counts().head(3).items()
    ]
    top_countries = [
        {"country": str(k), "count": int(v), "pct": round(int(v) / n * 100, 1)}
        for k, v in sub["country"].value_counts().head(5).items()
    ]
    int_rates = sorted(
        [
            {"interest": name.title(), "count": int(sub[f"interest_{name}"].sum()),
             "pct": round(float(sub[f"interest_{name}"].mean() * 100), 1)}
            for name in INTEREST_NAMES
        ],
        key=lambda x: x["count"],
        reverse=True,
    )[:5]

    if n < 100:
        rec = "Niche micro-audience (<100 users). Ideal for high-precision retargeting or lookalike seed expansion."
    elif n < 1000:
        rec = "Focused mid-size audience. Strong fit for A/B creative testing across top 2 segments."
    else:
        rec = "High-scale addressable pool. Split ad sets by top country and primary segment persona for optimal CPC."

    return jsonify(
        {
            "reachable_users": int(n),
            "share_of_total_pct": round(n / len(DF_MASTER) * 100, 2),
            "avg_age": round(float(sub["user_age"].mean()), 1),
            "top_segments": top_segments,
            "top_interests": int_rates,
            "top_countries": top_countries,
            "recommendation": rec,
        }
    )


@app.route("/api/export")
def export_csv() -> Response:
    """Export filtered audience records as CSV."""
    sub = _apply_filters(DF_MASTER, request.args)
    export_cols = [
        "record_id",
        "user_id",
        "user_gender",
        "user_age",
        "age_group",
        "country",
        "macro_region",
        "location",
        "interests_normalized",
        "interest_count",
        "is_minor",
        "is_duplicate_user_id",
        "segment_name",
    ]
    buf = io.StringIO()
    sub[export_cols].to_csv(buf, index=False)
    return Response(
        buf.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=filtered_target_audience.csv"},
    )


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
