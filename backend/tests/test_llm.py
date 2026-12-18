from backend.rag.llm_answer import generate_answer
prompt = "What is artificial intelligence?"

answer = generate_answer(prompt)

print(answer)