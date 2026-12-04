
from app.rag.document_loader import extract_pdf
from app.rag.chunker import create_chunks

pdf_path = "sample_documents/company_policy.pdf"

pages = extract_pdf(pdf_path)

chunks = create_chunks(pages)

print("Total pages:", len(pages))
print("Total chunks:", len(chunks))

for chunk in chunks[:3]:
    print("\nChunk ID:", chunk["chunk_id"])
    print("Page:", chunk["page_number"])
    print("Text:", chunk["text"][:200])
