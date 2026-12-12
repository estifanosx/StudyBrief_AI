from backend.rag.prompt_builder import build_prompt
from openai import OpenAI
import os
from dotenv import load_dotenv
load_dotenv()

api_key =os.getenv("OPENROUTER_API_KEY")
llm_model = os.getenv("LLM_MODEL")

if not api_key:
    raise ValueError("OpenRouter API key is missing")

if not llm_model:
    raise ValueError("LLM model is missing")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key =api_key
)

def generate_answer(prompt):
    response = client.chat.completions.create(
        model=llm_model,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0
    )

    answer = response.choices[0].message.content

    return answer