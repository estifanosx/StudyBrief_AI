from backend.rag.prompt_builder import build_prompt

question = "What is AI used for?"

chunks = [
    "AI stands for Artificial Intelligence.",
    "It is used to automate tasks and make life easier."
]

result = build_prompt(question, chunks)
print(result)