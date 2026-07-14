import os
 
from google import genai
 
 
class EmbeddingService:

    """

    Service responsible for generating embeddings

    using Google's Gemini Embedding model.

    """
 
    def __init__(self):
 
        api_key = os.getenv("GOOGLE_API_KEY")
 
        if not api_key:

            raise ValueError("GOOGLE_API_KEY not found")
 
        self.client = genai.Client(

            api_key=api_key

        )
 
    def generate_embedding(

        self,

        text: str,

    ) -> list[float]:
 
        response = self.client.models.embed_content(

            model="gemini-embedding-001",

            contents=text,

        )
 
        return response.embeddings[0].values
 