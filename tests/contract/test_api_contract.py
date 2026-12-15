"""Contract tests for OpenAPI schema and error envelope."""

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT_DIR = Path(__file__).resolve().parents[2]
OPENAPI_SNAPSHOT = ROOT_DIR / "docs" / "api" / "openapi.json"


@pytest.mark.contract
def test_health_and_error_envelope(client: TestClient) -> None:
    resp = client.get("/v1/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}

    err = client.post("/v1/chat", json={"message": ""})
    assert err.status_code == 422
    body = err.json()
    assert "error" in body
    assert body["error"]["code"] == "validation_error"
    assert "request_id" in body["error"]


@pytest.mark.contract
def test_openapi_snapshot_matches(client: TestClient) -> None:
    live_schema = client.app.openapi()
    if not OPENAPI_SNAPSHOT.exists():
        pytest.skip("OpenAPI snapshot not generated yet")
    saved_schema = json.loads(OPENAPI_SNAPSHOT.read_text(encoding="utf-8"))
    assert live_schema == saved_schema
