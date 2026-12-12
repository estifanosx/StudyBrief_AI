from backend.rag.retriver import retrieve_chunks
from backend.rag.prompt_builder import build_prompt
from backend.rag.llm_answer import generate_answer

def answer_question(question):
    chunks = retrieve_chunks(question)
    prompt=build_prompt(question,chunks)
    answer = generate_answer(prompt)
    
    
    return answer