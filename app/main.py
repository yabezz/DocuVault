 
import logging
from fastapi import FastAPI
from app.routers import documents
# Configure application logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger(__name__)
logger.info("Starting DocuVault API...")
app = FastAPI(
    title="DocuVault API",
    description="Document Management System backend with MinIO storage and document versioning",
    version="0.2.0",
)
app.include_router(documents.router)

@app.get("/health")
def health():
    logger.info("Health endpoint accessed")
    return {
        "status": "ok",
        "service": "DocuVault API",
        "version": "0.2.0",
    }
 