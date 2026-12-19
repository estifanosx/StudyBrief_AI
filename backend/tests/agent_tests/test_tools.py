
import backend.agent.tools as tools_module


def test_search_documents_tool_retrieves_user_documents(monkeypatch):
    test_user_id = 1
    question = "What are the four core pillars of AI agents?"

    expected_chunks = [
        "First retrieved document chunk.",
        "Second retrieved document chunk.",
    ]

    def fake_retrieve_chunks(received_question, received_user_id):
        assert received_question == question
        assert received_user_id == test_user_id
        return expected_chunks

    monkeypatch.setattr(
        tools_module,
        "retrieve_chunks",
        fake_retrieve_chunks,
    )

    search_documents = tools_module.create_search_documents_tool(
        test_user_id
    )

    result = search_documents.invoke({"question": question})

    assert result == expected_chunks
