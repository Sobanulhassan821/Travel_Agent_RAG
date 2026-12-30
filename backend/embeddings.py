
from sentence_transformers import SentenceTransformer


class Embedding_NICO:

    def __init__(self, model_name="all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)

    def generate_embeddings(self, texts):
        """
        Convert a list of texts into numerical embeddings.
        """
        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True
        )

        return embeddings

    def generate_query_embedding(self, query):
        """
        Generate an embedding for a user query.
        """
        embedding = self.model.encode(
            query,
            convert_to_numpy=True
        )

        return embedding.tolist()
