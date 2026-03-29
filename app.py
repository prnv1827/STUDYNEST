"""
Student Collaboration Platform
Flask backend with JSON file storage
Run with: python app.py
"""

from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import json
import os
import random
import string
from datetime import datetime
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "studyplatform_secret_2024"  # Change in production

# ─── File paths ───────────────────────────────────────────────────────────────
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
USERS_FILE      = os.path.join(DATA_DIR, "users.json")
TASKS_FILE      = os.path.join(DATA_DIR, "tasks.json")
ATTENDANCE_FILE = os.path.join(DATA_DIR, "attendance.json")
GROUPS_FILE     = os.path.join(DATA_DIR, "groups.json")
MESSAGES_FILE   = os.path.join(DATA_DIR, "messages.json")
NOTES_FILE      = os.path.join(DATA_DIR, "notes.json")

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "static", "uploads")
ALLOWED_EXTENSIONS = {"pdf", "png", "jpg", "jpeg", "txt", "docx", "pptx"}
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# ─── JSON Helpers ─────────────────────────────────────────────────────────────
def read_json(filepath):
    """Safely read a JSON file, return empty list on error."""
    try:
        with open(filepath, "r") as f:
            data = json.load(f)
            return data if data is not None else []
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def write_json(filepath, data):
    """Write data to a JSON file."""
    with open(filepath, "w") as f:
        json.dump(data, f, indent=2)

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

# ─── Auth helpers ─────────────────────────────────────────────────────────────
def login_required(f):
    """Decorator to protect routes."""
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_email" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated

def get_current_user():
    """Return current logged-in user dict or None."""
    if "user_email" not in session:
        return None
    users = read_json(USERS_FILE)
    return next((u for u in users if u["email"] == session["user_email"]), None)

def generate_group_code():
    """Generate a unique 6-character alphanumeric group code."""
    groups = read_json(GROUPS_FILE)
    existing_codes = {g["code"] for g in groups}
    while True:
        code = "".join(random.choices(string.ascii_uppercase + string.digits, k=6))
        if code not in existing_codes:
            return code

