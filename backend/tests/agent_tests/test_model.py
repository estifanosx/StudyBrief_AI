from backend.agent.model import llm

response = llm.invoke("Explain what a database is in one sentence.")

print(response.content)