from reportlab.pdfgen import canvas
from PyPDF2 import PdfReader, PdfWriter
import pandas as pd
import io, os

TEMPLATE = "certificate_template (1).pdf"
DATA = "participants.xlsx"
OUT = "Certificates"

os.makedirs(OUT, exist_ok=True)

df = pd.read_excel(DATA)
template_pdf = PdfReader(TEMPLATE)
page_width = float(template_pdf.pages[0].mediabox.width)
page_height = float(template_pdf.pages[0].mediabox.height)

FIELDS = {
    "Student": {"x": 0.5, "y": 0.55, "size": 36},
    "Course":  {"x": 0.5, "y": 0.48, "size": 22},
    "Date":    {"x": 0.8, "y": 0.15, "size": 14}
}

for _, row in df.iterrows():
    packet = io.BytesIO()
    c = canvas.Canvas(packet, pagesize=(page_width, page_height))

    for col, cfg in FIELDS.items():
        if col not in row:
            continue

        x = page_width * cfg["x"]
        y = page_height * cfg["y"]

        c.setFont("Helvetica-Bold", cfg["size"])
        c.drawCentredString(x, y, str(row[col]))

    c.save()
    packet.seek(0)

    overlay = PdfReader(packet)
    base = PdfReader(TEMPLATE)
    page = base.pages[0]
    page.merge_page(overlay.pages[0])

    writer = PdfWriter()
    writer.add_page(page)

    name = str(row[df.columns[0]]).replace(" ", "_")
    with open(f"{OUT}/{name}_certificate.pdf", "wb") as f:
        writer.write(f)

print("✅ Certificates generated correctly")

