# Small Business Tools

**Live demo:** https://small-business-tools.streamlit.app/

Free tools that turn messy business files into clean reports. Files are processed in memory and never saved.

## Tools
- **Bank Statement:** upload a CSV, get spending sorted into categories with monthly totals and an Excel report
- **WhatsApp Orders:** coming soon
- **Invoices:** coming soon

## Run it locally

    pip install -r requirements.txt
    python -m streamlit run app.py

A sample file is included: `statement.csv` (fake data made by `make_statement.py`).

## Built with
Python, pandas, Streamlit, openpyxl

## Need a custom version for your business?
I adapt these tools to your own files and formats. Contact me through my Fiverr or Upwork profile.

## Screenshots

![Upload and totals](screenshots/app-1.png)

![Spending by category](screenshots/app-2.png)

![Transactions and download](screenshots/app-3.png)

