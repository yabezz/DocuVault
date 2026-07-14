import json
from pathlib import Path

from app.vectorstore.collection_manager import CollectionManager

class EmbeddingIndexer:

    def __init__(self):
        self.collection = CollectionManager.get_collection()

    def index_all(self):

        base = Path("/app/embeddings")

        indexed = []

        for category in base.iterdir():

            if not category.is_dir():
                continue

            for json_file in category.glob("*.json"):

                self.index_file(json_file)

                indexed.append(json_file.name)

        return indexed

    def index_file(self, json_path: Path):

        with open(json_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        filename = data["filename"]
        category = data["category"]

        for chunk in data["chunks"]:

            chunk_id = chunk["chunk_id"]

            self.collection.add(
                ids=[
                    f"{filename}_{chunk_id}"
                ],
                documents=[
                    chunk["text"]
                ],
                embeddings=[
                    chunk["embedding"]
                ],
                metadatas=[
                    {
                        "filename": filename,
                        "category": category,
                        "chunk_id": int(chunk_id),
                    }
                ],
            )