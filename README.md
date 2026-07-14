<<<<<<< HEAD
# DocuVault — Week 4 Scaffold

MinIO (Docker) + FastAPI skeleton with versioned document upload/download.
This is your Week 4 foundation: **MinIO setup, FastAPI skeleton, document
upload endpoint, bucket schema design.**

## What's here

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

## Bucket schema decision

One bucket (`documents`) with **versioning enabled**, objects keyed as
`{category}/{filename}` (e.g. `hr/offer_letter.pdf`). Category-level
organisation happens via key prefix rather than separate buckets — this
keeps one versioning policy and one access policy to manage instead of four.
Categories are restricted to `hr`, `compliance`, `technical`, `project`
(edit `allowed_categories` in `app/config.py` if you need more).

## Step 1 — Start MinIO + API

```bash
cp .env.example .env
docker compose up --build
```

This starts:
- **MinIO** on `http://localhost:9000` (S3 API) and `http://localhost:9001` (web console — login `minioadmin` / `minioadmin123`)
- **FastAPI** on `http://localhost:8000` (docs at `http://localhost:8000/docs`)

The bucket and versioning are created automatically on first API request
(see `_ensure_bucket` in `minio_client.py`).

## Step 2 — Verify MinIO is up

Open `http://localhost:9001` in a browser, log in, and confirm the
`documents` bucket exists once you've hit the API once.

## Step 3 — Try the endpoints

```bash
# Health check
curl http://localhost:8000/health

# Upload a document
curl -X POST http://localhost:8000/documents/upload \
  -F "category=hr" \
  -F "file=@/path/to/some_file.pdf"

# Upload the SAME filename again -> creates a new version
curl -X POST http://localhost:8000/documents/upload \
  -F "category=hr" \
  -F "file=@/path/to/some_file_v2.pdf;filename=some_file.pdf"

# List versions of a document
curl http://localhost:8000/documents/hr/some_file.pdf/versions

# Download latest version
curl http://localhost:8000/documents/hr/some_file.pdf -o downloaded.pdf

# Download a specific version
curl "http://localhost:8000/documents/hr/some_file.pdf?version_id=VERSION_ID_HERE" -o downloaded_v1.pdf

# List all documents in a category
curl "http://localhost:8000/documents?category=hr"
```

Or just use the interactive Swagger UI at `http://localhost:8000/docs`.

## Step 4 — Run tests

Tests mock `minio_client`, so they run without Docker/MinIO up — good for
GitHub Actions CI later.

```bash
pip install -r requirements.txt
pytest tests/ -v
```

## Week 4 checklist (from your proposal)

- [x] MinIO running locally (Docker)
- [x] FastAPI CRUD skeleton (upload/download implemented; update/delete can
      come later — versioning makes "update" mostly a re-upload)
- [x] Document upload endpoint
- [x] Bucket schema design (single bucket, category-prefixed keys, versioning ON)
- [x] Unit tests for upload/download + schema validation (category check)

## Next (Week 5)

You already have version listing and version-specific download working
(MinIO versioning gives you this almost for free). Week 5 in your plan is
mainly: build a `GET /documents/{category}/{filename}/versions` UI/CLI demo
across 5+ real documents with 2+ versions each, and add integration tests
that actually spin up MinIO (via `docker compose` in CI or `testcontainers`)
to verify version retrieval end-to-end rather than mocking it.
=======
# DocuVault
Document Management System
>>>>>>> 83852e6addfbdcd68c82023b587c7573834da40e
