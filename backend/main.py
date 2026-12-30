
from backend.rag_pipeline import RAGPipeline


def main():

    print("==========")
    print("TRAVEL KNOWLEDGE ASSISTANT")
    print("==========")

    # Initialize RAG pipeline
    pipeline = RAGPipeline()

    # Check whether documents are already stored
    collection = pipeline.vector_store.get_collection()

    if collection.count() == 0:

        print("\nNo documents found in ChromaDB.")
        print("Starting document ingestion...")

        pipeline.ingest_documents()

    else:

        print(
            f"\nKnowledge base already contains "
            f"{collection.count()} chunks."
        )

    print("\nTravel Assistant is ready!")
    print("Type 'exit' to quit.")

    # Q/ans loop
    while True:

        question = input("\nAsk your travel question: ").strip()

        if question.lower() == "exit":
            print("\nGoodbye!")
            break

        if not question:
            print("Please enter a question.")
            continue

        try:

            result = pipeline.ask_question(question)

            print("\n" + "=" * 50)
            print("ANSWER")
            print("=" * 50)

            print(result["answer"])

            print("\n" + "=" * 50)
            print("RETRIEVED SOURCES")
            print("=" * 50)

            for i, source in enumerate(result["sources"], 1):

                print(f"\nSource {i}:")
                print(f"File: {source['source']}")
                print(f"Destination: {source['destination']}")
                print(f"Similarity: {source['similarity']:.4f}")
                print(f"Content: {source['content']}")

        except Exception as error:

            print(f"\nAn error occurred: {error}")


if __name__ == "__main__":
    main()
