from fastapi import FastAPI
from backend.routes.upload import router as upload_document
from backend.routes.question import router as ask_question
from backend.routes.agent import router as agent_router
app = FastAPI()
app.include_router(upload_document)
app.include_router(ask_question)
app.include_router(agent_router)
@app.get('/')
def home():
  return  {"message": "welcome to studyBrief-Ai"}
    