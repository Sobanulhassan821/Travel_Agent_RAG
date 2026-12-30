

from pathlib import Path

from langchain_community.document_loaders import (
    PyMuPDFLoader,
    TextLoader,
    Docx2txtLoader
)


DATA_DIR = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "travel_data"
)


def load_documents(data_dir: Path = DATA_DIR):

    documents = []

    if not data_dir.exists():
        raise FileNotFoundError(
            f"Travel data directory not found: {data_dir}"
        )

    for file_path in data_dir.rglob("*"):

        if not file_path.is_file():
            continue

        suffix = file_path.suffix.lower()

        if suffix == ".pdf":
            loader = PyMuPDFLoader(str(file_path))

        elif suffix == ".txt":
            loader = TextLoader(
                str(file_path),
                encoding="utf-8"
            )

        elif suffix == ".docx":
            loader = Docx2txtLoader(str(file_path))

        else:
            continue

        loaded_docs = loader.load()

        relative_path = file_path.relative_to(data_dir)

        destination = (
            relative_path.parts[0]
            if len(relative_path.parts) > 1
            else "unknown"
        )

        document_type = file_path.stem

        for doc in loaded_docs:
            doc.metadata.update({
                "source": str(relative_path),
                "destination": destination,
                "document_type": document_type
            })

        documents.extend(loaded_docs)

    print(f"Total documents/pages loaded: {len(documents)}")

    return documents

