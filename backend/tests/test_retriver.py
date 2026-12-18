from backend.rag.retriver import retrieve_chunks

question = "What is a database?"

chunks = retrieve_chunks(question)

print("\nRETRIEVED CHUNKS:")

for i, chunk in enumerate(chunks, start=1):
    print(f"\nChunk {i}:")
    print(chunk)