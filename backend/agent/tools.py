
from langchain.tools import tool
from backend.rag.retriver import retrieve_chunks


def create_search_documents_tool(user_id: int):

    @tool
    def search_documents(question: str):
        """Search the authenticated user's uploaded study documents."""
        return retrieve_chunks(question, user_id)

    return search_documents
