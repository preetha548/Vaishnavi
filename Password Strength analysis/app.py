
from flask import Flask, render_template, request, jsonify
import math
import string

app = Flask(__name__)


def analyze_password(password):

    pool = 0

    lowercase = sum(c.islower() for c in password)
    uppercase = sum(c.isupper() for c in password)
    digits = sum(c.isdigit() for c in password)
    symbols = sum(c in string.punctuation for c in password)

    if lowercase:
        pool += 26

    if uppercase:
        pool += 26

    if digits:
        pool += 10

    if symbols:
        pool += 32

    entropy = len(password) * math.log2(pool) if pool else 0

    if entropy < 28:
        strength = "Very Weak"
        score = 15
    elif entropy < 36:
        strength = "Weak"
        score = 30
    elif entropy < 60:
        strength = "Medium"
        score = 55
    elif entropy < 80:
        strength = "Strong"
        score = 80
    else:
        strength = "Very Strong"
        score = 100

    return {
        "strength": strength,
        "entropy": round(entropy, 2),
        "score": score,
        "length": len(password),
        "lowercase": lowercase,
        "uppercase": uppercase,
        "digits": digits,
        "symbols": symbols
    }


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():

    data = request.get_json(silent=True) or {}
    password = data.get("password", "")

    if not isinstance(password, str):
        return jsonify({"error": "Invalid password"}), 400

    if len(password) > 256:
        return jsonify({"error": "Maximum length is 256 characters"}), 400

    result = analyze_password(password)

    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True)
