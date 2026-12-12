from backend.rag.embedding import generate_embedding
from backend.rag.vector_db import collection

def retrieve_chunks(question):

    question_embedding = generate_embedding([question])
 # based on user question find the most similarity search using vector
    results = collection.query(
        query_embeddings=question_embedding, 
        n_results=3
    )

    retrieved_chunks = results["documents"][0]

    return retrieved_chunks
