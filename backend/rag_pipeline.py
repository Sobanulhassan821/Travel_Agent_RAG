

import re

from backend.document_loader import load_documents
from backend.chunking import split_documents
from backend.embeddings import Embedding_NICO
from backend.vector_store import VectorStore
from backend.retriever import RAGRetriever
from backend.llm import LLMManager


class RAGPipeline:

    def __init__(self):

        self.embedding_manager = Embedding_NICO()
        self.vector_store = VectorStore()
        self.retriever = RAGRetriever()
        self.llm = LLMManager().get_llm()

        # Temporary conversation history
        self.chat_sessions = {}

        # Remember the destination for each chat session
        self.session_destinations = {}

        # Read destination names from ChromaDB metadata
        metadata_result = self.retriever.collection.get(
            include=["metadatas"]
        )

        stored_destinations = {
            metadata.get("destination")
            for metadata in metadata_result["metadatas"]
            if metadata and metadata.get("destination")
        }

        # Map lowercase names to their exact stored values
        self.destination_lookup = {
            str(destination).lower(): str(destination)
            for destination in stored_destinations
        }

        print("Available destinations:", self.destination_lookup)

    def detect_destination(self, question):

        question_lower = question.lower()

        for destination, actual_value in sorted(
            self.destination_lookup.items(),
            key=lambda item: len(item[0]),
            reverse=True
        ):

            pattern = rf"\b{re.escape(destination)}\b"

            if re.search(pattern, question_lower):
                return actual_value

        return None

    def ingest_documents(self):

        print("\nLoading travel documents...")

        documents = load_documents()

        if not documents:
            raise ValueError("No travel documents found.")

        print("\nSplitting documents...")

        chunks = split_documents(documents)

        print("\nGenerating embeddings...")

        texts = [chunk.page_content for chunk in chunks]

        embeddings = self.embedding_manager.generate_embeddings(texts)

        print("\nStoring data in ChromaDB...")

        self.vector_store.add_documents(chunks, embeddings)

        print("\nDocument ingestion completed!")

    def clear_session(self, session_id):

        self.chat_sessions.pop(session_id, None)
        self.session_destinations.pop(session_id, None)

    def ask_question(self, question, session_id="default"):

        history = self.chat_sessions.get(session_id, [])

        # Detect an explicitly mentioned destination
        explicit_destination = self.detect_destination(question)

        if explicit_destination:

            destination = explicit_destination

            # Remember it for future follow-up questions
            self.session_destinations[session_id] = destination

        else:

            # Reuse the previous destination if this is a follow-up
            destination = self.session_destinations.get(session_id)

        print("\nSelected destination:", destination)

        print("\nRetrieving relevant information...")

        # Include destination in the search query
        retrieval_query = question

        if destination:
            retrieval_query = f"{destination} {question}"

        # Apply destination filter during retrieval
        results = self.retriever.retrieve(
            retrieval_query,
            destination=destination
        )

        recent_history = history[-6:]

        if not results:

            answer = (
                "I couldn't find sufficient information "
                "about this question in the travel knowledge base."
            )

            self.chat_sessions.setdefault(session_id, []).extend([
                {"role": "user", "content": question},
                {"role": "assistant", "content": answer}
            ])

            return {
                "answer": answer,
                "sources": []
            }

        context = ""

        for result in results:

            context += (
                f"\nSource: {result['metadata'].get('source', 'Unknown')}\n"
                f"Destination: {result['metadata'].get('destination', 'Unknown')}\n"
                f"Content: {result['content']}\n"
            )

        conversation_history = "\n".join(
            f"{message['role'].capitalize()}: {message['content']}"
            for message in recent_history
        )

        prompt = f"""
You are a Travel Knowledge Assistant.

Answer the user's question using ONLY the retrieved context.

Rules:
1. Do not use outside knowledge.
2. Do not invent facts, prices, or travel information.
3. If the context does not contain the answer, clearly say so.
4. Use conversation history to understand follow-up questions.
5. Previous assistant answers are not verified travel facts.
6. Retrieved context is the authority for travel information.
7. Give a clear and useful answer.
8. Mention the sources used.

Current Destination:
{destination or "Not specified"}

Previous Conversation:
{conversation_history}

Retrieved Context:
{context}

Current User Question:
{question}

Answer:
"""

        response = self.llm.invoke(prompt)

        answer = response.content

        # Save this exchange temporarily in RAM
        self.chat_sessions.setdefault(session_id, []).extend([
            {"role": "user", "content": question},
            {"role": "assistant", "content": answer}
        ])

        # Keep only the latest 20 messages
        self.chat_sessions[session_id] = (
            self.chat_sessions[session_id][-20:]
        )

        sources = [
            {
                "source": result["metadata"].get("source", "Unknown"),
                "destination": result["metadata"].get(
                    "destination", "Unknown"
                ),
                "content": result["content"],
                "similarity": result["similarity"]
            }
            for result in results
        ]

        return {
            "answer": answer,
            "sources": sources
        }
