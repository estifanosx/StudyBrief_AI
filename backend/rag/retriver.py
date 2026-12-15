from backend.rag.embedding import generate_embedding
from backend.rag.vector_db import collection
def retrieve_chunks(question):
    question_embedding = generate_embedding([question])

    results = collection.query(
        query_embeddings=question_embedding,
        n_results=3
    )

    print("RETRIEVED DOCUMENTS:")
    for index, document in enumerate(results["documents"][0]):
        print(f"\nChunk {index + 1}:")
        print(document)

    print("\nMETADATA:")
    print(results["metadatas"][0])

    return results["documents"][0]