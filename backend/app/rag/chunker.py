def create_chunks(pages,chunk_size=100,overlap=40):
    chunks = []
    chunk_id = 0

    for page in pages:
        words = page["text"].split()

        start = 0

        while start < len(words):
            end = start + chunk_size

            chunk_text = " ".join(words[start:end])

            chunks.append({
                "chunk_id":chunk_id,
                "page_number":page["page_number"],
                "text":chunk_text
            })

            chunk_id += 1
            start += chunk_size - overlap

    return chunks