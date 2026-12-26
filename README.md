# NEXORA – Sales Analytics & ETL Dashboard

**Live Demo:** https://nexora-bice-three.vercel.app/

NEXORA is a lightweight sales analytics and ETL web application built using Python, Flask, Pandas, and SQLAlchemy.

It allows users to upload sales data through CSV files, automatically process and validate records, store them in a database, and explore business insights through an interactive dashboard.

![NEXORA Dashboard](docs/images/nexora-dashboard.png)

## Features

- **CSV Data Import:** Upload sales datasets through CSV files.
- **ETL Pipeline:** Extract, clean, transform, and validate incoming data using Pandas.
- **Data Validation:** Detect missing values, invalid numbers, and duplicate records.
- **Duplicate Import Prevention:** Uses SHA-256 hashing to prevent repeated file imports.
- **Database Management:** Stores sales records using SQLAlchemy, SQLite locally, and Neon PostgreSQL in production.
- **Analytics Dashboard:** Displays total revenue, sales records, units sold, and unique products.
- **Monthly Analytics:** Visualizes revenue and units sold trends.
- **Import History:** Tracks uploaded files and imported record counts.
- **Automated Testing:** Includes unit and integration tests using pytest.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Flask | Web framework |
| Pandas | CSV processing and data transformation |
| SQLAlchemy | Database operations |
| SQLite | Local database |
| Neon PostgreSQL | Production database |
| HTML & CSS | Dashboard interface |
| JavaScript | Dashboard functionality |
| Chart.js | Data visualization |
| Pytest | Automated testing |
| Vercel | Deployment |

## Project Architecture

NEXORA follows an ETL workflow:

1. **Extract:** Read uploaded CSV files.
2. **Transform:** Clean and validate sales data.
3. **Load:** Store validated records in the database.
4. **Analyze:** Calculate sales metrics and monthly trends.
5. **Visualize:** Present insights through an interactive dashboard.

## Run Locally

Clone the repository:

```bash
git clone https://github.com/VanshGandhi21/NEXORA.git
cd NEXORA
```

Create and activate a virtual environment:

```bash
python -m venv venv
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure your environment using `.env.example` and your own local database settings.

Run the application:

```bash
python run.py
```

Open `http://127.0.0.1:5000` in your browser.

## Run Tests

```bash
python -m pytest -v
```
