import time

from google import genai
from app.config import settings


class GeminiService:

    def __init__(self):
        self.client = genai.Client(
            api_key=settings.google_api_key,
        )

    def generate_answer(self, prompt: str):

        retries = 3

        for attempt in range(retries):

            try:

                response = self.client.models.generate_content(
                model="gemini-flash-latest",
                contents=prompt,
                config={
                    "temperature": 0.2,
                    "top_p": 0.8,
                    "max_output_tokens": 1024,
                },
)

                return response.text

            except Exception as e:

                if attempt == retries - 1:
                    raise e

                time.sleep(3)