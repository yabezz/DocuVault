import chromadb


class ChromaClient:

    _client = None

    @classmethod
    def get_client(cls):

        if cls._client is None:

            cls._client = chromadb.PersistentClient(
                path="/app/vector_db"
            )

        return cls._client