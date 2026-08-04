# Bhagavad Gita AI Companion

A Retrieval-Augmented Generation (RAG) application that answers questions using the Bhagavad Gita as its knowledge base.

Stack: FastAPI, LangChain, LangGraph, Pinecone, PostgreSQL, OpenAI.

## Project layout

```
app/
  data/bhagavad_gita.pdf   Source document (add before running build_index.py)
  build_index.py            One-time script: PDF -> chunks -> embeddings -> Pinecone
  rag_pipeline.py            Retrieval + prompt + LLM call logic
  graph.py                    LangGraph workflow wrapping rag_pipeline
  database.py                  PostgreSQL chat history
  config.py                     Central settings
  main.py                        FastAPI app (assumes the index already exists)
frontend/
  streamlit_app.py                Chat UI
```

`build_index.py`, `rag_pipeline.py`, `graph.py`, `database.py`, and `frontend/` are added feature by feature — they don't exist yet at this stage.

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then fill in your API keys
```

## Run

```bash
uvicorn app.main:app --reload
```

Visit http://127.0.0.1:8000/health to confirm the server is running.
