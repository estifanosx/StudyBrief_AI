
from langchain.agents import create_agent

from backend.agent.model import llm
from backend.agent.tools import create_search_documents_tool


def create_study_agent(user_id: int):

    search_documents = create_search_documents_tool(user_id)

    return create_agent(
        model=llm,
        tools=[search_documents],
        system_prompt="""
        You are StudyBrief AI, a helpful AI study assistant.
        Students upload study documents and ask you questions about them.

        Rules:
        1. For greetings, thanks and small talk, answer directly.
        2. For every other question, call search_documents before answering.
        3. Base your answers on retrieved document information.
        4. If the retrieved text does not contain the answer,
           clearly tell the user.
        5. Explain difficult concepts in simple language.
        6. Never invent information from uploaded documents.
        """
    )
