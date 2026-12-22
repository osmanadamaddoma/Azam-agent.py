# Azzam Agent

AI agent that learns from course lectures (PDF + video)
and answers multiple-choice exam questions with sources,
explanation, and confidence score.

## Features
- PDF ingestion with page citations
- Video transcription with timestamps using Whisper
- Retrieval-augmented answering (RAG)
- Self-review step before the final answer
- Accuracy evaluation on a question bank

## Project Structure
- agent.py: retrieval, answering, and self-review
- app.py: Streamlit interface
- ingest.py: index PDF lectures
- ingest_video.py: transcribe and index videos
- evaluate.py: measure accuracy

## Run
pip install -r requirements.txt
python ingest.py
python ingest_video.py
streamlit run app.py
python evaluate.py
