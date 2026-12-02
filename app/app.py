from __future__ import annotations

import os
import socket

from flask import Flask, jsonify, render_template, request

from app.analytics import DATA_PATH, filtered_data, load_data, summarize

app = Flask(__name__)
DATA = load_data()
POD_NAME = os.getenv("POD_NAME", socket.gethostname())
NODE_NAME = os.getenv("NODE_NAME", "local")


def current_data():
    return filtered_data(DATA, request.args.get("country"), request.args.get("category"),
                         request.args.get("role"))


@app.get("/health")
def health():
    return jsonify(status="ok", rows=len(DATA), pod=POD_NAME, node=NODE_NAME), 200


@app.get("/api/stats")
def stats():
    result = summarize(current_data())
    result.update(pod=POD_NAME, node=NODE_NAME)
    return jsonify(result)


@app.get("/api/jobs")
def jobs():
    frame = current_data()
    try:
        page = max(1, int(request.args.get("page", "1")))
        per_page = min(100, max(1, int(request.args.get("per_page", "20"))))
    except ValueError:
        return jsonify(error="page and per_page must be integers"), 400
    start = (page - 1) * per_page
    columns = ["job_id", "job_title", "job_category", "experience_level", "annual_salary_usd",
               "country", "remote_work", "demand_score", "is_llm_role"]
    rows = frame[columns].iloc[start:start + per_page].where(frame[columns].iloc[start:start + per_page].notna(), None)
    return jsonify(page=page, per_page=per_page, total=int(len(frame)),
                   jobs=rows.to_dict(orient="records"), pod=POD_NAME, node=NODE_NAME)


@app.get("/")
def index():
    return render_template("index.html", title=os.getenv("APP_TITLE", "AI Jobs Market"),
                           countries=sorted(DATA["country"].dropna().unique().tolist()),
                           categories=sorted(DATA["job_category"].dropna().unique().tolist()),
                           row_count=len(DATA), data_file=DATA_PATH.name)
