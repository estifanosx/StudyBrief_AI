from backend.rag.embedding import generate_embedding
from backend.rag.text_splitter import text_extracter

text = 'python is one of the most popular programming language in the world'

chunks = text_extracter(text)
embedding = generate_embedding(chunks)

print("chunks" , len(chunks))
print("vectors" , len(embedding))