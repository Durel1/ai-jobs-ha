from __future__ import annotations

import os
from pathlib import Path

import pandas as pd


DATA_PATH = Path(os.getenv("DATA_PATH", "/app/data/ai_jobs_market_2025_2026.csv"))
REQUIRED_COLUMNS = {
    "job_id", "job_title", "job_category", "experience_level", "years_of_experience",
    "annual_salary_usd", "salary_min_usd", "salary_max_usd", "city", "country",
    "remote_work", "company_size", "industry", "required_skills", "ai_salary_premium_pct",
    "demand_score", "demand_growth_yoy_pct", "benefits_score_10", "posting_year",
    "posting_month", "is_senior", "is_remote_friendly", "is_llm_role", "salary_tier",
}


def load_data(path: Path = DATA_PATH) -> pd.DataFrame:
    if not path.is_file():
        raise FileNotFoundError(f"CSV not found: {path}")
    frame = pd.read_csv(path)
    missing_columns = REQUIRED_COLUMNS - set(frame.columns)
    if missing_columns:
        raise ValueError(f"CSV is missing columns: {', '.join(sorted(missing_columns))}")
    for column in ("annual_salary_usd", "salary_min_usd", "salary_max_usd", "demand_score",
                   "demand_growth_yoy_pct", "benefits_score_10", "ai_salary_premium_pct"):
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    return frame


def filtered_data(frame: pd.DataFrame, country: str | None = None,
                  category: str | None = None, role: str | None = None) -> pd.DataFrame:
    result = frame
    if country:
        result = result[result["country"] == country]
    if category:
        result = result[result["job_category"] == category]
    if role == "llm":
        result = result[result["is_llm_role"] == 1]
    elif role == "non-llm":
        result = result[result["is_llm_role"] == 0]
    return result


def summarize(frame: pd.DataFrame) -> dict:
    if frame.empty:
        return {"jobs": 0, "avg_salary": None, "median_salary": None,
                "avg_demand": None, "remote_pct": None, "llm_pct": None,
                "categories": [], "countries": [], "skills": [], "salary_by_role": []}

    skills: dict[str, int] = {}
    for cell in frame["required_skills"].dropna():
        for skill in str(cell).split("|"):
            name = skill.strip()
            if name:
                skills[name] = skills.get(name, 0) + 1

    def grouped(column: str, limit: int = 10) -> list[dict]:
        grouped_frame = (frame.groupby(column, dropna=False).size()
                         .sort_values(ascending=False).head(limit))
        return [{"name": str(name), "count": int(count)} for name, count in grouped_frame.items()]

    roles = frame.assign(role=frame["is_llm_role"].map({1: "LLM", 0: "Autres rôles"}))
    salary_by_role = (roles.groupby("role")["annual_salary_usd"].mean().dropna())
    return {
        "jobs": int(len(frame)),
        "avg_salary": round(float(frame["annual_salary_usd"].mean()), 2),
        "median_salary": round(float(frame["annual_salary_usd"].median()), 2),
        "avg_demand": round(float(frame["demand_score"].mean()), 2),
        "remote_pct": round(float(frame["is_remote_friendly"].mean() * 100), 2),
        "llm_pct": round(float(frame["is_llm_role"].mean() * 100), 2),
        "categories": grouped("job_category", 8),
        "countries": grouped("country", 8),
        "skills": [{"name": name, "count": count} for name, count in
                   sorted(skills.items(), key=lambda item: (-item[1], item[0]))[:10]],
        "salary_by_role": [{"name": str(name), "value": round(float(value), 2)}
                           for name, value in salary_by_role.items()],
    }
