# DriveSmart Motors — Database Application (Task 6)

A Streamlit GUI for the DriveSmart Motors Ltd Car Dealer Management System,
connecting directly to the PostgreSQL database built in Tasks 2–4.

## Features
- **Dashboard** — live KPI cards + charts (top-selling makes, monthly revenue trend)
- **Tables** — browse and download every table (Cars, Customers, Staff, Sales, Services)
- **Queries** — run all 15 queries from Task 5, with SQL shown on demand
- **Use Cases** — 6 real business operations: Add Customer, Add Car, Register Sale
  (atomic transaction that also flips the car to Sold), Book Service, Search Stock,
  Update Price

## Project structure
```
drivesmart_app/
├── app.py            # UI only — pages, forms, layout
├── database.py        # connection + run_query / run_action / run_transaction
├── queries.py          # the 15 Task 5 queries as data
├── use_cases.py        # the 6 business operations (Task 6a)
├── styles.py            # custom CSS (hero banner, metric cards, badges)
├── config.py             # loads DB credentials from .env
├── requirements.txt
├── .env.example
└── .streamlit/config.toml  # dark theme colours
```

## Setup on Fedora

This project is most stable on Python 3.12. If you use pyenv, the repo now
includes a `.python-version` file to help pin that recommendation.

1. Create and activate a virtual environment:
   ```bash
   cd drivesmart_app
   python3 -m venv venv
   source venv/bin/activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Copy the environment file and fill in your real DB password:
   ```bash
   cp .env.example .env
   nano .env
   ```

   Keep `.env` local only. For Streamlit Cloud, put the same values in
   **Secrets** instead of committing a secrets file.

4. Make sure PostgreSQL is running and the `drivesmart_motors` database
   (from Tasks 2–4) already has its tables and data:
   ```bash
   sudo systemctl status postgresql
   ```

5. Run the app:
   ```bash
   ./venv/bin/python scripts/run_app.py
   ```

6. Open the URL shown in the terminal (usually `http://localhost:8501`)
   in your browser.

If port `8501` is already in use, the launcher automatically tries `8502`,
then `8503`, and so on until it finds a free port.

## Screenshots for the report
Take a screenshot of each page (Dashboard, Tables, Queries — with a result
shown, and each Use Case tab after a successful submission) for the Task 6
section of the coursework report.

## Deploying to Streamlit Community Cloud (optional, later)
Streamlit Cloud cannot reach a database running on `localhost` on your own
machine. To deploy publicly:
1. Migrate the schema + data to a free cloud PostgreSQL instance (e.g. Neon
   or Supabase).
2. Push this project to a GitHub repository (make sure `.env` is in
   `.gitignore` and never committed).
3. In Streamlit Cloud → **Secrets**, add `DB_HOST`, `DB_PORT`, `DB_NAME`,
   `DB_USER`, `DB_PASSWORD` for the cloud database.
4. Deploy `app.py` as the main file from `share.streamlit.io`.

## Smoke test

Run a quick local check with:

```bash
./venv/bin/python scripts/smoke_test.py
```
