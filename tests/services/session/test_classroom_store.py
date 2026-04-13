from __future__ import annotations

from deeptutor.services.session.sqlite_store import SQLiteSessionStore


async def test_sqlite_store_persists_classroom_sessions(tmp_path) -> None:
    store = SQLiteSessionStore(db_path=tmp_path / "chat_history.db")
    session = await store.create_session(title="Vectors", session_id="unified_vectors")

    created = await store.create_classroom_session(
        session_id=session["id"],
        job_id="job_openmaic_1",
        source_message_ids=[1, 2],
        topic="Vector dot product",
        goal="Build intuition",
        language="en",
        learner_level="beginner",
        teaching_style="encouraging + clear + visual",
        kb_context=["Chapter 2 summary"],
        memory_summary="Prefers visual explanations",
        preferred_output_scenes=["slides", "quiz", "discussion"],
        poll_url="https://openmaic.example/api/generate-classroom/job_openmaic_1",
        estimated_ready_seconds=25,
        status="queued",
    )

    assert created["job_id"] == "job_openmaic_1"
    assert created["topic"] == "Vector dot product"
    assert created["source_message_ids"] == [1, 2]

    updated = await store.update_classroom_session(
        "job_openmaic_1",
        status="succeeded",
        classroom_id="classroom_123",
        classroom_url="https://openmaic.example/classroom/classroom_123",
        remote_payload={"status": "succeeded"},
    )

    assert updated is True

    saved = await store.get_classroom_session("job_openmaic_1")
    assert saved is not None
    assert saved["status"] == "succeeded"
    assert saved["classroom_id"] == "classroom_123"
    assert saved["classroom_url"] == "https://openmaic.example/classroom/classroom_123"
    assert saved["remote_payload"] == {"status": "succeeded"}

    listed = await store.list_classroom_sessions("unified_vectors")
    assert [item["job_id"] for item in listed] == ["job_openmaic_1"]
