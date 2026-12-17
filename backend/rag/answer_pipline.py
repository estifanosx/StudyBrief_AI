
from backend.rag.retriver import retrieve_chunks
from backend.rag.prompt_builder import build_prompt
from backend.rag.llm_answer import generate_answer


def answer_question(question, user_id):
    chunks = retrieve_chunks(question, user_id)

    if not chunks:
        return "I don't know. I couldn't find relevant information in your uploaded documents."

    prompt = build_prompt(question, chunks)
    answer = generate_answer(prompt)

    return answer
