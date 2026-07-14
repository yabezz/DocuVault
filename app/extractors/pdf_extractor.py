import fitz
 
 
class PDFExtractor:

    """

    Extract text from PDF files using PyMuPDF.

    """
 
    @staticmethod

    def extract(file_bytes: bytes) -> str:
 
        document = fitz.open(

            stream=file_bytes,

            filetype="pdf"

        )
 
        text = ""
 
        try:

            for page in document:

                text += page.get_text() + "\n"
 
        finally:

            document.close()
 
        return text.strip()
 