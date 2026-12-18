from backend.rag.answer_pipline import answer_question

question = "What are the four core pillars of an AI agent?"

answer = answer_question(question)

print("\nQUESTION:")
print(question)

print("\nANSWER:")
print(answer)