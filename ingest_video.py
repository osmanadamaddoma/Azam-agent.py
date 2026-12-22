import os
import chromadb
from faster_whisper import WhisperModel
from sentence_transformers import SentenceTransformer

os.makedirs("data/videos", exist_ok=True)

whisper = WhisperModel("small", device="cpu", compute_type="int8")
embedder = SentenceTransformer("all-MiniLM-L6-v2")

client = chromadb.PersistentClient(path="chroma_db")
collection = client.get_or_create_collection("lectures")

def format_time(seconds):
    m, s = divmod(int(seconds), 60)
    return f"{m:02d}:{s:02d}"

def save_chunk(file, start, text):
    collection.upsert(
        ids=[f"{file}-{int(start)}"],
        documents=[text],
        embeddings=[embedder.encode(text).tolist()],
        metadatas=[{"source": file, "page": format_time(start)}],
    )

files = [
    f for f in os.listdir("data/videos")
    if f.endswith((".mp4", ".mkv", ".webm", ".mp3", ".wav"))
]

if not files:
    print("No video files found in data/videos")

for file in files:
    print("Transcribing:", file)
    segments, info = whisper.transcribe(
        f"data/videos/{file}",
        language="en",
        vad_filter=True,
    )

    buffer, start = "", None
    for seg in segments:
        if start is None:
            start = seg.start
        buffer += " " + seg.text

        if seg.end - start >= 60:
            save_chunk(file, start, buffer.strip())
            buffer, start = "", None

    if buffer.strip():
        save_chunk(file, start, buffer.strip())

    print("Done:", file)

print("Total chunks:", collection.count())
