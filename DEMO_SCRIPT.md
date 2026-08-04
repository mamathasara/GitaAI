# GitaAI Demo Script — Technical Team (~6-8 min)

## Before you start
Two terminals running:
```bash
# Terminal 1 — API
source venv/bin/activate
uvicorn app.main:app --reload

# Terminal 2 — UI
source venv/bin/activate
streamlit run frontend/streamlit_app.py
```
Confirm `http://127.0.0.1:8000/health` returns `{"status": "ok"}` before you go live.
Have the Pinecone console and your Postgres client open in background tabs in case you want to show data underneath.

---

## 1. Hook (30s)

> "This is a RAG app that answers questions grounded in the Bhagavad Gita — no hallucinated verses, no made-up commentary. Everything it says traces back to a retrieved passage. I built it to get hands-on with the current RAG stack: LangChain, LangGraph, and Pinecone, wired up behind a FastAPI service with Postgres for conversation history."

## 2. Architecture overview (1.5 min)

Walk through the flow verbally, or sketch it:

```
Streamlit UI → FastAPI /chat → LangGraph (retrieve → generate) → answer
                                     ↓
                              Pinecone (vector search)
                                     ↓
                              OpenAI (embeddings + chat completion)
                                     ↓
                              Postgres (chat_messages table)
```

Talking points:
- **Ingestion is offline** (`build_index.py`): PDF → text → chunked with `RecursiveCharacterTextSplitter` (1000 chars, 200 overlap) → embedded with `text-embedding-3-small` → upserted into a Pinecone serverless index. This runs once, not per-request.
- **Query path is a 2-node LangGraph** (`graph.py`): `retrieve_node` pulls top-5 chunks by cosine similarity, `generate_node` feeds them to `gpt-4o-mini` with a system prompt that explicitly instructs it to answer *only* from context and admit when it can't.
- **Session state lives in Postgres**, not in the LLM call — every question/answer pair is persisted with a `session_id`, so `/chat/{session_id}/history` can replay a conversation independent of the model.
- **The FastAPI layer is thin on purpose** — `main.py` just orchestrates: generate/reuse a session id, invoke the graph, persist, return. All the RAG logic is isolated in `rag_pipeline.py`, so it's testable and swappable without touching the API surface.

## 3. Live demo (3 min)

Open the Streamlit UI and ask, in order:

1. **"What does Krishna say about performing action without attachment?"**
   — Core Gita concept (nishkama karma). Shows a clean, grounded answer.

2. **"What is dharma according to the Gita?"**
   — Second question in the *same* session. Point out the `session_id` persists across turns (visible in `st.session_state`).

3. **A deliberately out-of-scope question**, e.g. *"What does the Gita say about quantum computing?"*
   — This is the moment that sells the "grounded, not hallucinating" pitch. The system prompt should make it decline or hedge rather than invent an answer. If it doesn't, that's an honest and interesting talking point about prompt tuning.

While answers stream back, narrate what's happening underneath: *"Right now it's embedding the question, querying Pinecone for the 5 closest chunks, and passing them as context to gpt-4o-mini."*

Optional: hit `/chat/{session_id}/history` in a browser tab or via `curl` to show the persisted history coming back from Postgres.

## 4. Anticipate these questions

- **"Why LangGraph instead of just calling the functions directly?"** — It's a 2-node graph today, but it gives you a state machine you can extend (e.g. add a query-rewriting node, a reranking node, or conditional routing) without restructuring the call chain.
- **"Why Pinecone over pgvector, since you already have Postgres?"** — Postgres here is intentionally scoped to conversational metadata, not vectors; Pinecone is purpose-built for the similarity search. It's a fair tradeoff to challenge — could consolidate later.
- **"How do you handle retrieval quality / bad chunks?"** — Currently naive top-k cosine similarity, no reranking or score threshold. Known gap, good next step.
- **"What happens if the answer isn't in the text?"** — That's what the third demo question tests — the system prompt is the only guardrail right now, no explicit "no relevant chunks found" branch in the graph yet.

## 5. Close (30s)

> "The interesting engineering here isn't the chat UI — it's keeping the retrieval and generation grounded, decoupling conversation state from the model, and building the pipeline as a graph so it's easy to extend. Next steps I'd want to explore: reranking, streaming responses, and citation of the specific verse retrieved."

---

## Fallback if live demo breaks
Run `python -m app.rag_pipeline` or `python -m app.graph` directly in a terminal — both have `__main__` blocks that run the same question end-to-end and print retrieved chunks + answer, no UI or API needed.
