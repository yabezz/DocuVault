from app.embeddings.embedding_service import EmbeddingService
from app.vectorstore.collection_manager import CollectionManager


class SearchService:

    def __init__(self):

        self.collection = CollectionManager.get_collection()
        self.embedding_service = EmbeddingService()
    
    def search(
        self,
        query: str,
        top_k: int = 5,
        category: str | None = None,
        filename: str | None = None,
        min_score: float = 0.30,
    ):
        query_embedding = self.embedding_service.generate_embedding(query)

        filters = []

        if category:
            filters.append({"category": category})

        if filename:
            filters.append({"filename": filename})

        query_args = {
            "query_embeddings": [query_embedding],
            "n_results": top_k,
            "include": [
                "documents",
                "metadatas",
                "distances",
            ],
        }

        if len(filters) == 1:
            query_args["where"] = filters[0]
        elif len(filters) > 1:
            query_args["where"] = {"$and": filters}

        results = self.collection.query(**query_args)

        formatted_results = []

        for i in range(len(results["ids"][0])):

            score = round(1 - results["distances"][0][i], 4)

            if score < min_score:
                continue

            formatted_results.append(
                {
                    "rank": len(formatted_results) + 1,
                    "filename": results["metadatas"][0][i]["filename"],
                    "category": results["metadatas"][0][i]["category"],
                    "chunk_id": results["metadatas"][0][i]["chunk_id"],
                    "similarity_score": score,
                    "text": results["documents"][0][i],
                }
            )

        if not formatted_results:
            return {
            "query": query,
            "total_results": 0,
            "message": "No matching documents found.",
            "results": [],
        }

        return {
            "query": query,
            "total_results": len(formatted_results),
            "results": formatted_results,
        }