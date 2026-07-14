import json

from pathlib import Path
 
 
BASE_FOLDER = Path("embeddings")
 
 
class EmbeddingStorage:
 
    @staticmethod

    def save(

        category: str,

        filename: str,

        chunks: list[dict],

    ) -> str:
 
        category_folder = BASE_FOLDER / category
 
        category_folder.mkdir(

            parents=True,

            exist_ok=True,

        )
 
        json_name = Path(filename).stem + ".json"
 
        output_path = category_folder / json_name
 
        with open(

            output_path,

            "w",

            encoding="utf-8",

        ) as file:
 
            json.dump(

                {

                    "filename": filename,

                    "category": category,

                    "total_chunks": len(chunks),

                    "chunks": chunks,

                },

                file,

                indent=4,

            )
 
        return str(output_path)
 