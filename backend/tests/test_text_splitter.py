from backend.rag.text_splitter import text_extracter

text = "Python is a programming language used to develop RAG systems and it is use full for ai development"

chunks = text_extracter(text)

for index, chunk in enumerate(chunks, start=1):
    print(f"Chunk {index}: {chunk}")
