def build_prompt(question, retrieved_chunks):
    context = "\n\n".join(
        f"[{i}] {chunk.strip()}"
        for i, chunk in enumerate(retrieved_chunks, start=1)
    )

    return f"""Answer the question using only the context below.

Rules:
- Answer exactly what is asked. Put the answer in the first sentence.
- Use at most 3 sentences, unless the question asks for steps or a list.
- No introduction, no repeating the question, no extra background.
- Never say "based on the context".
- If the answer is not in the context, reply only: I don't know.

Context:
{context}

Question: {question.strip()}
Answer:"""