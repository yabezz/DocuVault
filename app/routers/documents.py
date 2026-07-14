from fastapi import APIRouter, HTTPException, Query, UploadFile, File, Form
from fastapi.responses import Response

from app import minio_client
from app.extractors.extractor_factory import ExtractorFactory
from app.embeddings.embedding_service import EmbeddingService
 
from app.utils.text_storage import save_extracted_text
from app.embeddings.embedding_pipeline import EmbeddingPipeline
from app.config import settings
from app.vectorstore.collection_manager import CollectionManager
from app.vectorstore.indexer import EmbeddingIndexer
from app.vectorstore.search_service import SearchService
from app.rag.prompt_builder import PromptBuilder

from app.rag.gemini_service import GeminiService
from app.rag.prompt_builder import PromptBuilder
from app.rag.citation_service import CitationService

from app.chat.conversation_memory import memory

router = APIRouter(prefix="/documents", tags=["documents"])


def _validate_category(category: str) -> None:
    if category not in settings.allowed_categories:
        raise HTTPException(
            status_code=400,
            detail=f"category must be one of {settings.allowed_categories}",
        )


@router.post("/upload")
async def upload_document(
    category: str = Form(...),
    file: UploadFile = File(...),
):
    """Upload a document. Re-uploading the same filename+category creates a
    new version rather than overwriting (MinIO bucket versioning handles this).
    """
    _validate_category(category)
    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="empty file")

    result = minio_client.upload_document(
    category=category,
    filename=file.filename,
    data=data,
    content_type=file.content_type or "application/octet-stream",
)

    try:
 
        extracted_text = ExtractorFactory.extract(

            file.filename,

            data,

        )
    
        saved_path = save_extracted_text(

            category,

            file.filename,

            extracted_text,

        )
 
    except Exception as e:
 
        extracted_text = ""
    
        saved_path = None
    
        result["extraction_error"] = str(e)
 
    result["text_preview"] = extracted_text[:500]
    
    result["text_length"] = len(extracted_text)
    
    result["text_file"] = saved_path
    
    return result
 


@router.get("/{category}/{filename}/versions")
def get_versions(category: str, filename: str):
    _validate_category(category)
    versions = minio_client.list_versions(category, filename)
    if not versions:
        raise HTTPException(status_code=404, detail="document not found")
    return {"category": category, "filename": filename, "versions": versions}


@router.get("/{category}/{filename}")
def get_document(
    category: str,
    filename: str,
    version_id: str | None = Query(default=None, description="Specific version to fetch; omit for latest"),
):
    _validate_category(category)
    try:
        data = minio_client.download_document(category, filename, version_id)
    except Exception:
        raise HTTPException(status_code=404, detail="document or version not found")
    return Response(content=data, media_type="application/octet-stream")


@router.get("")
def list_documents(category: str | None = Query(default=None)):
    if category:
        _validate_category(category)
    return {"documents": minio_client.list_documents(category)}


# @router.post("/test-embedding")
# def test_embedding():
 
#     service = EmbeddingService()
#     vector = service.generate_embedding(
#         "Hello from DocuVault"
#     )
#     return {
#         "dimensions": len(vector),
#         "first_10_values": vector[:10],
#     }
 
@router.post("/generate-embeddings")

def generate_embeddings(

    category: str,

    filename: str,

):
 
    pipeline = EmbeddingPipeline()
 
    text_path = (

        f"/app/extracted_text/{category}/{filename}.txt"

    )
 
    output = pipeline.process_document(

        category,

        text_path,

    )
 
    return {

        "status": "success",

        "embedding_file": output,

    }
 
@router.post("/generate-all-embeddings")

def generate_all_embeddings():
 
    pipeline = EmbeddingPipeline()
 
    result = pipeline.process_all()
 
    return {

        "status": "completed",
        **result
        
    }

@router.get("/test-chromadb")
def test_chromadb():

    collection = CollectionManager.get_collection()

    return {
        "collection_name": collection.name
    }
 
 

@router.post("/index-embeddings")
def index_embeddings():

    indexer = EmbeddingIndexer()

    files = indexer.index_all()

    return {
        "status": "success",
        "indexed_files": len(files),
        "files": files,
    }


@router.post("/search")
def semantic_search(
    query: str,
    top_k: int = 5,
    category: str | None = None,
    filename: str | None = None,
    min_score: float = 0.20,
):

    service = SearchService()

    return service.search(
        query=query,
        top_k=top_k,
        category=category,
        filename=filename,
        min_score=min_score,
    )

@router.post("/build-prompt")
def build_prompt(
    query: str,
    session_id: str,
    top_k: int = 5,
    category: str | None = None,
    filename: str | None = None,
):

    search_service = SearchService()

    search_results = search_service.search(
        query=query,
        top_k=top_k,
        category=category,
        filename=filename,
        min_score=0.20,
    )

    prompt = PromptBuilder.build_prompt(
        question=query,
        search_results=search_results["results"],
        history=memory.get_history(session_id),
    )

    return {
        "session_id": session_id,
        "prompt": prompt,
    }

@router.post("/ask")
def ask_question(
    query: str,
    session_id: str,
    top_k: int = 5,
    category: str | None = None,
    filename: str | None = None,
):

    search_service = SearchService()

    search_results = search_service.search(
        query=query,
        top_k=top_k,
        category=category,
        filename=filename,
        min_score=0.20,
    )

    prompt = PromptBuilder.build_prompt(
        question=query,
        search_results=search_results["results"],
        history=memory.get_history(session_id),
    )

    gemini = GeminiService()

    try:

        answer = gemini.generate_answer(prompt)

        memory.add(
            session_id,
            "user",
            query,
        )

        memory.add(
            session_id,
            "assistant",
            answer,
        )

    except Exception as ex:

        return {
            "status":"Failed",
            "session_id": session_id,
            "question": query,
            "answer": None,
            "error": str(ex),
        }

    citations = CitationService.build(
        search_results["results"]
    )

    return {
        "session_id": session_id,
        "question": query,
        "answer": answer,
        "citation_count": len(citations),
        "citations": citations,
    }

@router.get("/chat-history")
def get_chat_history(
    session_id: str,
):

    return memory.get_history(session_id)

@router.delete("/chat-history")
def clear_chat_history(
    session_id: str,
):

    memory.clear(session_id)

    return {
        "message": "Conversation cleared."
    }

@router.get("/chat-sessions")
def get_chat_sessions():

    return {
        "sessions": memory.get_sessions()
    }