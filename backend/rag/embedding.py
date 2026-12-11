
import os
from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()


api_key = os.getenv("OPENROUTER_API_KEY")
embedding_model = os.getenv("EMBEDDING_MODEL")


if not api_key:
    raise ValueError("OpenRouter API key is missing")

if not embedding_model:
    raise ValueError("Embedding model is missing")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key
)


   
def generate_embedding(chunks):
    if not chunks:
        return []

    response = client.embeddings.create(
        model=embedding_model,
        input=chunks
    )

    embeddings = []

    for item in response.data:
        embeddings.append(item.embedding)

    return embeddings