def text_extracter (text , chunk_size=100 , overlap =20 ):
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = start + chunk_size 
        chunk_words = words[start:end]  # slicing does not include the last one 
        chunk =" ".join(chunk_words)
        chunks.append(chunk)
        start += chunk_size -overlap

    return chunks