"""Create three fake invoice PDFs with different layouts, for testing the Invoices tab."""

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

W, H = A4


def simple_invoice(path):
    c = canvas.Canvas(path, pagesize=A4)
    c.setFont("Helvetica-Bold", 18)
    c.drawString(50, H - 60, "GREEN LEAF SUPPLIES")
    c.setFont("Helvetica", 10)
    c.drawString(50, H - 76, "12 Market Street, Doha")
    c.drawString(50, H - 90, "Phone: 4444 1234")

    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, H - 140, "INVOICE")
    c.setFont("Helvetica", 10)
    c.drawString(50, H - 160, "Invoice No: INV-1001")
    c.drawString(50, H - 176, "Invoice Date: 2024-03-04")
    c.drawString(50, H - 192, "Bill To: Sweet Corner")

    rows = [
        ("Paper cups (1000)", 24.00),
        ("Coffee beans 1kg", 18.50),
        ("Napkins (500)", 6.75),
    ]
    y = H - 240
    for name, price in rows:
        c.drawString(50, y, name)
        c.drawRightString(520, y, f"{price:.2f}")
        y -= 18

    c.line(50, y - 4, 520, y - 4)
    y -= 24
    c.drawString(50, y, "Subtotal")
    c.drawRightString(520, y, "49.25")
    y -= 18
    c.drawString(50, y, "VAT 8%")
    c.drawRightString(520, y, "3.94")
    y -= 18
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "Total")
    c.drawRightString(520, y, "53.19")
    c.showPage()
    c.save()


def tax_invoice(path):
    c = canvas.Canvas(path, pagesize=A4)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, H - 60, "TAX INVOICE")
    c.setFont("Helvetica", 10)
    c.drawString(50, H - 82, "Blue Harbor Trading LLC")
    c.drawString(50, H - 96, "PO Box 9988, Doha, Qatar")
    c.drawString(50, H - 120, "Invoice #: BH-2201")
    c.drawString(50, H - 136, "Date: 03/06/2024")
    c.drawString(50, H - 152, "Customer: Sweet Corner")

    c.drawString(50, H - 200, "Description")
    c.drawString(400, H - 200, "Amount")
    c.line(50, H - 206, 520, H - 206)

    rows = [
        ("Chocolate bars (box of 24)", 72.00),
        ("Cocoa powder 5kg", 41.20),
    ]
    y = H - 228
    for name, price in rows:
        c.drawString(50, y, name)
        c.drawRightString(520, y, f"{price:.2f}")
        y -= 18

    y -= 10
    c.drawString(50, y, "Subtotal")
    c.drawRightString(520, y, "113.20")
    y -= 18
    c.drawString(50, y, "Tax (10%)")
    c.drawRightString(520, y, "11.32")
    y -= 18
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "Total Due")
    c.drawRightString(520, y, "124.52")
    c.showPage()
    c.save()


def utility_bill(path):
    c = canvas.Canvas(path, pagesize=A4)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, H - 60, "CITY ELECTRICITY")
    c.setFont("Helvetica", 10)
    c.drawString(50, H - 76, "PO Box 100, Doha")
    c.drawString(50, H - 110, "Bill Date: 15/07/2024")
    c.drawString(50, H - 126, "Account Number: 55667788")
    c.drawString(50, H - 142, "Customer: Sweet Corner")

    c.setFont("Helvetica", 11)
    c.drawString(50, H - 200, "Electricity used: 1,420 kWh")
    c.drawString(50, H - 220, "Standing charge: 35.00")

    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, H - 280, "Amount Due: QAR 245.60")
    c.setFont("Helvetica", 10)
    c.drawString(50, H - 298, "VAT: 0.00")
    c.showPage()
    c.save()


if __name__ == "__main__":
    simple_invoice("invoice_1.pdf")
    tax_invoice("invoice_2.pdf")
    utility_bill("invoice_3.pdf")
    print("Created invoice_1.pdf, invoice_2.pdf, invoice_3.pdf")
