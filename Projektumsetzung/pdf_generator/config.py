import os
from dotenv import load_dotenv

load_dotenv()

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
OUTPUT_DIR = os.getenv("OUTPUT_DIR", "reports/")
TEMPLATE_DIR = os.getenv("TEMPLATE_DIR", "templates/")

# PDF-Einstellungen
PDF_SETTINGS = {
    'page_width': 210,  # A4 width in mm
    'page_height': 297,  # A4 height in mm
    'margin': 20,  # Margin in mm
    'font_size': 10,
    'title_font_size': 16,
    'header_font_size': 12
}
