
from fastapi import APIRouter, UploadFile, File
from backend.rag.upload_pipeline import upload_pdf
from pathlib import Path

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

router = APIRouter()

@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    file_content = await file.read()

    file_path = UPLOAD_DIR / file.filename

    file_path.write_bytes(file_content)

    result = upload_pdf(file_path)

    return {
        "filename": file.filename,
        "message": "PDF uploaded and processed successfully",
        "result": result
    }
