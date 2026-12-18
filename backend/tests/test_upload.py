from backend.rag.upload_pipeline import upload_pdf
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

pdf_path = BASE_DIR / "uploads" / "database_system.pdf"

result = upload_pdf(pdf_path)

print(result)