# Small Business Tools

**Live demo:** https://small-business-tools.streamlit.app/

Free tools that turn messy business files into clean reports. Files are processed in memory and never saved.

## Tools
- **Bank Statement:** upload a CSV, get spending sorted into categories with monthly totals and an Excel report
- **WhatsApp Orders:** upload an exported chat, get an order sheet with totals per item and per customer
- **Invoices:** upload invoice PDFs with selectable text, get one Excel table with supplier, date, tax and total

## Run it locally

    pip install -r requirements.txt
    python -m streamlit run app.py

A sample file is included for each tool: `statement.csv` (made by `make_statement.py`),
`whatsapp_chat.txt` (made by `make_chat.py`) and `invoice_1.pdf` to `invoice_3.pdf`
(made by `make_invoices.py`).

## Built with
Python, pandas, Streamlit, openpyxl, pdfplumber

## Need a custom version for your business?
I adapt these tools to your own files and formats. Contact me through my Fiverr or Upwork profile.

## Screenshots

![Bank statement totals and tables](screenshots/app-1.png)

![Spending by category and by month](screenshots/app-2.png)

![Transactions and Excel download](screenshots/app-3.png)

![WhatsApp orders to order sheet](screenshots/whatsapp.png)

![Invoice PDFs to Excel](screenshots/invoices.png)

