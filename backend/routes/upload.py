import shutil
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from fastapi.concurrency import run_in_threadpool

from backend.rag.upload_pipeline import upload_pdf
from backend.auth.dependencies import get_current_user
from backend.auth.model import User

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

MAX_UPLOAD_BYTES = 20 * 1024 * 1024  # 20 MB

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

    # Read at most the limit plus one byte, so a huge upload cannot fill memory.
    file_content = await file.read(MAX_UPLOAD_BYTES + 1)

    if len(file_content) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail="PDF is too large (maximum 20 MB)."
        )

    if not file_content.startswith(b"%PDF"):
        raise HTTPException(
            status_code=400,
            detail="The file is not a valid PDF."
        )

    filename = Path(file.filename).name

    # The PDF is only needed while its text is extracted. The chunks and
    # embeddings stored in ChromaDB are what the app uses afterwards.
    # A private folder per request keeps the original file name (which
    # upload_pdf stores as metadata) and avoids collisions between users
    # or between two simultaneous uploads of the same name.
    work_dir = UPLOAD_DIR / str(current_user.id) / uuid4().hex
    file_path = work_dir / filename

    try:
        work_dir.mkdir(parents=True, exist_ok=True)
        file_path.write_bytes(file_content)

        # upload_pdf is slow and blocking, so run it off the event loop.
        result = await run_in_threadpool(
            upload_pdf,
            file_path,
            current_user.id
        )

    finally:
        # Always remove the temporary copy, even if processing failed.
        shutil.rmtree(work_dir, ignore_errors=True)

    return {
        "filename": filename,
        "message": "PDF uploaded and processed successfully",
        "result": result
    }
