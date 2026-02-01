import os
import zipfile
from flask import Flask, render_template, request, send_file
from utils.data_loader import load_data
from utils.placeholder_extractor import extract_placeholders
from utils.certificate_generator import generate_certificate

app = Flask(__name__)

UPLOADS = "uploads"
OUTPUT = "output"
os.makedirs(UPLOADS, exist_ok=True)
os.makedirs(OUTPUT, exist_ok=True)

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        template = request.files["template"]
        datafile = request.files["data"]

        template_path = os.path.join(UPLOADS, template.filename)
        data_path = os.path.join(UPLOADS, datafile.filename)

        template.save(template_path)
        datafile.save(data_path)

        df = load_data(data_path)
        placeholders = extract_placeholders(template_path)

        zip_path = os.path.join(OUTPUT, "certificates.zip")
        with zipfile.ZipFile(zip_path, "w") as zipf:
            for _, row in df.iterrows():
                data = {col.lower(): row[col] for col in df.columns}
                name = data.get("name", "certificate")
                out_pdf = os.path.join(OUTPUT, f"{name}.pdf")

                generate_certificate(
                    template_path,
                    out_pdf,
                    data,
                    placeholders
                )

                zipf.write(out_pdf, arcname=f"{name}.pdf")

        return send_file(zip_path, as_attachment=True)

    return render_template("index.html")

if __name__ == "__main__":
    app.run(port=5001, debug=True)


















