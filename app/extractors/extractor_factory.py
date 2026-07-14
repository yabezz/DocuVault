from app.extractors.pdf_extractor import PDFExtractor

from app.extractors.docx_extractor import DocxExtractor
 
 
class ExtractorFactory:
 
    @staticmethod

    def extract(

        filename: str,

        file_bytes: bytes,

    ) -> str:
 
        filename = filename.lower()
 
        if filename.endswith(".pdf"):

            return PDFExtractor.extract(file_bytes)
 
        if filename.endswith(".docx"):

            return DocxExtractor.extract(file_bytes)
 
        if filename.endswith(".txt"):

            return file_bytes.decode(

                "utf-8",

                errors="ignore",

            )
 
        return ""
 