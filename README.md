# Online Feedback Collector (Flask + SQLite)

## What this is
Simple full‑stack web app to collect feedback and view summaries in an admin dashboard.

## Folder structure

```
OnlineFeedbackCollector/
├── app.py
├── requirements.txt
├── database.db              # auto-created on first run
├── static/
│   ├── css/style.css
│   └── js/script.js
└── templates/
    ├── layout.html
    ├── index.html
    ├── login.html
    └── admin.html
```

## Setup (Windows / PowerShell)

```powershell
cd "c:\Users\USER\Desktop\PYTHON_SkyBrisk2"
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
py app.py
```

Open:
- Home / form: `http://127.0.0.1:5000/`
- Admin dashboard: `http://127.0.0.1:5000/admin/dashboard`

## Admin login
- Default password: `admin123`
- Change via env var:

```powershell
$env:ADMIN_PASSWORD="your-strong-password"
py app.py
```

Recommended (production) secret key:

```powershell
$env:FLASK_SECRET_KEY="a-long-random-string"
py app.py
```

## API + Export
- JSON API: `/api/feedback`
- CSV export (admin-only): `/admin/export.csv`

