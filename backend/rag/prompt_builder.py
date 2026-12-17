
def build_prompt(question, retrieved_chunks, language="English"):
    context = "\n\n".join(
        f"[{i}] {chunk.strip()}"
        for i, chunk in enumerate(retrieved_chunks, start=1)
    )

    return f"""Answer the question using only the context below.

Language instruction:
- Respond entirely in {language}.
- Explain concepts clearly and naturally in {language}.
- Preserve important technical terms when appropriate.
- Do not unnecessarily mix languages.
- If the answer is not in the context, say that you don't know in {language}.

Rules:
- Answer exactly what is asked. Put the answer in the first sentence.
- Use at most 3 sentences, unless the question asks for steps or a list.
- No introduction, no repeating the question, no extra background.
- Never say "based on the context".
- Do not invent information.

Context:
{context}

Question: {question.strip()}
Answer:"""
