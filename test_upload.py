from fastapi.testclient import TestClient

from app.main import app
from app.routers import documents as documents_router

client = TestClient(app)


def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_upload_rejects_bad_category():
    resp = client.post(
        "/documents/upload",
        data={"category": "not-a-real-category"},
        files={"file": ("test.txt", b"hello world", "text/plain")},
    )
    assert resp.status_code == 400


def test_upload_rejects_empty_file(monkeypatch):
    resp = client.post(
        "/documents/upload",
        data={"category": "hr"},
        files={"file": ("empty.txt", b"", "text/plain")},
    )
    assert resp.status_code == 400


def test_upload_success(monkeypatch):
    def fake_upload(category, filename, data, content_type):
        return {
            "category": category,
            "filename": filename,
            "version_id": "v1",
            "etag": "fake-etag",
            "uploaded_at": "2026-07-10T00:00:00",
        }

    monkeypatch.setattr(documents_router.minio_client, "upload_document", fake_upload)

    resp = client.post(
        "/documents/upload",
        data={"category": "hr"},
        files={"file": ("policy.pdf", b"dummy pdf bytes", "application/pdf")},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["category"] == "hr"
    assert body["filename"] == "policy.pdf"
    assert body["version_id"] == "v1"


def test_list_versions_not_found(monkeypatch):
    monkeypatch.setattr(documents_router.minio_client, "list_versions", lambda c, f: [])
    resp = client.get("/documents/hr/missing.pdf/versions")
    assert resp.status_code == 404


def test_list_versions_found(monkeypatch):
    fake_versions = [
        {"version_id": "v2", "is_latest": True, "last_modified": "2026-07-10T01:00:00", "size": 100},
        {"version_id": "v1", "is_latest": False, "last_modified": "2026-07-09T01:00:00", "size": 90},
    ]
    monkeypatch.setattr(documents_router.minio_client, "list_versions", lambda c, f: fake_versions)
    resp = client.get("/documents/hr/policy.pdf/versions")
    assert resp.status_code == 200
    assert len(resp.json()["versions"]) == 2
