from pathlib import Path
 
from app.embeddings.chunker import TextChunker

from app.embeddings.embedding_service import EmbeddingService

from app.embeddings.embedding_storage import EmbeddingStorage
 
 
class EmbeddingPipeline:
 
    def __init__(self):

        self.service = EmbeddingService()
 
    def process_document(

        self,

        category: str,

        text_file_path: str,

    ) -> str:
 
        path = Path(text_file_path)
 
        text = path.read_text(

            encoding="utf-8"

        )
 
        chunks = TextChunker.chunk_text(text)
 
        embedding_chunks = []
 
        for index, chunk in enumerate(chunks, start=1):
 
            vector = self.service.generate_embedding(chunk)
 
            embedding_chunks.append(

                {

                    "chunk_id": index,

                    "text": chunk,

                    "embedding": vector,

                }

            )
 
        return EmbeddingStorage.save(

            category=category,

            filename=path.name,

            chunks=embedding_chunks,

        )
    def process_all(self):

        base = Path("/app/extracted_text")

        generated = []
        errors = []

        for category in base.iterdir():

            if not category.is_dir():
                continue

            for text_file in category.glob("*.txt"):

                try:

                    output = self.process_document(
                        category.name,
                        str(text_file),
                    )

                    generated.append(output)

                except Exception as e:

                    errors.append(
                        {
                            "file": text_file.name,
                            "error": str(e),
                        }
                    )

        return {
            "processed": len(generated),
            "failed": len(errors),
            "generated_files": generated,
            "errors": errors,
        }
        