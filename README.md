<<<<<<< HEAD
# DocuVault — Week 4 Scaffold

MinIO (Docker) + FastAPI skeleton with versioned document upload/download.
This is your Week 4 foundation: **MinIO setup, FastAPI skeleton, document
upload endpoint, bucket schema design.**

## Basic Outline upto Week 4 implementations


```
docuvault/
├── docker-compose.yml   # MinIO + API containers
├── Dockerfile           # API container build
├── requirements.txt
├── .env.example
├── app/
│   ├── main.py           # FastAPI app entrypoint
│   ├── config.py         # settings (bucket name, credentials, categories)
│   ├── minio_client.py   # MinIO wrapper: bucket setup, upload, versions, download
│   └── routers/
│       └── documents.py  # /documents endpoints
└── tests/
    └── test_upload.py    # unit tests (mocked MinIO, no live server needed)
```

