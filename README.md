<<<<<<< HEAD
![Dashboard](screenshot.png<img width="1917" height="1082" alt="Screenshot 2026-04-25 235501" src="https://github.com/user-attachments/assets/2c8739f7-6baf-4523-aa6d-7b1e9bb86c5b" />
=======
# 🪦 API Graveyard Mapper

> Automatically detect dead, zombie, and unused API endpoints in your Python codebase — and calculate how much they're costing you every month.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![Flask](https://img.shields.io/badge/Flask-3.0-green)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-blue)
![License](https://img.shields.io/badge/License-MIT-yellow)

---

## 📸 Dashboard Preview

> Dark-themed live dashboard showing endpoint status breakdown, monthly cost waste, and full endpoint registry with filter tabs.

---

## 🧠 What It Does

Most backend codebases accumulate dead routes over time. Developers add endpoints, features get deprecated, but the routes stay in the code — wasting server resources and increasing security surface.

This tool:
- **Scans your codebase** using AST parsing to find every defined API endpoint
- **Reads your server logs** to see which endpoints actually get called
- **Compares the two** to identify dead (never called) and zombie (barely called) endpoints
- **Calculates monthly cost** of maintaining dead endpoints
- **Shows a live dashboard** with charts, cost breakdown, and exportable CSV report

---

## ⚙️ Tech Stack

| Tool | Purpose |
|---|---|
| Python AST Module | Parses source code to extract endpoints without regex |
| Pandas | Aggregates and compares log vs code data |
| Flask | Powers the web dashboard |
| PostgreSQL | Stores scan results persistently |
| Chart.js | Renders doughnut chart in dashboard |

---

## 🚀 Setup Instructions

### Prerequisites

Make sure you have these installed:
- Python 3.10+
- PostgreSQL 13+
- Git

---

### Step 1 — Clone the Repo

```bash
git clone https://github.com/UtkarshSinghChauhan/api-graveyardMapper.git
cd api-graveyardMapper
```

---

### Step 2 — Create Virtual Environment

```bash
# Create venv
python -m venv venv

# Activate it
# Mac/Linux:
source venv/bin/activate
# Windows:
venv\Scripts\activate
```

---

### Step 3 — Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

If pandas fails to install on Windows:
```bash
pip install pandas --only-binary=:all:
```

---

### Step 4 — Set Up PostgreSQL

**Create the database:**
```bash
psql -U postgres
```

Then inside the PostgreSQL shell:
```sql
CREATE DATABASE api_graveyard;
CREATE USER graveyard_user WITH PASSWORD 'yourpassword';
GRANT ALL PRIVILEGES ON DATABASE api_graveyard TO graveyard_user;
GRANT ALL ON SCHEMA public TO graveyard_user;
ALTER DATABASE api_graveyard OWNER TO graveyard_user;
\q
```

---

### Step 5 — Configure Environment

Create a `.env` file in the root folder:
```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=api_graveyard
DB_USER=graveyard_user
DB_PASS=yourpassword
LOG_FILE_PATH=data/sample_logs/access.log
REPO_PATH=data/sample_repos/
```

> ⚠️ If your PostgreSQL runs on a different port, update `DB_PORT` accordingly.

Then update `config.py` line 14 with your URL-encoded password:
```python
from urllib.parse import quote_plus
_password = quote_plus(os.getenv("DB_PASS", "yourpassword"))
DATABASE_URL = f"postgresql+psycopg2://{DB_USER}:{_password}@127.0.0.1:{DB_PORT}/{DB_NAME}"
```

> If your password contains special characters like `@`, replace them with their URL-encoded version (e.g. `@` → `%40`) directly in the DATABASE_URL string.

---

### Step 6 — Add Sample Data

The repo includes sample data to test immediately:

```
data/
├── sample_logs/
│   └── access.log       ← sample Nginx access log
└── sample_repos/
    └── sample_app.py    ← sample Flask app with 6 endpoints
```

To test against a **real GitHub repo** instead:
```bash
git clone https://github.com/miguelgrinberg/flasky.git data/sample_repos/flasky
```

Then update `.env`:
```
REPO_PATH=data/sample_repos/flasky
```

---

### Step 7 — Run the Scanner

```bash
python main.py
```

Expected output:
```
🔍 Step 1: Scanning codebase for endpoints...
   Found 50 endpoints in code
📋 Step 2: Parsing server logs...
   Found 3 unique endpoints in logs
⚖️  Step 3: Comparing code vs logs...
💸 Step 4: Calculating costs...
💾 Step 5: Saving to database...
   Saved 50 endpoints to database

==================================================
📊 GRAVEYARD SUMMARY
==================================================
  Total endpoints scanned : 50
  💀 Dead (never called)  : 47
  🧟 Zombie (barely used) : 3
  ✅ Alive (active)       : 0
  🗑️  Dead percentage      : 94.0%
  💸 Monthly waste        : $120.00
==================================================
```

---

### Step 8 — Launch the Dashboard

```bash
python -m dashboard.app
```

Open your browser at:
```
http://localhost:5000
```

---

## 📊 Dashboard Features

| Feature | Description |
|---|---|
| **Summary Cards** | Total, Dead, Zombie, Alive count + Monthly waste |
| **Doughnut Chart** | Visual breakdown of endpoint status |
| **Cost Analysis** | Breakdown of waste by Dead vs Zombie |
| **Filter Tabs** | Filter table by All / Dead / Zombie / Alive |
| **Endpoint Table** | Full list with method, path, status, call count, cost |
| **Export CSV** | One-click download of full graveyard report |

---

## 🔬 How It Works

### 1. AST Scanning
The tool uses Python's built-in `ast` module to parse source code into a syntax tree. It walks the tree looking for function definitions decorated with `@app.route`, `@app.get`, `@router.post`, etc.

This is more reliable than regex because it understands code structure — not just text.

### 2. Log Parsing
Server access logs (Nginx/Apache format) are parsed line by line using regex. Each `GET /api/users HTTP/1.1` entry is extracted, stripped of query params, and aggregated by path + method.

### 3. Comparison
A left join between the code dataset and log dataset. Any endpoint in code with no match in logs = **DEAD**. Any endpoint with fewer than 10 calls = **ZOMBIE**.

### 4. Cost Engine
Each dead endpoint costs $2.50/month (routing overhead, security scanning surface, developer confusion). Zombie endpoints cost $1.25/month. Alive endpoints cost $0.

---

## 🧪 Tested Against

| Repo | Endpoints Found | Dead % |
|---|---|---|
| `miguelgrinberg/flasky` | 50 | 94% |
| Sample Flask app | 6 | 50% |

---

## 📁 Project Structure

```
api-graveyard-mapper/
├── scanner/
│   ├── ast_scanner.py      ← AST-based endpoint extractor
│   └── log_parser.py       ← Nginx/Apache log parser
├── analyzer/
│   ├── comparator.py       ← Code vs log comparison
│   ├── cost_engine.py      ← Monthly cost calculator
│   └── classifier.py
├── database/
│   ├── db.py               ← SQLAlchemy connection
│   └── models.py           ← Endpoint table schema
├── dashboard/
│   ├── app.py              ← Flask routes
│   └── templates/
│       └── index.html      ← Dark dashboard UI
├── data/
│   ├── sample_logs/        ← Sample access logs
│   └── sample_repos/       ← Target codebases go here
├── config.py               ← All settings
├── main.py                 ← Entry point
└── requirements.txt
```

---

## ⚠️ Limitations

- Currently supports **Python only** (Flask and FastAPI)
- Log parser expects **Nginx/Apache Combined Log Format**
- Cost model is simplified — real costs vary by infrastructure

---

## 🔮 Planned Features

- [ ] JavaScript/Express support via Babel AST
- [ ] Django URL pattern detection
- [ ] GitHub API integration — scan any public repo directly
- [ ] Slack alerts when dead endpoint count increases
- [ ] Historical tracking — how long has each endpoint been dead?

---

## 🤝 Contributing

Pull requests welcome. For major changes please open an issue first.

---

## 📄 License

MIT License — free to use and modify.

