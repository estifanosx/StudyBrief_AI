def build_prompt(question,retrived_chunks):
    context ='\n' .join(retrived_chunks)
    prompt = f"""
        Instruction:
        Answer using only the provided context.
        If the answer is not in the context, say you don't know.

        Context:
        {context}

        Question:
        {question}
        """
    return prompt