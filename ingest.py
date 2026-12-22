import os
from pypdf import PdfReader
import chromadb
from sentence_transformers import SentenceTransformer

os.makedirs("data/lectures", exist_ok=True)

model = SentenceTransformer("all-MiniLM-L6-v2")
client = chromadb.PersistentClient(path="chroma_db")
collection = client.get_or_create_collection("lectures")

def chunk_text(text, size=800, overlap=100):
    chunks, start = [], 0
    while start < len(text):
        chunks.append(text[start:start + size])
        start += size - overlap
    return chunks

files = [f for f in os.listdir("data/lectures") if f.endswith(".pdf")]

if not files:
    print("No PDF files found in data/lectures")

for file in files:
    print("Reading:", file)
    reader = PdfReader(f"data/lectures/{file}")
    for page_no, page in enumerate(reader.pages, 1):
        text = page.extract_text() or ""
        for i, chunk in enumerate(chunk_text(text)):
            collection.upsert(
                ids=[f"{file}-{page_no}-{i}"],
                documents=[chunk],
                embeddings=[model.encode(chunk).tolist()],
                metadatas=[{"source": file, "page": page_no}],
            )

print("Done:", collection.count(), "chunks")
