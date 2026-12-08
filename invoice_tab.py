import io
import re
from datetime import datetime

import pandas as pd
import pdfplumber
import streamlit as st

MONEY = re.compile(r"[-+]?\s?(?:QAR|USD|EUR|GBP|\$|\u20ac|\u00a3)?\s?\d[\d,]*\.?\d{0,2}", re.I)

SUBTOTAL_LABEL = re.compile(r"sub\s*-?\s*total", re.I)
TAX_LABEL = re.compile(r"\b(?:vat|tax|gst)\b", re.I)
TOTAL_LABEL = re.compile(r"(?<!sub)\b(?:grand\s+)?total\b|\bamount\s+due\b|\btotal\s+due\b|\bbalance\s+due\b", re.I)

HEADER_WORDS = re.compile(r"invoice|receipt|tax invoice|bill|statement", re.I)


def _to_float(value):
    cleaned = re.sub(r"[^\d.\-]", "", value)
    try:
        return round(float(cleaned), 2)
    except ValueError:
        return None


def _amount_for(lines, label):
    for line in reversed(lines):
        if label.search(line):
            numbers = MONEY.findall(line)
            if numbers:
                return _to_float(numbers[-1])
    return None


def _first_value(text, pattern):
    match = re.search(pattern, text, re.I)
    return match.group(1).strip() if match else ""


def _clean_date(value):
    value = value.strip()
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y",
                "%d/%m/%y", "%d-%m-%y", "%m/%d/%Y", "%b %d, %Y", "%d %b %Y"):
        try:
            return datetime.strptime(value, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return value


def _supplier(lines):
    for line in lines:
        low = line.lower()
        if HEADER_WORDS.search(low):
            continue
        if re.search(r"\d", line):
            continue
        if low.startswith(("bill to", "customer", "account", "phone", "email")):
            continue
        if 2 <= len(line) <= 60:
            return line
    return ""


def parse_invoice(text):
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    joined = "\n".join(lines)

    invoice_no = _first_value(
        joined,
        r"(?:invoice\s*(?:no\.?|number|#)|inv(?:oice)?\s*#)\s*[:#]?\s*([A-Z0-9][A-Z0-9\-/]*)",
    )
    date = _first_value(
        joined,
        r"(?:(?:invoice|bill)\s*)?date\s*[:#]?\s*(\d{1,4}[./-]\d{1,2}[./-]\d{1,4})",
    )
    subtotal = _amount_for(lines, SUBTOTAL_LABEL)
    tax = _amount_for(lines, TAX_LABEL)
    total = _amount_for(lines, TOTAL_LABEL)
    if total is None and subtotal is not None and tax is not None:
        total = round(subtotal + tax, 2)

    return {
        "supplier": _supplier(lines),
        "invoice_no": invoice_no,
        "date": _clean_date(date) if date else "",
        "subtotal": subtotal,
        "tax": tax,
        "total": total,
    }


def _extract_pdf(data):
    parts = []
    with pdfplumber.open(io.BytesIO(data)) as pdf:
        for page in pdf.pages:
            parts.append(page.extract_text() or "")
    return "\n".join(parts)


def render():
    st.subheader("Invoice PDFs to Excel")
    st.caption(
        "Upload one or more invoice PDFs that contain selectable text (not scans or photos). "
        "Files are processed in memory and never saved."
    )
    uploaded = st.file_uploader(
        "Invoice PDFs", type="pdf", accept_multiple_files=True, key="inv_upload"
    )
    if not uploaded:
        return

    rows = []
    skipped = []
    for file in uploaded:
        try:
            text = _extract_pdf(file.getvalue())
        except Exception as exc:  # corrupt or password-protected PDF
            skipped.append((file.name, f"could not read: {exc}"))
            continue
        if len(text.strip()) < 10:
            skipped.append((file.name, "no selectable text (probably a scan)"))
            continue

        parsed = parse_invoice(text)
        parsed["file"] = file.name
        if not parsed["supplier"] and not parsed["total"]:
            skipped.append((file.name, "no supplier or total found"))
            continue
        rows.append(parsed)

    for name, reason in skipped:
        st.warning(f"Skipped {name}: {reason}")

    if not rows:
        st.error("No invoices could be read. Try PDFs that contain selectable text.")
        return

    invoices = pd.DataFrame(rows)[
        ["file", "supplier", "invoice_no", "date", "subtotal", "tax", "total"]
    ]

    m1, m2, m3 = st.columns(3)
    m1.metric("Invoices read", len(invoices))
    m2.metric("Total (all invoices)", f"{invoices['total'].fillna(0).sum():,.2f}")
    m3.metric("Tax (all invoices)", f"{invoices['tax'].fillna(0).sum():,.2f}")

    display = invoices.copy()
    for column in ("subtotal", "tax", "total"):
        display[column] = display[column].map(
            lambda value: "" if pd.isna(value) else f"{value:.2f}"
        )
    st.dataframe(display, hide_index=True)
    st.caption("Check the rows before using them: layouts vary, so a field can be missed.")

    summary = pd.DataFrame(
        {
            "metric": ["invoices", "total", "tax"],
            "value": [
                len(invoices),
                round(invoices["total"].fillna(0).sum(), 2),
                round(invoices["tax"].fillna(0).sum(), 2),
            ],
        }
    )

    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        invoices.to_excel(writer, sheet_name="Invoices", index=False)
        summary.to_excel(writer, sheet_name="Summary", index=False)
    st.download_button(
        "Download Excel report",
        data=buffer.getvalue(),
        file_name="invoices.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        key="inv_download",
    )
