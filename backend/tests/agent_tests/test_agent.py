
from unittest.mock import MagicMock

import backend.agent.agent as agent_module


def test_create_study_agent_uses_user_specific_tool(monkeypatch):
    test_user_id = 1
    fake_tool = MagicMock(name="fake_search_tool")
    fake_agent = MagicMock(name="fake_agent")

    def fake_create_search_tool(user_id):
        assert user_id == test_user_id
        return fake_tool

    def fake_create_agent(**kwargs):
        assert kwargs["model"] is agent_module.llm
        assert kwargs["tools"] == [fake_tool]
        assert isinstance(kwargs["system_prompt"], str)
        assert kwargs["system_prompt"].strip()
        return fake_agent

    monkeypatch.setattr(
        agent_module,
        "create_search_documents_tool",
        fake_create_search_tool,
    )
    monkeypatch.setattr(
        agent_module,
        "create_agent",
        fake_create_agent,
    )

    result = agent_module.create_study_agent(test_user_id)

    assert result is fake_agent
