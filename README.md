# NEXORA – Sales Analytics & ETL Dashboard

NEXORA is a lightweight sales analytics and data integration project built using Python, Flask, Pandas, and SQLite.

It allows users to upload sales data through CSV files, automatically process and validate the data, store records in a database, and view useful business insights through an interactive dashboard.

The project demonstrates practical concepts of **ETL (Extract, Transform, Load), data validation, database management, analytics, and software testing**.

![NEXORA Dashboard](docs/images/nexora-dashboard.png)

## Features

- **Sales Data Import:** Upload sales records using CSV files.
- **ETL Pipeline:** Extract, transform, and validate incoming data using Pandas.
- **Data Validation:** Detect missing values, invalid numbers, empty product names, and duplicate records.
- **Duplicate Import Prevention:** Uses SHA-256 hashing to prevent importing the same CSV file twice.
- **Database Storage:** Stores processed sales records using SQLite and SQLAlchemy.
- **Analytics Dashboard:** Displays revenue, orders, customers, and products.
- **Monthly Analytics:** Visualizes revenue and order trends.
- **Import History:** Tracks previously imported files and record counts.
- **Automated Testing:** Includes unit and integration tests using pytest.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Flask | Web application framework |
| Pandas | CSV processing and data transformation |
| SQLite | Lightweight relational database |
| SQLAlchemy | Database operations and ORM |
| HTML & CSS | Dashboard structure and styling |
| JavaScript | Dashboard interactivity |
| Chart.js | Revenue and order visualizations |
| Pytest | Unit and integration testing |

## Project Architecture

NEXORA follows a simple ETL architecture:

1. **Extract:** Read sales data from uploaded CSV files.
2. **Transform:** Clean, standardize, and validate the data.
3. **Load:** Store validated records in the SQLite database.
4. **Analyze:** Calculate sales metrics and monthly trends.
5. **Visualize:** Display insights through the Flask dashboard.

## Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/VanshGandhi21/NEXORA.git
cd NEXORA
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run the application

```bash
python run.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```

## Environment Configuration

1. Copy `.env.example` and rename the copy to `.env`.
2. Open `.env` and generate your own `SECRET_KEY`.
3. Keep your `.env` file private. Never upload it to GitHub.

## Running Tests

Run the complete test suite using:

```bash
python -m pytest -v
```