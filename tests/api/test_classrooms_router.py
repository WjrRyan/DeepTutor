from __future__ import annotations

import importlib

import pytest

pytest.importorskip("fastapi")

FastAPI = pytest.importorskip("fastapi").FastAPI
TestClient = pytest.importorskip("fastapi.testclient").TestClient
router = importlib.import_module("deeptutor.api.routers.classrooms").router


def _build_app() -> FastAPI:
    app = FastAPI()
    app.include_router(router, prefix="/api/v1/classrooms")
    return app


def test_classrooms_router_creates_openmaic_job(monkeypatch) -> None:
    class FakeService:
        async def create_openmaic_job(self, payload):  # noqa: ANN001
            assert payload.topic == "Vector dot product"
            return {
                "job_id": "job_123",
                "status": "queued",
                "poll_url": "/api/v1/classrooms/openmaic/job_123",
                "estimated_ready_seconds": 20,
            }

    monkeypatch.setattr(
        "deeptutor.api.routers.classrooms.get_classroom_integration_service",
        lambda: FakeService(),
    )

    with TestClient(_build_app()) as client:
        response = client.post(
            "/api/v1/classrooms/openmaic",
            json={
                "session_id": "unified_1",
                "source_message_ids": [1, 2],
                "topic": "Vector dot product",
                "goal": "Build intuition",
                "language": "en",
                "kb_context": ["chapter 2"],
                "preferred_output_scenes": ["slides", "quiz", "discussion"],
            },
        )

    assert response.status_code == 202
    body = response.json()
    assert body["job_id"] == "job_123"
    assert body["status"] == "queued"


def test_classrooms_router_lists_session_jobs(monkeypatch) -> None:
    class FakeService:
        async def list_session_jobs(self, session_id: str, limit: int = 20):  # noqa: ARG002
            assert session_id == "unified_1"
            return [{"job_id": "job_123", "status": "queued"}]

    monkeypatch.setattr(
        "deeptutor.api.routers.classrooms.get_classroom_integration_service",
        lambda: FakeService(),
    )

    with TestClient(_build_app()) as client:
        response = client.get("/api/v1/classrooms", params={"session_id": "unified_1"})

    assert response.status_code == 200
    assert response.json()["classrooms"] == [{"job_id": "job_123", "status": "queued"}]


def test_classrooms_router_records_result(monkeypatch) -> None:
    class FakeService:
        async def save_interactive_result(self, job_id: str, payload):  # noqa: ANN001
            assert job_id == "job_123"
            assert payload.teacher_summary == "You covered vectors and dot products."
            return {
                "job_id": job_id,
                "sync_status": "synced",
                "result": {
                    "teacher_summary": payload.teacher_summary,
                    "recommended_next_steps": payload.recommended_next_steps,
                },
            }

    monkeypatch.setattr(
        "deeptutor.api.routers.classrooms.get_classroom_integration_service",
        lambda: FakeService(),
    )

    with TestClient(_build_app()) as client:
        response = client.post(
            "/api/v1/classrooms/openmaic/job_123/result",
            json={
                "job_id": "job_123",
                "classroom_id": "classroom_123",
                "session_id": "unified_1",
                "covered_concepts": ["vectors", "dot product"],
                "quiz_results": [],
                "weak_concepts": ["projection"],
                "student_questions": ["Why does sign matter?"],
                "teacher_summary": "You covered vectors and dot products.",
                "recommended_next_steps": ["Review projections"],
                "artifacts": {"classroom_url": "https://openmaic.example/classroom/classroom_123"},
                "completed_at": "2026-04-12T13:20:00+08:00",
            },
        )

    assert response.status_code == 200
    body = response.json()
    assert body["sync_status"] == "synced"
    assert body["result"]["recommended_next_steps"] == ["Review projections"]
