import os
import sqlite3
import joblib

from flask import Flask, render_template, request
from datetime import datetime

app = Flask(__name__)

DB = "database/wifi_security.db"
MODEL = "model/wifi_model.pkl"

os.makedirs("database", exist_ok=True)

# Load trained model
if not os.path.exists(MODEL):
    raise FileNotFoundError(
        "Run train_model.py first to generate the model."
    )

model = joblib.load(MODEL)


# Database creation
def create_database():

    conn = sqlite3.connect(DB)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS wifi_records (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            network_name TEXT,

            encryption TEXT,

            risk_level TEXT,

            risk_score INTEGER,

            date TEXT

        )
    """)

    conn.commit()
    conn.close()


create_database()


# Risk analysis
def analyze_wifi(data):

    encryption = data["encryption"]

    encryption_values = {
        "Open": 0,
        "WEP": 1,
        "WPA2": 2,
        "WPA3": 3
    }

    features = [[
        encryption_values[encryption],
        int(data["password"]),
        int(data["https"]),
        int(data["firewall"]),
        int(data["isolation"]),
        int(data["auto_connect"])
    ]]

    prediction = model.predict(features)[0]

    # Indicator score for explaining the result
    score = {
        0: 40,
        1: 35,
        2: 12,
        3: 2
    }[features[0][0]]

    score += 0 if features[0][1] else 20
    score += 0 if features[0][2] else 10
    score += 0 if features[0][3] else 12
    score += 0 if features[0][4] else 8
    score += 0 if features[0][5] else 8

    score = min(score, 100)

    return prediction, score


# Home page
@app.route("/")
def home():

    return render_template("index.html")


# Wi-Fi risk detection
@app.route("/analyze", methods=["POST"])
def analyze():

    network = request.form["network_name"].strip()

    encryption = request.form["encryption"]

    if not network or len(network) > 80:
        return "Enter a valid network name.", 400

    if encryption not in ["Open", "WEP", "WPA2", "WPA3"]:
        return "Invalid encryption type.", 400

    data = {
        "encryption": encryption,
        "password": request.form["password"] == "yes",
        "https": request.form["https"] == "yes",
        "firewall": request.form["firewall"] == "yes",
        "isolation": request.form["isolation"] == "yes",
        "auto_connect": request.form["auto_connect"] == "yes"
    }

    risk, score = analyze_wifi(data)

    recommendations = []

    if encryption in ["Open", "WEP"]:
        recommendations.append(
            "Prefer WPA2 or WPA3 encrypted Wi-Fi."
        )

    if not data["password"]:
        recommendations.append(
            "Avoid networks without password protection."
        )

    if not data["https"]:
        recommendations.append(
            "Verify HTTPS before entering login information."
        )

    if not data["firewall"]:
        recommendations.append(
            "Check that router firewall protection is enabled."
        )

    if not data["isolation"]:
        recommendations.append(
            "Enable client isolation to restrict communication "
            "between connected devices."
        )

    if not data["auto_connect"]:
        recommendations.append(
            "Disable automatic connection to public Wi-Fi."
        )

    if not recommendations:
        recommendations.append(
            "Continue following safe browsing practices."
        )

    # Store result
    conn = sqlite3.connect(DB)

    conn.execute("""
        INSERT INTO wifi_records
        (network_name, encryption, risk_level, risk_score, date)
        VALUES (?, ?, ?, ?, ?)
    """, (
        network,
        encryption,
        risk,
        score,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()

    return render_template(
        "index.html",
        network=network,
        risk=risk,
        score=score,
        recommendations=recommendations
    )


# Assessment history
@app.route("/history")
def history():

    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row

    records = conn.execute(
        "SELECT * FROM wifi_records ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return render_template(
        "index.html",
        records=records
    )


if __name__ == "__main__":

    print("Public Wi-Fi Security Risk Detection System")
    print("Open http://127.0.0.1:5000")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )