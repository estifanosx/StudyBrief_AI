from fastapi import FastAPI
from backend.routes.upload import router as upload_document
app = FastAPI()
app.include_router(upload_document)
@app.get('/')
def home():
  return  {"message": "welcome to studyBrief-Ai"}
    