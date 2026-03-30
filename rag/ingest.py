"""
rag/ingest.py
-------------
Ingestion pipeline: loads policy text files → cleans → chunks → embeds → FAISS index.

Chunking strategy:
  - Chunk size: 600 tokens (~450 words) — large enough to capture full policy clauses
    (which average 150–300 words) but small enough to stay focused per chunk.
  - Overlap: 100 tokens — preserves cross-sentence context at chunk boundaries,
    critical for policy text where conditions often span sentences.
  - Splitter: RecursiveCharacterTextSplitter with separators ordered by document
    structure (section breaks → paragraphs → sentences) so chunks stay semantically
    coherent rather than splitting mid-clause.

Embeddings: all-MiniLM-L6-v2 (same as MedAI project) — 384-dim, fast, free.

Vector store: FAISS with cosine similarity (IndexFlatIP after L2 normalization).
Retriever: top-k=6 to give the LLM enough evidence for multi-policy tickets.
"""

import os
import json
from pathlib import Path
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
try:
    from langchain_huggingface import HuggingFaceEmbeddings
except ImportError:
    from langchain_community.embeddings import HuggingFaceEmbeddings

POLICIES_DIR = Path(__file__).parent.parent / "data" / "policies"
INDEX_DIR = Path(__file__).parent.parent / "data" / "faiss_index"

CHUNK_SIZE = 600        # tokens (~450 words) — captures full policy clauses
CHUNK_OVERLAP = 100     # tokens — preserves cross-boundary context
TOP_K = 6               # retrieved chunks per query


def load_policies() -> list[dict]:
    """Load all .txt policy files, extracting metadata from headers."""
    documents = []
    for path in sorted(POLICIES_DIR.glob("*.txt")):
        text = path.read_text(encoding="utf-8")
        lines = text.strip().splitlines()

        # Parse metadata from first 4 header lines
        meta = {"source_file": path.name, "source": path.name}
        for line in lines[:6]:
            if line.startswith("TITLE:"):
                meta["title"] = line.replace("TITLE:", "").strip()
            elif line.startswith("SECTION:"):
                meta["section"] = line.replace("SECTION:", "").strip()
            elif line.startswith("SOURCE:"):
                meta["doc_id"] = line.replace("SOURCE:", "").strip()

        documents.append({"text": text, "metadata": meta})
        print(f"  Loaded: {path.name} ({len(text)} chars)")
    return documents


def chunk_documents(documents: list[dict]) -> list[dict]:
    """Split documents into overlapping chunks, preserving metadata."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n---\n", "\n\n", "\n", ". ", " "],  # structural → fine
        length_function=len,
    )

    chunks = []
    for doc in documents:
        raw_chunks = splitter.split_text(doc["text"])
        for i, chunk_text in enumerate(raw_chunks):
            chunk_meta = {
                **doc["metadata"],
                "chunk_id": f"{doc['metadata']['source_file']}::chunk_{i}",
                "chunk_index": i,
                "total_chunks": len(raw_chunks),
            }
            chunks.append({"text": chunk_text, "metadata": chunk_meta})

    print(f"\n  Total chunks: {len(chunks)}")
    return chunks


def build_index(chunks: list[dict]) -> FAISS:
    """Embed chunks and build FAISS vector store."""
    print("\n  Loading embeddings model (all-MiniLM-L6-v2)...")
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},  # cosine similarity
    )

    texts = [c["text"] for c in chunks]
    metadatas = [c["metadata"] for c in chunks]

    print("  Building FAISS index...")
    vectorstore = FAISS.from_texts(texts, embeddings, metadatas=metadatas)
    return vectorstore


def save_index(vectorstore: FAISS):
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    vectorstore.save_local(str(INDEX_DIR))
    print(f"  Index saved to {INDEX_DIR}")


def load_index() -> FAISS:
    """Load pre-built FAISS index from disk."""
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )
    vectorstore = FAISS.load_local(
        str(INDEX_DIR), embeddings, allow_dangerous_deserialization=True
    )
    return vectorstore


def get_retriever():
    """Return a configured retriever (top-k=6, cosine similarity)."""
    vectorstore = load_index()
    return vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": TOP_K},
    )


def retrieve_with_citations(query: str, k: int = TOP_K) -> list[dict]:
    """Retrieve top-k chunks for a query, returning text + citation metadata."""
    vectorstore = load_index()
    results = vectorstore.similarity_search_with_score(query, k=k)
    output = []
    for doc, score in results:
        output.append({
            "text": doc.page_content,
            "citation": {
                "doc_id": doc.metadata.get("doc_id", doc.metadata.get("source_file")),
                "title": doc.metadata.get("title", "Unknown"),
                "section": doc.metadata.get("section", ""),
                "chunk_id": doc.metadata.get("chunk_id", ""),
                "source_file": doc.metadata.get("source_file", ""),
            },
            "score": float(score),
        })
    return output


if __name__ == "__main__":
    print("=== ShopEase Policy Ingestion Pipeline ===\n")
    print("Step 1: Loading policy documents...")
    docs = load_policies()
    print(f"\nStep 2: Chunking ({CHUNK_SIZE} chars, {CHUNK_OVERLAP} overlap)...")
    chunks = chunk_documents(docs)
    print("\nStep 3: Building FAISS index...")
    vectorstore = build_index(chunks)
    print("\nStep 4: Saving index...")
    save_index(vectorstore)
    print("\n✓ Ingestion complete!")