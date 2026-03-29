# 📚 StudyNest — Student Collaboration Platform

A full-stack web application for students and teachers to collaborate, chat, and manage their academic life.

## ✨ Features

| Feature | Description |
|---|---|
| 🔐 Auth | Signup/Login with email + password, role-based (Student / Teacher) |
| 📋 Tasks | Add, complete, and delete tasks or assignments with deadlines |
| 📊 Attendance | Track classes per subject, auto-calculates % with color warnings |
| 👥 Groups | Create groups (auto-generated 6-char code), join by code |
| 💬 Live Chat | Real-time group chat via polling (every 1.5 seconds) |
| 📹 Video Call | Jitsi Meet embedded inline — no account needed |
| 📁 Notes | Upload and download files within each group |

---

## 🚀 Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the app

```bash
python app.py
```

### 3. Open in your browser

```
http://localhost:5000
```

---

## 📁 Project Structure

```
project/
├── app.py                  # Flask backend — all routes & logic
├── requirements.txt
├── data/
│   ├── users.json          # User accounts
│   ├── tasks.json          # Tasks / assignments
│   ├── attendance.json     # Attendance records
│   ├── groups.json         # Groups + members
│   ├── messages.json       # Chat messages
│   └── notes.json          # Uploaded file metadata
├── templates/
│   ├── base.html           # Shared sidebar layout
│   ├── login.html
│   ├── signup.html
│   ├── dashboard.html
│   ├── tasks.html
│   ├── attendance.html
│   ├── groups.html
│   ├── chat.html
│   └── notes.html
└── static/
    ├── style.css           # All styling
    ├── script.js           # Chat polling, video modal, sidebar
    └── uploads/            # Uploaded notes/files
```

---

## 👥 Roles

- **Student**: Manage personal tasks, track attendance, join groups
- **Teacher**: Create assignments, monitor, create and manage groups

Both roles have the same features — just different UI labels.

---

## 💬 How Chat Works

Chat uses **JavaScript polling** — every 1.5 seconds, the browser calls `/get_messages` to check for new messages. This is simple and works without WebSockets.

## 📹 Video Calls

Video calls use **Jitsi Meet** embedded as an iframe. Each group gets a unique room at `https://meet.jit.si/StudyNest_{GROUP_CODE}`. No API key or account needed.

---

## ⚙️ Tech Stack

- **Backend**: Python + Flask
- **Frontend**: HTML, CSS, Vanilla JavaScript
- **Storage**: JSON files (no database needed)
- **Video**: Jitsi Meet (free, no setup)
- **Fonts**: Playfair Display + DM Sans (via Google Fonts)
