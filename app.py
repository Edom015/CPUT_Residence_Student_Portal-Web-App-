import os
import re
import uuid

from dotenv import load_dotenv
from flask import (Flask, flash, redirect, render_template, request,
                   session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

from db import get_connection

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY") or "change-this-dev-key"
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024

UPLOAD_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads")
room_pattern = re.compile(r"^[A-Z]{1,3}[0-9]{1,4}$")
doc_types = {"pdf", "jpg", "jpeg", "png"}
picture_types = {"jpg", "jpeg", "png"}


def query(sql, params=(), one=False):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute(sql, params)
        return cur.fetchone() if one else cur.fetchall()
    finally:
        cur.close()
        conn.close()


def login_required(view):
    from functools import wraps

    @wraps(view)
    def wrapped(*args, **kwargs):
        if "student_id" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def save_upload(file, subfolder, allowed, max_mb):
    """Save an uploaded file. Returns (relative_path, error_message)."""
    if file is None or file.filename == "":
        return None, None
    name = file.filename
    extension = name.rsplit(".", 1)[-1].lower() if "." in name else ""
    if extension not in allowed:
        return None, "Only " + ", ".join(sorted(allowed)).upper() + " files are allowed."
    file.seek(0, os.SEEK_END)
    size = file.tell()
    file.seek(0)
    if size > max_mb * 1024 * 1024:
        return None, "Each file must be " + str(max_mb) + " MB or smaller."
    folder = os.path.join(UPLOAD_DIR, subfolder)
    os.makedirs(folder, exist_ok=True)
    new_name = uuid.uuid4().hex + "." + extension
    file.save(os.path.join(folder, new_name))
    return subfolder + "/" + new_name, None


def delete_upload(relative_path):
    if relative_path:
        full_path = os.path.join(UPLOAD_DIR, relative_path)
        if os.path.exists(full_path):
            os.remove(full_path)


@app.errorhandler(413)
def too_large(e):
    flash("That upload is too large. Keep each file under 5 MB.")
    return redirect(request.referrer or url_for("dashboard"))


@app.route("/")
def index():
    if "student_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():
    residences = query("SELECT id, name FROM residences ORDER BY id;")
    form = {}

    if request.method == "POST":
        form = request.form
        full_name = form.get("full_name", "").strip()
        student_number = form.get("student_number", "").strip()
        email = form.get("email", "").strip().lower()
        password = form.get("password", "")
        confirm = form.get("confirm", "")
        residence_id = form.get("residence_id", "")
        room_number = form.get("room_number", "").strip().upper().replace(" ", "")

        error = None
        if not all([full_name, student_number, email, password, residence_id, room_number]):
            error = "Please fill in all the fields."
        elif not (student_number.isdigit() and len(student_number) == 9):
            error = "Student number must be exactly 9 digits."
        elif email != student_number + "@mycput.ac.za":
            error = "Your email must be your student number followed by @mycput.ac.za."
        elif not any(str(r[0]) == residence_id for r in residences):
            error = "Please choose your residence."
        elif not room_pattern.match(room_number):
            error = "Room number must look like V01 or W205."
        elif len(password) < 8:
            error = "Password must be at least 8 characters."
        elif password != confirm:
            error = "The two passwords do not match."
        elif query("SELECT 1 FROM students WHERE email = %s OR student_number = %s;",
                   (email, student_number), one=True):
            error = "That email or student number is already registered."

        if error:
            flash(error)
        else:
            conn = get_connection()
            cur = conn.cursor()
            try:
                cur.execute(
                    "INSERT INTO students (full_name, student_number, email, "
                    "password_hash, residence_id, room_number) "
                    "VALUES (%s, %s, %s, %s, %s, %s);",
                    (full_name, student_number, email,
                     generate_password_hash(password), int(residence_id), room_number),
                )
                conn.commit()
            finally:
                cur.close()
                conn.close()
            flash("Account created. Please log in.")
            return redirect(url_for("login"))

    return render_template("register.html", residences=residences, form=form)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        room_number = request.form.get("room_number", "").strip().upper().replace(" ", "")

        if not email or not password or not room_number:
            flash("Please fill in your email, password and room number.")
            return render_template("login.html")

        student = query(
            "SELECT s.id, s.full_name, s.password_hash, r.name, s.room_number, s.residence_id "
            "FROM students s JOIN residences r ON r.id = s.residence_id "
            "WHERE LOWER(s.email) = %s;",
            (email,),
            one=True,
        )
        if (student
                and check_password_hash(student[2], password)
                and student[4].upper() == room_number):
            session.clear()
            session["student_id"] = student[0]
            session["student_name"] = student[1]
            session["residence_name"] = student[3]
            session["room_number"] = student[4]
            session["residence_id"] = student[5]
            return redirect(url_for("dashboard"))

        flash("Login failed. Check your email, password and room number.")

    return render_template("login.html")


@app.route("/dashboard")
@login_required
def dashboard():
    return render_template(
        "dashboard.html",
        name=session.get("student_name", "Student"),
        residence=session.get("residence_name"),
        room_number=session.get("room_number"),
    )


@app.route("/checkin", methods=["GET", "POST"])
@login_required
def checkin():
    items = query("SELECT id, name FROM items ORDER BY id;")

    if request.method == "POST":
        reg_path, error = save_upload(
            request.files.get("registration_doc"), "checkin", doc_types, 5)
        res_path = None
        if not error:
            res_path, error = save_upload(
                request.files.get("residence_doc"), "checkin", doc_types, 5)
        if not error and (reg_path is None or res_path is None):
            error = "Please upload both documents."

        if error:
            delete_upload(reg_path)
            delete_upload(res_path)
            flash(error)
        else:
            valid_ids = {str(i[0]) for i in items}
            chosen = [i for i in request.form.getlist("items") if i in valid_ids]
            conn = get_connection()
            cur = conn.cursor()
            try:
                cur.execute(
                    "INSERT INTO checkins (student_id, registration_doc, residence_doc) "
                    "VALUES (%s, %s, %s) RETURNING id;",
                    (session["student_id"], reg_path, res_path),
                )
                checkin_id = cur.fetchone()[0]
                for item_id in chosen:
                    cur.execute(
                        "INSERT INTO checkin_items (checkin_id, item_id) VALUES (%s, %s);",
                        (checkin_id, int(item_id)),
                    )
                conn.commit()
            finally:
                cur.close()
                conn.close()
            flash("Check-in submitted. Your documents and room items were saved.")
            return redirect(url_for("dashboard"))

    return render_template(
        "checkin.html",
        items=items,
        residence=session.get("residence_name"),
        room_number=session.get("room_number"),
    )


@app.route("/report", methods=["GET", "POST"])
@login_required
def report():
    items = query("SELECT id, name FROM items ORDER BY id;")

    if request.method == "POST":
        item_id = request.form.get("item_id", "")
        description = request.form.get("description", "").strip()[:1000]
        valid_ids = {str(i[0]) for i in items}

        if item_id not in valid_ids:
            flash("Please choose the item with the problem.")
        elif not description:
            flash("Please describe the problem.")
        else:
            picture_path, error = save_upload(
                request.files.get("picture"), "issues", picture_types, 5)
            if error:
                flash(error)
            else:
                conn = get_connection()
                cur = conn.cursor()
                try:
                    cur.execute(
                        "INSERT INTO issues (student_id, residence_id, room_number, "
                        "item_id, description, picture_path) "
                        "VALUES (%s, %s, %s, %s, %s, %s);",
                        (session["student_id"], session["residence_id"],
                         session["room_number"], int(item_id), description, picture_path),
                    )
                    conn.commit()
                finally:
                    cur.close()
                    conn.close()
                flash("Issue sent to your house parent. Status: Sent.")
                return redirect(url_for("dashboard"))

    return render_template(
        "report.html",
        items=items,
        residence=session.get("residence_name"),
        room_number=session.get("room_number"),
    )


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)