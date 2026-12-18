from fastapi import APIRouter, Depends

from backend.auth.dependencies import get_current_user
from backend.auth.model import User
from backend.rag.vector_db import collection

router = APIRouter()


@router.get("/documents")
def get_documents(
    current_user: User = Depends(get_current_user)
):
    results = collection.get(
        where={"user_id": current_user.id},
        include=["metadatas"]
    )

    filenames = {
        metadata["filename"]
        for metadata in (results.get("metadatas") or [])
        if metadata and metadata.get("filename")
    }

    return {
        "documents": [
            {"name": filename}
            for filename in sorted(filenames)
        ]
    }
