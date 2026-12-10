from pathlib import Path
from pypdf import PdfReader
from docx import Document


def extract_resume_text(file_path: str) -> str:
    """Extracts plain text from a PDF or DOCX resume."""
    path = Path(file_path)
    ext = path.suffix.lower()

    if ext == ".pdf":
        reader = PdfReader(str(path))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages).strip()

    elif ext == ".docx":
        doc = Document(str(path))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        # Also extract text inside tables (common in modern resume templates)
        for table in doc.tables:
            for row in table.rows:
                row_text = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if row_text:
                    paragraphs.append(" | ".join(row_text))
        return "\n".join(paragraphs).strip()

    elif ext == ".txt":
        return path.read_text(encoding="utf-8").strip()

    else:
        raise ValueError(f"Unsupported file format: {ext}. Please upload a PDF, DOCX, or TXT file.")