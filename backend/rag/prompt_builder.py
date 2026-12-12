def build_prompt(question,retrived_chunks):
    context ='\n' .join(retrived_chunks)
    prompt = f"""
       Instruction:
        Answer the user's question using the provided context.
        You may paraphrase and explain information from the context.
        If the context does not contain enough information to answer,
        say "I don't know."

        Context:
        {context}

        Question:
        {question}
        """
    return prompt