# ─── Auth Routes ──────────────────────────────────────────────────────────────
@app.route("/")
def index():
    if "user_email" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name     = request.form.get("name", "").strip()
        email    = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "").strip()
        role     = request.form.get("role", "student")

        if not name or not email or not password:
            return render_template("signup.html", error="All fields are required.")

        users = read_json(USERS_FILE)
        if any(u["email"] == email for u in users):
            return render_template("signup.html", error="Email already registered.")

        users.append({"name": name, "email": email, "password": password, "role": role})
        write_json(USERS_FILE, users)

        session["user_email"] = email
        return redirect(url_for("dashboard"))

    return render_template("signup.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email    = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "").strip()

        users = read_json(USERS_FILE)
        user = next((u for u in users if u["email"] == email and u["password"] == password), None)

        if not user:
            return render_template("login.html", error="Invalid email or password.")

        session["user_email"] = email
        return redirect(url_for("dashboard"))

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ─── Dashboard ────────────────────────────────────────────────────────────────
@app.route("/dashboard")
@login_required
def dashboard():
    user = get_current_user()
    # Count stats for dashboard cards
    tasks      = [t for t in read_json(TASKS_FILE) if t["user_email"] == user["email"]]
    attendance = [a for a in read_json(ATTENDANCE_FILE) if a["user_email"] == user["email"]]
    groups     = read_json(GROUPS_FILE)
    my_groups  = [g for g in groups if user["email"] in g.get("members", [])]

    stats = {
        "tasks_total":     len(tasks),
        "tasks_done":      sum(1 for t in tasks if t.get("done")),
        "subjects":        len(attendance),
        "groups":          len(my_groups),
    }
    return render_template("dashboard.html", user=user, stats=stats)

# ─── Tasks ────────────────────────────────────────────────────────────────────
@app.route("/tasks", methods=["GET", "POST"])
@login_required
def tasks():
    user = get_current_user()
    tasks = read_json(TASKS_FILE)

    if request.method == "POST":
        action = request.form.get("action")

        if action == "add":
            title    = request.form.get("title", "").strip()
            deadline = request.form.get("deadline", "")
            if title:
                tasks.append({
                    "id":         str(len(tasks) + 1) + "_" + user["email"],
                    "user_email": user["email"],
                    "title":      title,
                    "deadline":   deadline,
                    "done":       False,
                    "created_at": datetime.now().strftime("%Y-%m-%d %H:%M")
                })
                write_json(TASKS_FILE, tasks)

        elif action == "toggle":
            task_id = request.form.get("task_id")
            for t in tasks:
                if t["id"] == task_id and t["user_email"] == user["email"]:
                    t["done"] = not t["done"]
            write_json(TASKS_FILE, tasks)

        elif action == "delete":
            task_id = request.form.get("task_id")
            tasks = [t for t in tasks if not (t["id"] == task_id and t["user_email"] == user["email"])]
            write_json(TASKS_FILE, tasks)

        return redirect(url_for("tasks"))

    my_tasks = [t for t in tasks if t["user_email"] == user["email"]]
    my_tasks.sort(key=lambda x: (x.get("done", False), x.get("deadline", "")))
    return render_template("tasks.html", user=user, tasks=my_tasks)

# ─── Attendance ───────────────────────────────────────────────────────────────
@app.route("/attendance", methods=["GET", "POST"])
@login_required
def attendance():
    user = get_current_user()
    records = read_json(ATTENDANCE_FILE)

    if request.method == "POST":
        action = request.form.get("action")

        if action == "add":
            subject = request.form.get("subject", "").strip()
            total   = request.form.get("total", "0")
            attended = request.form.get("attended", "0")
            if subject:
                try:
                    total_n    = max(int(total), 0)
                    attended_n = max(int(attended), 0)
                    attended_n = min(attended_n, total_n)
                    pct = round((attended_n / total_n * 100), 1) if total_n > 0 else 0
                except ValueError:
                    total_n = attended_n = pct = 0

                records.append({
                    "id":         str(len(records) + 1) + "_" + user["email"],
                    "user_email": user["email"],
                    "subject":    subject,
                    "total":      total_n,
                    "attended":   attended_n,
                    "percentage": pct
                })
                write_json(ATTENDANCE_FILE, records)

        elif action == "delete":
            rec_id = request.form.get("rec_id")
            records = [r for r in records if not (r["id"] == rec_id and r["user_email"] == user["email"])]
            write_json(ATTENDANCE_FILE, records)

        return redirect(url_for("attendance"))

    my_records = [r for r in records if r["user_email"] == user["email"]]
    return render_template("attendance.html", user=user, records=my_records)

# ─── Groups ───────────────────────────────────────────────────────────────────
@app.route("/groups", methods=["GET", "POST"])
@login_required
def groups():
    user   = get_current_user()
    groups = read_json(GROUPS_FILE)

    if request.method == "POST":
        action = request.form.get("action")

        if action == "create":
            name = request.form.get("group_name", "").strip()
            if name:
                code = generate_group_code()
                groups.append({
                    "code":    code,
                    "name":    name,
                    "creator": user["email"],
                    "members": [user["email"]],
                    "created_at": datetime.now().strftime("%Y-%m-%d %H:%M")
                })
                write_json(GROUPS_FILE, groups)

        elif action == "join":
            code = request.form.get("group_code", "").strip().upper()
            grp  = next((g for g in groups if g["code"] == code), None)
            if grp:
                if user["email"] not in grp["members"]:
                    grp["members"].append(user["email"])
                    write_json(GROUPS_FILE, groups)

        elif action == "leave":
            code = request.form.get("group_code", "").strip()
            for grp in groups:
                if grp["code"] == code and user["email"] in grp["members"]:
                    grp["members"].remove(user["email"])
            write_json(GROUPS_FILE, groups)

        return redirect(url_for("groups"))

    my_groups = [g for g in groups if user["email"] in g.get("members", [])]
    # Enrich with member names
    users = read_json(USERS_FILE)
    user_map = {u["email"]: u["name"] for u in users}
    for g in my_groups:
        g["member_names"] = [user_map.get(m, m) for m in g.get("members", [])]

    return render_template("groups.html", user=user, groups=my_groups)

# ─── Chat ─────────────────────────────────────────────────────────────────────
@app.route("/chat")
@login_required
def chat():
    user       = get_current_user()
    groups     = read_json(GROUPS_FILE)
    my_groups  = [g for g in groups if user["email"] in g.get("members", [])]
    group_code = request.args.get("group", my_groups[0]["code"] if my_groups else None)
    current_group = next((g for g in my_groups if g["code"] == group_code), None)
    return render_template("chat.html", user=user, groups=my_groups, current_group=current_group)

@app.route("/send_message", methods=["POST"])
@login_required
def send_message():
    user = get_current_user()
    data = request.get_json()

    group_code = data.get("group_code", "")
    text       = data.get("text", "").strip()

    # Validate user is in group
    groups = read_json(GROUPS_FILE)
    grp = next((g for g in groups if g["code"] == group_code), None)
    if not grp or user["email"] not in grp.get("members", []):
        return jsonify({"error": "Not a member"}), 403

    if not text:
        return jsonify({"error": "Empty message"}), 400

    messages = read_json(MESSAGES_FILE)
    messages.append({
        "group_code": group_code,
        "sender_email": user["email"],
        "sender_name":  user["name"],
        "text":         text,
        "timestamp":    datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })
    write_json(MESSAGES_FILE, messages)
    return jsonify({"ok": True})

@app.route("/get_messages")
@login_required
def get_messages():
    user       = get_current_user()
    group_code = request.args.get("group_code", "")
    after      = request.args.get("after", "")  # ISO timestamp for incremental fetch

    # Validate membership
    groups = read_json(GROUPS_FILE)
    grp = next((g for g in groups if g["code"] == group_code), None)
    if not grp or user["email"] not in grp.get("members", []):
        return jsonify([])

    messages = read_json(MESSAGES_FILE)
    group_msgs = [m for m in messages if m["group_code"] == group_code]

    if after:
        group_msgs = [m for m in group_msgs if m["timestamp"] > after]

    # Return last 100 messages
    return jsonify(group_msgs[-100:])

# ─── Notes Upload ─────────────────────────────────────────────────────────────
@app.route("/notes/<group_code>", methods=["GET", "POST"])
@login_required
def notes(group_code):
    user   = get_current_user()
    groups = read_json(GROUPS_FILE)
    grp    = next((g for g in groups if g["code"] == group_code), None)

    if not grp or user["email"] not in grp.get("members", []):
        return redirect(url_for("groups"))

    notes_data = read_json(NOTES_FILE)

    if request.method == "POST":
        file = request.files.get("file")
        if file and allowed_file(file.filename):
            filename  = secure_filename(file.filename)
            save_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            file.save(save_path)
            notes_data.append({
                "group_code":   group_code,
                "filename":     filename,
                "uploader":     user["name"],
                "uploaded_at":  datetime.now().strftime("%Y-%m-%d %H:%M")
            })
            write_json(NOTES_FILE, notes_data)
        return redirect(url_for("notes", group_code=group_code))

    group_notes = [n for n in notes_data if n["group_code"] == group_code]
    return render_template("notes.html", user=user, group=grp, notes=group_notes)

# ─── Run ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    app.run(debug=True, port=5000)
