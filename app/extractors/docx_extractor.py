from io import BytesIO
 
from docx import Document
 
 
class DocxExtractor:

    """

    Extract text from DOCX files.

    """
 
    @staticmethod

    def extract(file_bytes: bytes) -> str:
 
        document = Document(BytesIO(file_bytes))
 
        text = []
 
        for paragraph in document.paragraphs:

            text.append(paragraph.text)
 
        return "\n".join(text)
 