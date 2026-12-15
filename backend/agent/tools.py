from langchain.tools import tool
from backend.rag.retriver import retrieve_chunks


@tool
def search_documents(question: str):
    """Search uploaded study documents for information relevant to the user's question."""
    return retrieve_chunks(question)