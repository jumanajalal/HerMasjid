from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import sqlite3

app = Flask(__name__)
CORS(app)

GOOGLE_API_KEY = "YOUR_GOOGLE_API_KEY"

# ----------------------------
# Database Setup
# ----------------------------

def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS mosques (
            place_id TEXT PRIMARY KEY,
            women_allowed TEXT,
            last_verified TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

# ----------------------------
# Fetch Nearby Mosques
# ----------------------------

@app.route("/nearby", methods=["POST"])
def nearby_mosques():
    data = request.json
    lat = data["lat"]
    lng = data["lng"]

    url = f"https://maps.googleapis.com/maps/api/place/nearbysearch/json"
    params = {
        "location": f"{lat},{lng}",
        "radius": 5000,
        "keyword": "mosque",
        "key": GOOGLE_API_KEY
    }

    response = requests.get(url, params=params)
    results = response.json()["results"]

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    mosque_list = []

    for place in results:
        place_id = place["place_id"]
        name = place["name"]
        address = place.get("vicinity", "")
        location = place["geometry"]["location"]

        c.execute("SELECT women_allowed FROM mosques WHERE place_id = ?", (place_id,))
        row = c.fetchone()

        women_allowed = row[0] if row else "Not Verified"

        mosque_list.append({
            "name": name,
            "address": address,
            "lat": location["lat"],
            "lng": location["lng"],
            "place_id": place_id,
            "women_allowed": women_allowed
        })

    conn.close()
    return jsonify(mosque_list)


# ----------------------------
# Update Women Access Info
# ----------------------------

@app.route("/update", methods=["POST"])
def update_mosque():
    data = request.json
    place_id = data["place_id"]
    women_allowed = data["women_allowed"]

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
        INSERT OR REPLACE INTO mosques (place_id, women_allowed, last_verified)
        VALUES (?, ?, datetime('now'))
    """, (place_id, women_allowed))

    conn.commit()
    conn.close()

    return jsonify({"message": "Updated successfully"})


if __name__ == "__main__":
    app.run(port=5000, debug=True)
