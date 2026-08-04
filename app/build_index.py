from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pinecone import Pinecone, ServerlessSpec
from pypdf import PdfReader

from app.config import settings


def extract_text_from_pdf(pdf_path: str) -> str:
    reader = PdfReader(pdf_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text


def chunk_text(text: str, chunk_size: int = 1000, chunk_overlap: int = 200) -> list[str]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )
    return splitter.split_text(text) #chunks


def embed_chunks(chunks: list[str], model: str = "text-embedding-3-small") -> list[list[float]]:
    embeddings_client = OpenAIEmbeddings(model=model, api_key=settings.openai_api_key)
    return embeddings_client.embed_documents(chunks)


def get_or_create_pinecone_index(dimension: int = 1536):
    pc = Pinecone(api_key=settings.pinecone_api_key)
    existing_index_names = [index["name"] for index in pc.list_indexes()]

    if settings.pinecone_index_name not in existing_index_names:
        pc.create_index(
            name=settings.pinecone_index_name,
            dimension=dimension,
            metric="cosine",
            spec=ServerlessSpec(cloud="aws", region="us-east-1"),
        )

    return pc.Index(settings.pinecone_index_name)


def upsert_chunks(index, chunks: list[str], embeddings: list[list[float]], batch_size: int = 100) -> None:
    vectors = [
        {"id": f"gita-chunk-{i}", "values": embedding, "metadata": {"text": chunk}}
        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings))
    ]

    for start in range(0, len(vectors), batch_size):
        batch = vectors[start : start + batch_size]
        index.upsert(vectors=batch)


if __name__ == "__main__":
    reader = PdfReader(settings.gita_pdf_path)
    full_text = extract_text_from_pdf(settings.gita_pdf_path)
    chunks = chunk_text(full_text)

    print(f"Pages: {len(reader.pages)}")
    print(f"Total characters extracted: {len(full_text)}")
    print(f"Number of chunks: {len(chunks)}")

    print("Generating embeddings for all chunks...")
    embeddings = embed_chunks(chunks)
    print(f"Generated {len(embeddings)} embeddings")

    print("Connecting to (or creating) the Pinecone index...")
    index = get_or_create_pinecone_index()

    print("Upserting vectors into Pinecone...")
    upsert_chunks(index, chunks, embeddings)

    print("Index stats:", index.describe_index_stats())

   