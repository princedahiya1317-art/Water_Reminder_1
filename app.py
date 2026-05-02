from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import ibm_db_sa
from cloudant.client import Cloudant
from cloudant.error import CloudantException
import json
import os
from datetime import datetime, date
import uuid

app = Flask(__name__)
CORS(app)

# ─── IBM Cloudant Configuration ───────────────────────────────────────────────
# Replace these with your actual IBM Cloudant credentials
CLOUDANT_URL      = os.environ.get("CLOUDANT_URL", "https://your-account.cloudantnosqldb.appdomain.cloud")
CLOUDANT_API_KEY  = os.environ.get("CLOUDANT_API_KEY", "your-api-key-here")
CLOUDANT_DB_NAME  = "water_reminder_db"

client = None
db     = None

def connect_cloudant():
    """Connect to IBM Cloudant and ensure database exists."""
    global client, db
    try:
        client = Cloudant.iam(
            account_name=CLOUDANT_URL.split("//")[1].split(".")[0],
            api_key=CLOUDANT_API_KEY,
            url=CLOUDANT_URL,
            connect=True
        )
        if CLOUDANT_DB_NAME not in client.all_dbs():
            db = client.create_database(CLOUDANT_DB_NAME)
            print(f"[Cloudant] Created database: {CLOUDANT_DB_NAME}")
        else:
            db = client[CLOUDANT_DB_NAME]
            print(f"[Cloudant] Connected to: {CLOUDANT_DB_NAME}")
    except Exception as e:
        print(f"[Cloudant] Connection error: {e}")
        db = None

# ─── Routes ───────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/log", methods=["POST"])
def log_water():
    """Log a water intake entry to IBM Cloudant."""
    data = request.get_json()
    amount_ml = data.get("amount_ml", 250)
    timestamp = datetime.utcnow().isoformat()
    today     = date.today().isoformat()

    doc = {
        "_id":       str(uuid.uuid4()),
        "type":      "water_log",
        "amount_ml": amount_ml,
        "timestamp": timestamp,
        "date":      today,
    }

    if db is not None:
        try:
            db.create_document(doc)
            print(f"[Cloudant] Logged {amount_ml}ml at {timestamp}")
        except CloudantException as e:
            print(f"[Cloudant] Save error: {e}")
            return jsonify({"success": False, "error": str(e)}), 500
    else:
        print(f"[LOCAL] (No Cloudant) Would log: {doc}")

    return jsonify({"success": True, "entry": doc})

@app.route("/api/stats", methods=["GET"])
def get_stats():
    """Get today's water intake stats from IBM Cloudant."""
    today = date.today().isoformat()

    if db is None:
        return jsonify({"date": today, "total_ml": 0, "entries": [], "cloudant": False})

    try:
        entries = [
            doc for doc in db
            if doc.get("type") == "water_log" and doc.get("date") == today
        ]
        total_ml = sum(e.get("amount_ml", 0) for e in entries)
        return jsonify({
            "date":      today,
            "total_ml":  total_ml,
            "entries":   entries,
            "cloudant":  True
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/history", methods=["GET"])
def get_history():
    """Get last 7 days of water history."""
    if db is None:
        return jsonify({"history": [], "cloudant": False})

    try:
        all_logs = [doc for doc in db if doc.get("type") == "water_log"]
        by_date  = {}
        for log in all_logs:
            d = log.get("date", "unknown")
            by_date[d] = by_date.get(d, 0) + log.get("amount_ml", 0)

        history = sorted(
            [{"date": k, "total_ml": v} for k, v in by_date.items()],
            key=lambda x: x["date"],
            reverse=True
        )[:7]

        return jsonify({"history": history, "cloudant": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ─── Start ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    connect_cloudant()
    app.run(debug=True, port=5000)
