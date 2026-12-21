
from flask import Flask, jsonify
import os
import psycopg2

app = Flask(__name__)

@app.route("/")
def home():
    return jsonify({
        "message": "Three Tier Application Backend Running"
    })

@app.route("/health")
def health():
    return jsonify({"status": "healthy"}), 200

@app.route("/api/messages")
def messages():
    return jsonify({
        "message": "Backend connected successfully",
        "status": "success"
    }), 200

@app.route("/db-health")
def db_health():
    try:
        conn = psycopg2.connect(
            host=os.environ["DB_HOST"],
            database=os.environ["DB_NAME"],
            user=os.environ["DB_USER"],
            password=os.environ["DB_PASSWORD"],
            port=5432,
            sslmode="require"
        )
        conn.close()
        return jsonify({"database": "connected"}), 200
    except Exception as e:
        return jsonify({
            "database": "failed",
            "error": str(e)
        }), 500