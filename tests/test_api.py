import io

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


def create_image():
    image = Image.new("RGB", (640, 480), color="white")

    buffer = io.BytesIO()
    image.save(buffer, format="JPEG")

    return buffer.getvalue()


def test_health(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["model_ready"] is True


def test_homepage(client):
    response = client.get("/")

    assert response.status_code == 200


def test_swagger(client):
    response = client.get("/docs")

    assert response.status_code == 200


def test_openapi(client):
    response = client.get("/openapi.json")

    assert response.status_code == 200
    assert "/api/analyze" in response.json()["paths"]


def test_missing_file(client):
    response = client.post("/api/analyze")

    assert response.status_code == 422


def test_invalid_image(client):
    response = client.post(
        "/api/analyze",
        files={
            "file": (
                "invalid.txt",
                b"invalid content",
                "text/plain"
            )
        }
    )

    assert response.status_code == 422


def test_invalid_zone(client):
    response = client.post(
        "/api/analyze?left=0.8&right=0.2",
        files={
            "file": (
                "test.jpg",
                create_image(),
                "image/jpeg"
            )
        }
    )

    assert response.status_code == 422


def test_invalid_confidence(client):
    response = client.post(
        "/api/analyze?confidence=1.5",
        files={
            "file": (
                "test.jpg",
                create_image(),
                "image/jpeg"
            )
        }
    )

    assert response.status_code == 422


def test_invalid_alert_limit(client):
    response = client.post(
        "/api/analyze?limit=0",
        files={
            "file": (
                "test.jpg",
                create_image(),
                "image/jpeg"
            )
        }
    )

    assert response.status_code == 422


def test_oversized_file(client):
    response = client.post(
        "/api/analyze",
        files={
            "file": (
                "large.jpg",
                b"x" * (8 * 1024 * 1024 + 1),
                "image/jpeg"
            )
        }
    )

    assert response.status_code == 413


def test_valid_analysis(client):
    response = client.post(
        "/api/analyze",
        files={
            "file": (
                "test.jpg",
                create_image(),
                "image/jpeg"
            )
        }
    )

    assert response.status_code == 200

    result = response.json()

    assert "objects" in result
    assert "counts" in result
    assert "total" in result
    assert "alert" in result

    assert result["total"] >= 0
    assert result["total"] == sum(result["counts"].values())
    assert isinstance(result["alert"], bool)

    assert "inference_time_ms" in result
    assert result["inference_time_ms"] >= 0