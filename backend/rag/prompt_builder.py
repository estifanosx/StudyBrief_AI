def build_prompt(question, retrieved_chunks, language="English"):
    """
    Build a prompt for the RAG system using retrieved document chunks.

    Args:
        question (str): User's question.
        retrieved_chunks (list): Retrieved document chunks.
        language (str): Language for the AI response.

    Returns:
        str: Formatted prompt for the LLM.
    """

    # Validate question
    if not isinstance(question, str):
        raise TypeError("question must be a string")

    if not question.strip():
        raise ValueError("question cannot be empty")

    # Validate retrieved chunks
    if not isinstance(retrieved_chunks, (list, tuple)):
        raise TypeError("retrieved_chunks must be a list or tuple")

    if any(not isinstance(chunk, str) for chunk in retrieved_chunks):
        raise TypeError("every retrieved chunk must be a string")

    # Validate language
    if not isinstance(language, str):
        raise TypeError("language must be a string")

    if not language.strip():
        raise ValueError("language cannot be empty")

    # Remove empty chunks
    valid_chunks = [
        chunk.strip()
        for chunk in retrieved_chunks
        if chunk.strip()
    ]

    # Build numbered context
    context = "\n\n".join(
        f"[{i}] {chunk}"
        for i, chunk in enumerate(valid_chunks, start=1)
    )

    # Handle empty retrieval results
    if not context:
        context = "No relevant context was retrieved."

    # Build original RAG prompt
    return f"""Answer the question using only the context below.

Language instruction:
- Respond entirely in {language.strip()}.
- Explain concepts clearly and naturally in {language.strip()}.
- Preserve important technical terms when appropriate.
- Do not unnecessarily mix languages.
- If the answer is not in the context, say that you don't know in {language.strip()}.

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
