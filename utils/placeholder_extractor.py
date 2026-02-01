import fitz
import re

PLACEHOLDER_PATTERN = re.compile(r"\{\{(.*?)\}\}")

def extract_placeholders(pdf_path):
    doc = fitz.open(pdf_path)
    placeholders = {}

    page = doc[0]
    words = page.get_text("words")  # (x0, y0, x1, y1, text)

    for x0, y0, x1, y1, text, *_ in words:
        match = PLACEHOLDER_PATTERN.match(text)
        if match:
            key = match.group(1).lower()
            placeholders[key] = {
                "rect": fitz.Rect(x0, y0, x1, y1),
                "font_size": y1 - y0
            }

    doc.close()
    return placeholders
