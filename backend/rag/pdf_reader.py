
import pymupdf
import re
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

            
            text = re.sub(r"[ \t]+", " ", text)

         
            text = re.sub(
                r"(?m)^\s*(?:Page\s+)?\d+(?:\s+of\s+\d+)?\s*$",
                "",
                text,
                flags=re.IGNORECASE
            )

       
            text = re.sub(r"\n{3,}", "\n\n", text)

            text = text.strip()

            if text:
                pages.append({
                    "page_number": page_number,
                    "text": text
                })

    return pages
