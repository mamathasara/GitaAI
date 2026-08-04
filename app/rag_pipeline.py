from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from pinecone import Pinecone

from app.config import settings

SYSTEM_PROMPT = (
    "You are a knowledgeable and respectful assistant who answers questions about the "
    "Bhagavad Gita. Answer using only the context provided below. If the context does not "
    "contain enough information to answer, say so honestly instead of guessing."
)


def embed_query(question: str, model: str = "text-embedding-3-small") -> list[float]:
    embeddings_client = OpenAIEmbeddings(model=model, api_key=settings.openai_api_key)
    return embeddings_client.embed_query(question)


def get_pinecone_index():
    pc = Pinecone(api_key=settings.pinecone_api_key)
    return pc.Index(settings.pinecone_index_name)


def retrieve_relevant_chunks(question: str, top_k: int = 5) -> list[dict]:
    query_vector = embed_query(question)
    index = get_pinecone_index()
    results = index.query(vector=query_vector, top_k=top_k, include_metadata=True)

    return [
        {"text": match["metadata"]["text"], "score": match["score"]}
        for match in results["matches"]
    ]


def build_context(chunks: list[dict]) -> str:
    return "\n\n---\n\n".join(chunk["text"] for chunk in chunks)


def generate_answer(question: str, chunks: list[dict], model: str = "gpt-4o-mini") -> str:
    context = build_context(chunks)
    llm = ChatOpenAI(model=model, api_key=settings.openai_api_key, temperature=0.2)

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=f"Context:\n{context}\n\nQuestion: {question}"),
    ]

    response = llm.invoke(messages)
    return response.content


if __name__ == "__main__":
    question = "What does Krishna say about performing action without attachment?"
    matches = retrieve_relevant_chunks(question)

    for i, match in enumerate(matches):
        print(f"--- Match {i} (score={match['score']:.4f}) ---")
        print(match["text"][:300])
        print()

    answer = generate_answer(question, matches)
    print("=== ANSWER ===")
    print(answer)
