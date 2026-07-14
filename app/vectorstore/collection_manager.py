from app.vectorstore.chroma_client import ChromaClient


COLLECTION_NAME = "docuvault"


class CollectionManager:

    @staticmethod
    def get_collection():

        client = ChromaClient.get_client()

        return client.get_or_create_collection(
            name=COLLECTION_NAME
        )