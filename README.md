# Access Audit

### by mrachcore

<p align="center">
  <img src="assets/logo.png" width="240">
</p>

<p align="center">
  <b>Local user access audit dashboard built with Python and Streamlit.</b>
</p>

<p align="center">
  Modern sysadmin-style tooling for CSV-based account reviews, risk detection and audit reporting.
</p>

---

# 📌 Overview

Access Audit is a lightweight local dashboard designed to help review CSV-based user/account lists and identify potential access risks.

The application helps analyze uploaded account data, detect inactive or risky accounts, identify duplicate users, validate missing fields, and generate audit reports — all inside a clean modern dashboard interface.

This project was created as part of my learning journey during my Ausbildung as a Fachinformatiker für Systemintegration.

The application runs fully locally and does not require:

* cloud services
* paid APIs
* databases
* Docker
* external infrastructure
* Active Directory access

All analysis is performed locally on uploaded CSV files only.

---

# ✨ Features

## 🖥 Dashboard

* Modern overview page
* Quick audit workflow explanation
* Professional internal-tool style UI
* Clean metric cards and navigation

---

## 📂 Upload Data

* Upload CSV account lists
* Preview imported data
* Detect available columns
* Load included sample CSV
* Friendly validation messages

---

## 🔎 Audit Checks

* Duplicate username detection
* Duplicate email detection
* Missing department detection
* Missing email detection
* Inactive account detection
* Admin account review
* Guest/external account detection
* Stale login analysis

---

## ⚠ Risk Overview

* Simple risk scoring system
* Risk classification:

  * Low
  * Medium
  * High
  * Critical
* Top risky account overview
* Risk distribution summary

---

## 📑 Reports

* Generate local audit reports
* TXT report export
* CSV export for risk tables
* Audit summaries and findings

---

# 🛠 Tech Stack

| Technology | Purpose          |
| ---------- | ---------------- |
| Python     | Core language    |
| Streamlit  | Dashboard UI     |
| pandas     | CSV analysis     |
| datetime   | Login age checks |
| io         | Export handling  |

---

# 🎨 UI Design

The interface is inspired by:

* internal IT dashboards
* access review systems
* IAM/security audit tooling
* enterprise admin panels

### Design Highlights

* Dark mode only
* Modern enterprise dashboard layout
* Soft cards and spacing
* Status badges
* Responsive tables
* Professional typography
* Subtle cyber-inspired accents
* Clean sidebar navigation

---

# 🚀 Installation & Setup

## Requirements

* Python 3.10 or newer recommended
* Local laptop or desktop
* Internet access only for installing Python packages

---

## Clone Repository

```bash id="uv34j0"
git clone https://github.com/mrachcore/access-audit.git
```

---

## Open Project Folder

```bash id="s75m7h"
cd access-audit
```

---

## Create Virtual Environment

```bash id="7b4v11"
python -m venv .venv
```

---

## Activate Virtual Environment

### Windows

```bash id="wjjvrj"
.venv\Scripts\activate
```

### Linux/macOS

```bash id="gl0vsh"
source .venv/bin/activate
```

---

## Install Dependencies

```bash id="yctn7v"
pip install -r requirements.txt
```

---

# ▶ Run The App

```bash id="bz8bgq"
streamlit run app.py
```

Streamlit will print a local URL, usually:

```text id="0gsd2g"
http://localhost:8501
```

Open that URL in your browser.

---

# 📂 Project Structure

```text id="3p4h7f"
access-audit/
│
├── app.py
├── requirements.txt
├── README.md
│
├── assets/
│   └── logo.png
│
├── sample_data/
│   └── users_sample.csv
│
├── screenshots/
│   ├── dashboard.png
│   ├── upload-data.png
│   ├── audit-checks.png
│   ├── risk-overview.png
│   └── reports.png
│
└── utils/
    ├── audit_tools.py
    └── report_generator.py
```

---

# 📸 Screenshots

## Dashboard

![Dashboard](screenshots/dashboard.png)

---

## Upload Data

![Upload Data](screenshots/upload-data.png)

---

## Audit Checks

![Audit Checks](screenshots/audit-checks.png)

---

## Risk Overview

![Risk Overview](screenshots/risk-overview.png)

---

## Reports

![Reports](screenshots/reports.png)

---

# 📄 Sample CSV

The project includes a sample CSV file:

```text id="2klk9j"
sample_data/users_sample.csv
```

The file contains fictional example account data for testing and demonstration purposes.

Example columns:

* username
* email
* department
* role
* status
* last_login
* created_at

This allows the application to be tested immediately without real production data.

---

# 🎯 Purpose of This Project

This project was built to:

* improve Python skills
* learn CSV and data analysis workflows
* practice audit-style logic
* understand access review concepts
* build realistic sysadmin tooling
* create a professional portfolio project

---

# 📚 What I Learned

* CSV analysis with pandas
* Data validation
* Risk scoring systems
* Streamlit dashboard development
* Report generation
* Error handling
* Working with user/account datasets
* Building beginner-friendly tooling

---

# 🔮 Future Improvements

Possible future additions:

* Excel (.xlsx) support
* JSON export
* More advanced risk scoring
* Account activity visualization
* Department-based filtering
* Search & filtering improvements
* Role permission templates
* PDF report export

---

# 📝 Notes

* All analysis is performed locally.
* No uploaded data leaves the machine.
* The application does not connect to Active Directory or production systems.
* Invalid or missing CSV columns are handled gracefully where possible.
* Example data is fictional and intended only for testing.

---

# 👨‍💻 Author

### mrachcore

> Code. Connect. Control.

---

# 🌐 GitHub

Repository:

```text id="puhy1l"
https://github.com/mrachcore/access-audit
```

---

# ⚠ Disclaimer

This tool was created for educational and portfolio purposes.

Use responsibly and only with account data you are authorized to analyze.
