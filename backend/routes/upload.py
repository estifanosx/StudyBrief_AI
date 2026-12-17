
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from pathlib import Path

from backend.rag.upload_pipeline import upload_pdf
from backend.auth.dependencies import get_current_user
from backend.auth.model import User

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

router = APIRouter()


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    if not file.filename or Path(file.filename).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    file_content = await file.read()

    filename = Path(file.filename).name
    file_path = UPLOAD_DIR / filename

    file_path.write_bytes(file_content)

    result = upload_pdf(file_path, current_user.id)

    return {
        "filename": filename,
        "message": "PDF uploaded and processed successfully",
        "result": result
    }
