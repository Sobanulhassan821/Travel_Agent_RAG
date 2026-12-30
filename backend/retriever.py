
from backend.embeddings import Embedding_NICO
from backend.vector_store import VectorStore


class RAGRetriever:

    def __init__(self, top_k=4, similarity_threshold=0):

        self.embedding_manager = Embedding_NICO()
        self.vector_store = VectorStore()

        self.collection = self.vector_store.get_collection()

        self.top_k = top_k
        self.similarity_threshold = similarity_threshold

    def retrieve(self, query, destination=None):

        
        query_embedding = (
            self.embedding_manager.generate_query_embedding(query)
        )
        query_filter = None

        if destination:
            query_filter = {
                "destination": {
                    "$eq": destination
                }
            }

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=self.top_k,
            where=query_filter
        )

        retrieved_documents = []

        if not results["documents"] or not results["documents"][0]:
            return retrieved_documents

        for i, document in enumerate(results["documents"][0]):

            distance = results["distances"][0][i]

            
            similarity = 1 - distance

            if similarity >= self.similarity_threshold:

                retrieved_documents.append({
                    "content": document,
                    "metadata": results["metadatas"][0][i],
                    "similarity": similarity,
                    "rank": i + 1
                })

        return retrieved_documents

