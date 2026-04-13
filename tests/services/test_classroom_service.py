from __future__ import annotations

from deeptutor.services.classroom.service import (
    ClassroomIntentBuilder,
    CreateInteractiveClassroomRequest,
)


def test_classroom_intent_builder_formats_openmaic_requirement() -> None:
    builder = ClassroomIntentBuilder()
    request = CreateInteractiveClassroomRequest(
        session_id="unified_1",
        source_message_ids=[11, 12],
        topic="Vector dot product",
        goal="Help me understand the intuition and common mistakes",
        language="en",
        duration_minutes=20,
        learner_level="beginner",
        teaching_style="encouraging + clear + visual",
        kb_context=[
            "Chapter 2 explains vectors geometrically.",
            "The worked examples focus on projections.",
        ],
        memory_summary="Learner prefers concise explanations and visual analogies.",
        preferred_output_scenes=["slides", "quiz", "discussion"],
        assistant_message="The dot product measures aligned magnitude.",
    )

    payload = builder.build_openmaic_payload(request)

    assert payload["language"] == "en-US"
    assert "Vector dot product" in payload["requirement"]
    assert "Help me understand the intuition and common mistakes" in payload["requirement"]
    assert "Learner level: beginner" in payload["requirement"]
    assert "Teaching style: encouraging + clear + visual" in payload["requirement"]
    assert "Chapter 2 explains vectors geometrically." in payload["requirement"]
    assert "Learner prefers concise explanations and visual analogies." in payload["requirement"]
    assert "slides, quiz, discussion" in payload["requirement"]
