import os
from flask import Flask, request, jsonify, send_from_directory
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

app = Flask(__name__, static_folder="static")

# ── MongoDB connection ──────────────────────────────
MONGO_URI = os.getenv("MONGODB_URI")
DB_NAME   = os.getenv("DB_NAME", "formdata")
COLLECTION = os.getenv("COLLECTION", "submissions")

client     = MongoClient(MONGO_URI)
db         = client[DB_NAME]
collection = db[COLLECTION]


# ── Serve static HTML pages ─────────────────────────
@app.route("/")
def index():
    return send_from_directory("static", "index.html")

@app.route("/success")
def success():
    return send_from_directory("static", "success.html")


# ── API: submit form data ───────────────────────────
@app.route("/api/submit", methods=["POST"])
def submit():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data received."}), 400

        # Basic validation
        required = ["name", "email", "message"]
        missing  = [f for f in required if not data.get(f, "").strip()]
        if missing:
            return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

        # Insert document
        doc = {
            "name":       data["name"].strip(),
            "email":      data["email"].strip(),
            "message":    data["message"].strip(),
            "submitted_at": datetime.utcnow().isoformat()
        }
        result = collection.insert_one(doc)

        return jsonify({"success": True, "id": str(result.inserted_id)}), 201

    except PyMongoError as e:
        return jsonify({"error": f"Database error: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"error": f"Server error: {str(e)}"}), 500


if __name__ == "__main__":
    app.run(debug=True)