
from backend.rag.retriver import retrieve_chunks
from backend.rag.prompt_builder import build_prompt
from backend.rag.llm_answer import generate_answer


def answer_question(question, user_id, language="English"):
    chunks = retrieve_chunks(question, user_id)

    if not chunks:
        if language == "Amharic":
            return "ይቅርታ፣ በተጫኑት ሰነዶች ውስጥ ተዛማጅ መረጃ አላገኘሁም።"

        if language == "Afaan Oromo":
            return "Dhiifama, sanadoota keessan keessatti odeeffannoo barbaachisaa hin arganne."

        return "I don't know. I couldn't find relevant information in your uploaded documents."

    prompt = build_prompt(question, chunks, language)
    answer = generate_answer(prompt)

    return answer
