from fastapi import FastAPI
from backend.routes.upload import router as upload_document
from backend.routes.question import router as ask_question
app = FastAPI()
app.include_router(upload_document)
app.include_router(ask_question)
@app.get('/')
def home():
  return  {"message": "welcome to studyBrief-Ai"}
    