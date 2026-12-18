from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from db import query, execute

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        institute = request.form.get("institute", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        role = request.form.get("role", "participant")

        if role not in ("participant", "organizer"):
            role = "participant"

        if not name or not institute or not email or len(password) < 6:
            flash("Fill all fields. Password must be at least 6 characters.", "danger")
            return render_template("register.html")

        existing = query("SELECT user_id FROM users WHERE email = %s", (email,), one=True)
        if existing:
            flash("This email is already registered.", "danger")
            return render_template("register.html")

        execute(
            "INSERT INTO users (name, institute, email, password, role) VALUES (%s, %s, %s, %s, %s)",
            (name, institute, email, generate_password_hash(password), role),
        )
        flash("Account created! Please log in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = query("SELECT * FROM users WHERE email = %s", (email,), one=True)
        if user and check_password_hash(user["password"], password):
            session.clear()
            session["user_id"] = user["user_id"]
            session["name"] = user["name"]
            session["role"] = user["role"]
            session["institute"] = user["institute"]
            flash(f"Welcome back, {user['name']}!", "success")

            if user["role"] == "organizer":
                return redirect(url_for("organizer.dashboard"))
            return redirect(url_for("participant.dashboard"))

        flash("Wrong email or password.", "danger")

    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))