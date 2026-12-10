import pymupdf
from pathlib import Path


def extract_text_from_pdf(file_path):
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError("File not found! Please upload a file.")

    if file_path.suffix.lower() != ".pdf":
        raise ValueError("File must be in PDF format.")

    pages = []

    with pymupdf.open(file_path) as pdf:
        for page_number, page in enumerate(pdf, start=1):
            text = page.get_text("text")

            if text.strip():
                pages.append({
                    "page_number": page_number,
                    "text": text.strip()
                })

    return pages


result = extract_text_from_pdf('../../uploads/database_system.pdf')
print(result)