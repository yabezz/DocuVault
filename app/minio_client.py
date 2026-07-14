import io
import logging
from datetime import datetime

from minio import Minio
from minio.versioningconfig import VersioningConfig, ENABLED

from app.config import settings
logger = logging.getLogger(__name__)
_client: Minio | None = None


def get_client() -> Minio:
    """Return a singleton MinIO client, creating it (and the bucket) on first use."""
    global _client

    if _client is None:
        _client = Minio(
            settings.minio_endpoint,
            access_key=settings.minio_root_user,
            secret_key=settings.minio_root_password,
            secure=settings.minio_secure,
        )

        _ensure_bucket(_client)

    return _client


def _ensure_bucket(client: Minio) -> None:
    """
    Create bucket if it doesn't exist and enable versioning.
    """

    if not client.bucket_exists(settings.minio_bucket):
        client.make_bucket(settings.minio_bucket)
        logger.info(f"Created bucket '{settings.minio_bucket}'")
    else:
        logger.info(f"Bucket '{settings.minio_bucket}' already exists")

    client.set_bucket_versioning(
        settings.minio_bucket,
        VersioningConfig(ENABLED),
    )


def object_key(category: str, filename: str) -> str:
    """
    Generate object path inside MinIO.
    """

    return f"{category}/{filename}"


def upload_document(

    category: str,

    filename: str,

    data: bytes,

    content_type: str,

) -> dict:

    client = get_client()

    key = object_key(category, filename)
 
    uploaded_at = datetime.utcnow().isoformat() + "Z"
 
    metadata = {

        "category": category,

        "uploaded_at": uploaded_at,

        "content_type": content_type,

    }
 
    try:

        logger.info(

            f"Uploading '{filename}' to category '{category}'"

        )
 
        result = client.put_object(

            settings.minio_bucket,

            key,

            data=io.BytesIO(data),

            length=len(data),

            content_type=content_type,

            metadata=metadata,

        )
 
        logger.info(

            f"Upload successful. Version ID: {result.version_id}"

        )
 
        return {

            "bucket": settings.minio_bucket,

            "category": category,

            "filename": filename,

            "object_name": key,

            "version_id": result.version_id,

            "etag": result.etag,

            "content_type": content_type,

            "size": len(data),

            "uploaded_at": uploaded_at,

        }
 
    except Exception as e:

        logger.error(

            f"Failed to upload '{filename}' to '{category}': {e}"

        )

        raise
 


def list_versions(
    category: str,
    filename: str,
) -> list[dict]:

    client = get_client()

    key = object_key(category, filename)

    versions = []

    logger.info(
    f"Listing versions for '{filename}'"
    )

    for obj in client.list_objects(
        settings.minio_bucket,
        prefix=key,
        include_version=True,
    ):

        if obj.object_name != key:
            continue

        versions.append(
            {
                "filename": filename,
                "category": category,
                "version_id": obj.version_id,
                "is_latest": obj.is_latest,
                "size": obj.size,
                "last_modified": obj.last_modified.isoformat()
                if obj.last_modified
                else None,
            }
        )

    return sorted(
        versions,
        key=lambda x: x["last_modified"] or "",
        reverse=True,
    )


def download_document(
    category: str,
    filename: str,
    version_id: str | None = None,
) -> bytes:

    client = get_client()

    key = object_key(category, filename)
    logger.info(
    f"Downloading '{filename}' from '{category}'"
    )

    response = client.get_object(
        settings.minio_bucket,
        key,
        version_id=version_id,
    )


    try:
        return response.read()

    finally:
        response.close()
        response.release_conn()


def list_documents(
    category: str | None = None,
) -> list[dict]:

    client = get_client()

    prefix = f"{category}/" if category else ""

    documents = []
    logger.info("Listing documents")

    for obj in client.list_objects(
        settings.minio_bucket,
        prefix=prefix,
        recursive=True,
    ):

        cat, filename = obj.object_name.split("/", 1)

        documents.append(
            {
                "filename": filename,
                "category": cat,
                "object_name": obj.object_name,
                "size": obj.size,
                "last_modified": obj.last_modified.isoformat()
                if obj.last_modified
                else None,
            }
        )

    return sorted(
        documents,
        key=lambda x: (
            x["category"],
            x["filename"],
        ),
    )