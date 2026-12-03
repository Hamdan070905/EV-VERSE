"""EVVERSE PDF Visual Render
Renders the generated PDF report pages into high-resolution PNG image
so that visual verification of the PDF report can be directly reviewed and included.
"""
import fitz  # PyMuPDF
import os

pdf_path = r"D:\EVVERSE\backend\data\test_report_1.pdf"
out_img = r"D:\EVVERSE\screenshots\07_pdf_engineering_report.png"

if os.path.exists(pdf_path):
    doc = fitz.open(pdf_path)
    page = doc.load_page(0)  # first page
    pix = page.get_pixmap(dpi=150)
    pix.save(out_img)
    print(f"Rendered PDF page 1 to {out_img} (Size: {os.path.getsize(out_img)} bytes)")
else:
    print(f"PDF not found at {pdf_path}")
