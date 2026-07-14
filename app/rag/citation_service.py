class CitationService:

    @staticmethod
    def build(search_results):

        citations = []

        for result in search_results:

            citations.append(
                {
                    "document": result["filename"],
                    "category": result["category"],
                    "chunk": result["chunk_id"],
                    "similarity_score": result["similarity_score"],
                }
            )

        return citations