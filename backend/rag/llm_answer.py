from backend.rag.prompt_builder import build_prompt
from openai import OpenAI
import os
from dotenv import load_dotenv
api_key =os.getenv("OPENROUTER_API_KEY")
llama_model = os.getenv("LLAMA_MODEL")
load_dotenv()