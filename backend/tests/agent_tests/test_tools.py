# from backend.agent.tools import search_documents

# result = search_documents.invoke({
#     "question": "What is database normalization?"
# })

# print(result)
from backend.agent.tools import search_documents

result = search_documents.invoke({
    "question": "What are the four core pillars of AI agents?"
})

for i, chunk in enumerate(result, start=1):
    print(f"\nCHUNK {i}:")
    print(chunk)