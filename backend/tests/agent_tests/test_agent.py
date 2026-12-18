
from backend.agent.agent import agent

response = agent.invoke({
    "messages": [
        {
            "role": "user",
            "content": "What are the four core pillars of an AI agent?"
        }
    ]
})

print("\nAGENT RESPONSE:")
print(response["messages"][-1].content)


print("\nAGENT EXECUTION TRACE:")

for message in response["messages"]:
    print("\nMessage type:", type(message).__name__)

    if hasattr(message, "tool_calls") and message.tool_calls:
        print("TOOLS CALLED:", message.tool_calls)

    if hasattr(message, "name") and message.name:
        print("TOOL NAME:", message.name)

    print("CONTENT:", message.content)
