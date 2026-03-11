from flask import Flask, render_template, request, redirect, url_for, session
import csv
import os
from datetime import datetime, timedelta
import joblib
import numpy as np

app = Flask(__name__)
app.secret_key = "secret123"

USERS_FILE = "users.csv"

# Load ML Model
model = joblib.load("menstrual_model.pkl")

# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template("index.html")

# ---------------- REGISTER ----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        if not os.path.exists(USERS_FILE):
            with open(USERS_FILE, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["email", "password"])

        with open(USERS_FILE, "r") as f:
            reader = csv.reader(f)
            next(reader)
            for row in reader:
                if row[0] == email:
                    return "User already exists"

        with open(USERS_FILE, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([email, password])

        return redirect(url_for("login"))

    return render_template("register.html")

# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        with open(USERS_FILE, "r") as f:
            reader = csv.reader(f)
            next(reader)
            for row in reader:
                if row[0] == email and row[1] == password:
                    session["email"] = email
                    return redirect(url_for("dashboard"))

        return "Invalid Login"

    return render_template("login.html")

# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    if "email" not in session:
        return redirect(url_for("login"))

    return render_template(
        "dashboard.html",
        prediction=session.get("prediction"),
        health=session.get("health"),
        suggestions=session.get("suggestions")
    )

# ---------------- DATES ----------------
@app.route("/dates", methods=["GET", "POST"])
def dates():
    if "email" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        start_date = request.form["start_date"]
        end_date = request.form["end_date"]

        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")

        period_length = (end_dt - start_dt).days + 1
        predicted_date = start_dt + timedelta(days=period_length + 28)

        session["predicted_date"] = predicted_date.strftime("%d %B %Y")
        return redirect(url_for("dashboard"))

    return render_template("dates.html")

# ---------------- FACTORS ----------------
@app.route("/factors", methods=["GET", "POST"])
def factors():
    if "email" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        age = int(request.form["age"])
        bmi = float(request.form["bmi"])
        stress = int(request.form["stress"])
        sleep = float(request.form["sleep"])
        diet = request.form["diet"]

        # ---- ML Prediction ----
        data = np.array([[age, bmi, stress, sleep]])
        cycle_length = round(model.predict(data)[0])
        session["cycle_length"] = cycle_length

        # ---- Health Analysis ----

        if bmi < 25 and sleep >= 7 and stress <= 2:
            health = "Good Health"
            
        else:
            health = "Needs Improvement"
        session["health"] = health
        return redirect(url_for("health"))

    return render_template("factors.html")

# ---------------- HEALTH ----------------
@app.route("/health")
def health():
    if "email" not in session:
        return redirect(url_for("login"))

    return render_template(
        "health.html",
        health=session.get("health"),
        cycle_length=session.get("cycle_length")
    )

# ---------------- SUGGESTIONS ----------------
@app.route("/suggestions")
def suggestions():
    if "email" not in session:
        return redirect(url_for("login"))

    return render_template(
        "suggestions.html",
        suggestions=session.get("suggestions")
    )

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)