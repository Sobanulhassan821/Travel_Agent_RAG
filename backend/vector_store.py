
import chromadb
from pathlib import Path


CHROMA_DIR = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "chroma_db"
)


class VectorStore:

    def __init__(self, collection_name="travel_knowledge"):

        self.client = chromadb.PersistentClient(
            path=str(CHROMA_DIR)
        )

        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )

    def add_documents(self, chunks, embeddings):

        ids = [
            f"travel_chunk_{i}"
            for i in range(
                self.collection.count(),
                self.collection.count() + len(chunks)
            )
        ]

        self.collection.add(
            ids=ids,
            documents=[chunk.page_content for chunk in chunks],
            embeddings=embeddings.tolist(),
            metadatas=[chunk.metadata for chunk in chunks]
        )

        print(f"Added {len(chunks)} chunks to ChromaDB.")

    def get_collection(self):
        return self.collection
