import fitz
from datetime import datetime

def format_value(key, value):
    if "date" in key:
        if hasattr(value, "strftime"):
            return value.strftime("%d %b %Y")
        return str(value)
    if "name" in key:
        return str(value).title()
    return str(value)

def generate_certificate(template_path, output_path, data, placeholders):
    doc = fitz.open(template_path)
    page = doc[0]

    for key, meta in placeholders.items():
        if key not in data:
            continue

        value = format_value(key, data[key])
        rect = meta["rect"]
        font_size = meta["font_size"]

        # Measure text width
        text_length = fitz.get_text_length(
            value,
            fontsize=font_size,
            fontname="helv"
        )

        # Auto-center text
        x = rect.x0 + (rect.width - text_length) / 2
        y = rect.y1 - 2

        # Remove placeholder
        page.add_redact_annot(rect, fill=(1, 1, 1))
        page.apply_redactions()

        # Insert clean text
        page.insert_text(
            (x, y),
            value,
            fontsize=font_size,
            fontname="helv",
            color=(0, 0, 0)
        )

    doc.save(output_path)
    doc.close()
