import re
from docx import Document
from docx.shared import Pt, RGBColor


def markdown_to_docx(markdown_text: str, output_path: str) -> str:
    """Converts basic Markdown resume output into a clean, ATS-friendly DOCX file."""
    doc = Document()

    # Set clean default font
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(10.5)

    for raw_line in markdown_text.splitlines():
        line = raw_line.strip()
        if not line:
            continue

        # Candidate Name (# Heading)
        if line.startswith("# "):
            p = doc.add_heading(line[2:].strip(), level=0)
            p.runs[0].font.color.rgb = RGBColor(20, 40, 80)

        # Section Headers (## Heading)
        elif line.startswith("## "):
            p = doc.add_heading(line[3:].strip().upper(), level=1)
            p.runs[0].font.size = Pt(12)
            p.runs[0].font.color.rgb = RGBColor(20, 40, 80)

        # Sub-headers / Job Titles (### Heading)
        elif line.startswith("### "):
            p = doc.add_heading(line[4:].strip(), level=2)
            p.runs[0].font.size = Pt(11)

        # Bullet points
        elif line.startswith("- ") or line.startswith("* "):
            clean_bullet = re.sub(r"\*\*(.*?)\*\*", r"\1", line[2:].strip())
            doc.add_paragraph(clean_bullet, style="List Bullet")

        # Standard paragraph (strip bold markdown markers)
        else:
            p = doc.add_paragraph()
            parts = re.split(r"(\*\*.*?\*\*)", line)
            for part in parts:
                if part.startswith("**") and part.endswith("**"):
                    run = p.add_run(part[2:-2])
                    run.bold = True
                else:
                    p.add_run(part)

    doc.save(output_path)
    return output_path