"""Convert the actual UART traceability workbook to a native Word report."""
from pathlib import Path
from openpyxl import load_workbook
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

SOURCE = Path("Rapport_Cocotb.xlsx")
TARGET = Path("Rapport_Cocotb.docx")

def rows(book, name):
    return list(book[name].values)

def add_table(doc, data, widths):
    table = doc.add_table(rows=0, cols=len(widths))
    table.style = "Table Grid"
    table.autofit = False
    for col, width in zip(table.columns, widths):
        col.width = Inches(width)
    for index, values in enumerate(data):
        row = table.add_row()
        trpr = row._tr.get_or_add_trPr()
        trpr.append(OxmlElement("w:cantSplit"))
        if index == 0:
            trpr.append(OxmlElement("w:tblHeader"))
        for cell, value, width in zip(row.cells, values, widths):
            cell.width = Inches(width)
            cell.text = "" if value is None else str(value)
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after = Pt(3)
                paragraph.paragraph_format.space_before = Pt(3)
                for run in paragraph.runs:
                    run.font.size = Pt(10)
                    run.bold = index == 0
                    if index == 0:
                        run.font.color.rgb = RGBColor.from_string("FFFFFF")
            if index == 0:
                shading = OxmlElement("w:shd")
                shading.set(qn("w:fill"), "173850")
                cell._tc.get_or_add_tcPr().append(shading)
    return table

def main():
    book = load_workbook(SOURCE, read_only=True, data_only=True)
    plan = rows(book, "Plan et résultats")
    coverage = rows(book, "Couverture")
    latency = rows(book, "Latence TX")
    book.close()
    doc = Document()
    section = doc.sections[0]
    section.page_width, section.page_height = Inches(8.5), Inches(11)
    section.top_margin = section.bottom_margin = Inches(1)
    section.left_margin = section.right_margin = Inches(1)
    for name in ("Normal", "Title", "Heading 1", "Heading 2"):
        style = doc.styles[name]
        style.font.name = "Times New Roman"
        style.font.color.rgb = RGBColor(0,0,0)
        style.font.size = Pt(12 if name == "Normal" else 18 if name == "Title" else 15)
        style.paragraph_format.space_after = Pt(6)
    doc.styles["Normal"].paragraph_format.line_spacing = 1.1
    for border in doc.styles["Title"].element.xpath("./w:pPr/w:pBdr/w:bottom"):
        border.set(qn("w:val"), "nil")
    doc.add_heading("Rapport de vérification AXI4-Lite UART", 0)
    doc.add_paragraph("Rapport généré automatiquement à partir de Rapport_Cocotb.xlsx, lui-même produit depuis les résultats XML et le journal de simulation cocotb.")
    passed = sum(row[3] == "PASS" for row in plan[1:])
    doc.add_paragraph(f"Verdict de traçabilité : {passed}/{len(plan)-1} exigences validées. Les résultats ci-dessous sont les valeurs du classeur source.")
    doc.add_heading("1. Matrice de traçabilité", 1)
    add_table(doc, plan, [0.83, 2.37, 1.28, 0.92, 1.10])
    doc.add_page_break()
    doc.add_heading("2. Couverture fonctionnelle", 1)
    doc.add_paragraph("Couverture des combinaisons sens × classe d’octets, distincte de la couverture de code. Les compteurs représentent les contrôles réussis.")
    add_table(doc, coverage, [0.75, 0.85, 1.15, 1.05, 1.25, 1.45])
    doc.add_heading("3. Latence TX au repos", 1)
    doc.add_paragraph("Mesure entre l’acceptation de l’écriture AXI et le début du bit de départ TX ; aucun seuil de performance imposé.")
    add_table(doc, latency, [0.85, 1.55, 1.65, 2.45])
    doc.save(TARGET)

if __name__ == "__main__":
    main()
