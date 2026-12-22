import os, json
import chromadb
from dotenv import load_dotenv
from openai import OpenAI
from sentence_transformers import SentenceTransformer

load_dotenv()
llm = OpenAI()
embedder = SentenceTransformer("all-MiniLM-L6-v2")
collection = chromadb.PersistentClient(path="chroma_db").get_or_create_collection("lectures")

def retrieve(question, k=3):
    vector = embedder.encode(question).tolist()
    result = collection.query(query_embeddings=[vector], n_results=k)
    return [
        {"text": doc, "source": meta["source"], "page": meta["page"]}
        for doc, meta in zip(result["documents"][0], result["metadatas"][0])
    ]

def ask_llm(prompt):
    response = llm.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
    )
    return json.loads(response.choices[0].message.content)

def solve(question, choices):
    sources = retrieve(question)
    context = "\n\n".join(
        f"[{s['source']} p.{s['page']}] {s['text']}" for s in sources
    )

    answer = ask_llm(f"""
Answer using ONLY the course context. If it is not enough, set confidence below 50.
Question: {question}
Choices: {choices}
Context: {context}
Return JSON: {{"answer":"A","explanation":"...","confidence":90}}
""")

    review = ask_llm(f"""
Check if this answer really follows from the context.
Question: {question}
Choices: {choices}
Proposed answer: {answer}
Context: {context}
Return JSON: {{"correct":true,"final_answer":"A","confidence":90}}
""")

    return {
        "answer": review["final_answer"],
        "explanation": answer["explanation"],
        "confidence": review["confidence"],
        "sources": sources,
    }
