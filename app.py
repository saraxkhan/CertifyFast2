import os
import io
import zipfile
from flask import Flask, request, send_file
import pandas as pd
from PyPDF2 import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import reportlab.rl_config

# --- Configuration ---
UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "output/certificates"
ALLOWED_EXTENSIONS = {'csv', 'xlsx', 'xls', 'pdf'}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

app = Flask(__name__)

# --- Utility Functions ---
def allowed_file(filename, allowed_exts):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_exts

def read_csv_autoencoding(path):
    for enc in ['utf-8', 'latin1', 'cp1252']:
        try:
            return pd.read_csv(path, encoding=enc)
        except:
            continue
    raise Exception("Cannot read CSV file due to encoding issues.")

# --- Dynamic certificate generation ---
def generate_certificate(template_path, participant_data, output_path):
    # Load template PDF
    template_pdf = PdfReader(open(template_path, "rb"))
    page = template_pdf.pages[0]

    # Create overlay PDF
    packet = io.BytesIO()
    width, height = letter
    c = canvas.Canvas(packet, pagesize=(width*2, height*2))

    reportlab.rl_config.warnOnMissingFontGlyphs = 0
    pdfmetrics.registerFont(TTFont('VeraBd', 'VeraBd.ttf'))
    pdfmetrics.registerFont(TTFont('Vera', 'Vera.ttf'))
    pdfmetrics.registerFont(TTFont('VeraBI', 'VeraBI.ttf'))

    # --- Dynamic placement ---
    num_fields = len(participant_data.index)
    x_center = width  # center horizontally
    y_start = height - 100  # start near top
    y_step = max((height - 100) // (num_fields + 1), 30)  # spacing between fields

    fonts = ['VeraBd', 'Vera', 'VeraBI']
    sizes = [max(16, min(50, 300 // num_fields))] * num_fields  # adaptive size
    colors = [(0.54,0.47,0.16)] * num_fields  # golden color

    for i, col_name in enumerate(participant_data.index):
        value = str(participant_data[col_name])
        font = fonts[i % len(fonts)]
        size = sizes[i]
        color = colors[i]

        c.setFillColorRGB(*color)
        c.setFont(font, size)
        c.drawCentredString(x_center, y_start - i*y_step, value)

    c.save()
    packet.seek(0)

    # Merge overlay onto template
    new_pdf = PdfReader(packet)
    page.merge_page(new_pdf.pages[0])

    # Save final PDF
    output = PdfWriter()
    output.add_page(page)
    with open(output_path, "wb") as f:
        output.write(f)

# --- Flask Routes ---
@app.route("/", methods=["GET", "POST"])
def upload():
    if request.method == "POST":
        csv_file = request.files.get("csv_file")
        template_file = request.files.get("template_file")

        # Validation
        if not csv_file or not allowed_file(csv_file.filename, {'csv','xlsx','xls'}):
            return "Invalid participant file type!"
        if not template_file or not allowed_file(template_file.filename, {'pdf'}):
            return "Invalid template file type!"

        # Save uploaded files
        csv_path = os.path.join(UPLOAD_FOLDER, csv_file.filename)
        template_path = os.path.join(UPLOAD_FOLDER, template_file.filename)
        csv_file.save(csv_path)
        template_file.save(template_path)

        # Read participants
        ext = csv_file.filename.rsplit('.', 1)[1].lower()
        if ext == 'csv':
            df = read_csv_autoencoding(csv_path)
        else:
            df = pd.read_excel(csv_path)

        if df.empty:
            return "Participant file is empty!"

        # Use first column for filenames safely
        first_col = df.columns[0]

        # Generate certificates and zip them
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, "w") as zipf:
            for idx, row in df.iterrows():
                name_safe = str(row[first_col]).replace(" ", "_").strip()
                output_file = os.path.join(OUTPUT_FOLDER, f"{name_safe}_certificate.pdf")
                generate_certificate(template_path, row, output_file)
                zipf.write(output_file, arcname=f"{name_safe}_certificate.pdf")

        zip_buffer.seek(0)
        return send_file(
            zip_buffer,
            mimetype='application/zip',
            as_attachment=True,
            download_name='certificates.zip'
        )

    # GET method: show upload form
    return """
    <h1>Bulk Certificate Generator</h1>
    <form method="post" enctype="multipart/form-data">
      CSV/Excel File: <input type="file" name="csv_file"><br><br>
      Certificate Template (PDF): <input type="file" name="template_file"><br><br>
      <input type="submit" value="Generate Certificates">
    </form>
    """

if __name__ == "__main__":
    app.run(debug=True, port=5001)





