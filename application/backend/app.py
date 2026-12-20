
import os
import time
import psycopg2

from flask import Flask, jsonify

app = Flask(__name__)

def get_db_connection():
    return psycopg2.connect(
        host=os.environ["DB_HOST"],
        database=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        port=os.getenv("DB_PORT", "5432"),
        connect_timeout=5
    )

def initialize_database():
    for attempt in range(10):
        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS app_status (
                    id SERIAL PRIMARY KEY,
                    message VARCHAR(200)
                )
            """)

            cursor.execute("""
                INSERT INTO app_status (message)
                SELECT 'Application connected to RDS'
                WHERE NOT EXISTS (SELECT 1 FROM app_status)
            """)

            conn.commit()
            cursor.close()
            conn.close()
            print("Database initialized")
            return

        except Exception as error:
            print(f"Database connection attempt {attempt + 1}: {error}")
            time.sleep(5)

    raise Exception("Unable to connect to RDS")

@app.route("/api/health")
def health():
    return jsonify({"status": "healthy"})

@app.route("/api/messages")
def messages():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT message FROM app_status LIMIT 1")
        result = cursor.fetchone()

        cursor.close()
        conn.close()

        return jsonify({
            "message": "Hello from Flask Backend",
            "database": result[0] if result else "No database record"
        })

    except Exception as error:
        print(error)
        return jsonify({"error": "Database connection failed"}), 500

if __name__ == "__main__":
    initialize_database()
    app.run(host="0.0.0.0", port=5000)