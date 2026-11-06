from docx import Document
import sys

doc = Document("c:/xampp/htdocs/GDS.py/templates/site_survey_template.docx")

print("--- Paragraphs ---")
for i, p in enumerate(doc.paragraphs):
    if "${" in p.text or "fecha" in p.text or "elaboro" in p.text or "titulo" in p.text:
        print(f"P {i}: {p.text}")

print("--- Tables ---")
for i, t in enumerate(doc.tables):
    print(f"Table {i} size: {len(t.rows)}x{len(t.columns)}")
    for r_idx, row in enumerate(t.rows):
        for c_idx, cell in enumerate(row.cells):
            if "${" in cell.text:
                print(f"  T {i} [{r_idx},{c_idx}]: {cell.text}")
