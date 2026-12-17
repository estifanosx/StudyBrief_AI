
from backend.rag.embedding import generate_embedding
from backend.rag.vector_db import collection


def retrieve_chunks(question, user_id):
    question_embedding = generate_embedding([question])

    results = collection.query(
        query_embeddings=question_embedding,
        n_results=3,
        where={"user_id": user_id}
    )

    documents = results["documents"][0] if results["documents"] else []

    print("RETRIEVED DOCUMENTS:")
    for index, document in enumerate(documents):
        print(f"\nChunk {index + 1}:")
        print(document)

    return documents
