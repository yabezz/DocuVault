from app.extractors.pdf_extractor import PDFExtractor
 
with open(

    "sample_documents/hr/Employee_Handbook.pdf",

    "rb",

) as file:
 
    data = file.read()
 
text = PDFExtractor.extract(data)
 
print("=" * 50)

print(text)

print("=" * 50)
 