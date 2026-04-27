from flask import Flask, render_template, jsonify
import pandas as pd
import json
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from main import run_full_scan

app = Flask(__name__)

# Cache scan results so we don't re-scan on every page refresh
_scan_cache = None


def get_scan_results():
    global _scan_cache
    if _scan_cache is None:
        _scan_cache = run_full_scan()
    return _scan_cache


@app.route('/')
def index():
    results = get_scan_results()
    summary = results["summary"]
    return render_template('index.html', summary=summary)


@app.route('/api/endpoints')
def endpoints_api():
    """Returns all endpoint data as JSON for the frontend charts"""
    results = get_scan_results()
    df = results["data"]

    # Convert to dict, handle NaT timestamps
    records = []
    for _, row in df.iterrows():
        record = row.to_dict()
        if pd.isna(record.get("last_called")):
            record["last_called"] = "Never"
        else:
            record["last_called"] = str(record["last_called"])
        records.append(record)

    return jsonify(records)


@app.route('/api/summary')
def summary_api():
    results = get_scan_results()
    summary = results["summary"]
    # Convert int64 to regular Python int
    clean = {k: int(v) if hasattr(v, 'item') else v for k, v in summary.items()}
    return jsonify(clean)


@app.route('/api/export')
def export_csv():
    """One-click export the graveyard as CSV"""
    from flask import Response
    results = get_scan_results()
    df = results["data"]
    csv_data = df.to_csv(index=False)
    return Response(
        csv_data,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=api_graveyard_report.csv"}
    )


if __name__ == '__main__':
    app.run(debug=True, port=5000)