from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import os
import time
from typing import Any

import httpx
from pydantic import BaseModel, Field

from deeptutor.services.memory import get_memory_service
from deeptutor.services.notebook import RecordType, get_notebook_manager
from deeptutor.services.session import get_sqlite_session_store

DEFAULT_SCENES = ["slides", "quiz", "discussion"]
DEFAULT_TEACHING_STYLE = "encouraging + clear + visual"
DEFAULT_CLASSROOM_NOTEBOOK = "Interactive Classrooms"


class OpenMAICError(RuntimeError):
    """Base integration error."""


class OpenMAICConfigError(OpenMAICError):
    """Raised when OpenMAIC settings are missing."""


class OpenMAICUpstreamError(OpenMAICError):
    """Raised when the OpenMAIC server returns an error."""


class CreateInteractiveClassroomRequest(BaseModel):
    session_id: str = Field(..., min_length=1)
    source_message_ids: list[int] = Field(default_factory=list)
    topic: str = Field(..., min_length=1)
    goal: str = ""
    language: str = "en"
    duration_minutes: int = Field(default=20, ge=5, le=120)
    learner_level: str = ""
    teaching_style: str = DEFAULT_TEACHING_STYLE
    kb_context: list[str] = Field(default_factory=list)
    memory_summary: str = ""
    preferred_output_scenes: list[str] = Field(default_factory=lambda: list(DEFAULT_SCENES))
    assistant_message: str = ""


class QuizResultItem(BaseModel):
    question_id: str = ""
    question: str = ""
    user_answer: str = ""
    correct_answer: str = ""
    is_correct: bool = False


class InteractiveClassroomResult(BaseModel):
    job_id: str
    classroom_id: str = ""
    session_id: str = Field(..., min_length=1)
    covered_concepts: list[str] = Field(default_factory=list)
    quiz_results: list[QuizResultItem] = Field(default_factory=list)
    weak_concepts: list[str] = Field(default_factory=list)
    student_questions: list[str] = Field(default_factory=list)
    teacher_summary: str = Field(..., min_length=1)
    recommended_next_steps: list[str] = Field(default_factory=list)
    artifacts: dict[str, Any] = Field(default_factory=dict)
    completed_at: str = Field(default_factory=lambda: datetime.now().astimezone().isoformat())


@dataclass(slots=True)
class OpenMAICSettings:
    base_url: str
    generate_path: str = "/api/generate-classroom"
    job_path_template: str = "/api/generate-classroom/{job_id}"
    api_key: str = ""
    timeout_seconds: float = 45.0

    @classmethod
    def from_env(cls) -> "OpenMAICSettings":
        base_url = str(os.getenv("OPENMAIC_BASE_URL", "")).strip().rstrip("/")
        if not base_url:
            raise OpenMAICConfigError(
                "OPENMAIC_BASE_URL is not configured. Set it to your hosted OpenMAIC server.",
            )
        generate_path = str(
            os.getenv("OPENMAIC_GENERATE_PATH", "/api/generate-classroom"),
        ).strip() or "/api/generate-classroom"
        job_path_template = str(
            os.getenv("OPENMAIC_JOB_PATH_TEMPLATE", "/api/generate-classroom/{job_id}"),
        ).strip() or "/api/generate-classroom/{job_id}"
        timeout_raw = str(os.getenv("OPENMAIC_TIMEOUT_SECONDS", "45")).strip()
        try:
            timeout_seconds = float(timeout_raw)
        except ValueError as exc:  # pragma: no cover
            raise OpenMAICConfigError("OPENMAIC_TIMEOUT_SECONDS must be numeric.") from exc
        return cls(
            base_url=base_url,
            generate_path=generate_path,
            job_path_template=job_path_template,
            api_key=str(os.getenv("OPENMAIC_API_KEY", "")).strip(),
            timeout_seconds=max(timeout_seconds, 5.0),
        )


class ClassroomIntentBuilder:
    """Convert a DeepTutor chat state into an OpenMAIC generation request."""

    def build_openmaic_payload(self, request: CreateInteractiveClassroomRequest) -> dict[str, Any]:
        topic = request.topic.strip()
        goal = request.goal.strip() or "Turn the current discussion into an interactive lesson."
        learner_level = request.learner_level.strip() or "unknown"
        teaching_style = request.teaching_style.strip() or DEFAULT_TEACHING_STYLE
        kb_context = [item.strip() for item in request.kb_context if str(item).strip()]
        memory_summary = request.memory_summary.strip()
        preferred_scenes = request.preferred_output_scenes or list(DEFAULT_SCENES)

        lines = [
            "Create an interactive classroom for the following learner context.",
            f"Topic: {topic}",
            f"Goal: {goal}",
            f"Learner level: {learner_level}",
            f"Teaching style: {teaching_style}",
            f"Target duration: {request.duration_minutes} minutes",
            f"Preferred output scenes: {', '.join(preferred_scenes)}",
        ]
        if request.assistant_message.strip():
            lines.extend(["", "Latest tutor explanation:", request.assistant_message.strip()])
        if kb_context:
            lines.extend(["", "Knowledge-base grounding:"])
            lines.extend(f"- {item}" for item in kb_context)
        if memory_summary:
            lines.extend(["", "Learner memory summary:", memory_summary])

        return {
            "requirement": "\n".join(lines).strip(),
            "language": self._normalize_language(request.language),
            "enableWebSearch": False,
            "enableImageGeneration": False,
            "enableVideoGeneration": False,
            "enableTTS": False,
            "agentMode": "default",
        }

    @staticmethod
    def _normalize_language(language: str) -> str:
        normalized = str(language or "").strip().lower()
        return "en-US" if normalized.startswith("en") else "zh-CN"


class OpenMAICAdapter:
    """HTTP client for OpenMAIC classroom generation."""

    def __init__(
        self,
        settings: OpenMAICSettings | None = None,
        *,
        http_client: httpx.AsyncClient | None = None,
        intent_builder: ClassroomIntentBuilder | None = None,
    ) -> None:
        self.settings = settings or OpenMAICSettings.from_env()
        self._client = http_client
        self.intent_builder = intent_builder or ClassroomIntentBuilder()

    async def create_job(self, request: CreateInteractiveClassroomRequest) -> dict[str, Any]:
        payload = self.intent_builder.build_openmaic_payload(request)
        data = await self._request_json(
            "POST",
            self._absolute_url(self.settings.generate_path),
            json=payload,
        )
        job_id = str(data.get("jobId") or data.get("job_id") or "").strip()
        if not job_id:
            raise OpenMAICUpstreamError("OpenMAIC did not return a job id.")
        poll_url = str(data.get("pollUrl") or data.get("poll_url") or "").strip()
        if not poll_url:
            poll_url = self._absolute_url(self.settings.job_path_template.format(job_id=job_id))
        poll_interval_ms = int(data.get("pollIntervalMs") or data.get("poll_interval_ms") or 0)
        result = data.get("result") or {}
        return {
            "job_id": job_id,
            "status": str(data.get("status") or "queued"),
            "poll_url": poll_url,
            "estimated_ready_seconds": max(poll_interval_ms // 1000, 5),
            "classroom_id": str(result.get("id") or result.get("classroom_id") or "").strip(),
            "classroom_url": str(result.get("url") or result.get("classroom_url") or "").strip(),
            "remote_payload": data,
        }

    async def get_job(self, job_id: str, poll_url: str | None = None) -> dict[str, Any]:
        target = poll_url or self._absolute_url(self.settings.job_path_template.format(job_id=job_id))
        data = await self._request_json("GET", target)
        result = data.get("result") or {}
        error = data.get("error") or {}
        return {
            "job_id": str(data.get("jobId") or data.get("job_id") or job_id),
            "status": str(data.get("status") or "queued"),
            "poll_url": str(data.get("pollUrl") or data.get("poll_url") or target),
            "estimated_ready_seconds": max(
                int(data.get("pollIntervalMs") or data.get("poll_interval_ms") or 0) // 1000,
                5,
            ),
            "classroom_id": str(result.get("id") or result.get("classroom_id") or "").strip(),
            "classroom_url": str(result.get("url") or result.get("classroom_url") or "").strip(),
            "message": str(data.get("message") or ""),
            "step": str(data.get("step") or ""),
            "progress": int(data.get("progress") or 0),
            "done": bool(
                data.get("done")
                or str(data.get("status") or "").strip() in {"succeeded", "failed"}
            ),
            "error_message": str(
                error.get("error") or error.get("message") or data.get("errorMessage") or ""
            ),
            "remote_payload": data,
            "remote_result": result,
        }

    async def _request_json(self, method: str, url: str, **kwargs: Any) -> dict[str, Any]:
        headers = dict(kwargs.pop("headers", {}) or {})
        if self.settings.api_key:
            headers["Authorization"] = f"Bearer {self.settings.api_key}"
        client = self._client or httpx.AsyncClient(timeout=self.settings.timeout_seconds)
        owns_client = self._client is None
        try:
            response = await client.request(method, url, headers=headers, **kwargs)
            data = response.json()
        except httpx.HTTPError as exc:
            raise OpenMAICUpstreamError(f"OpenMAIC request failed: {exc}") from exc
        except ValueError as exc:
            raise OpenMAICUpstreamError("OpenMAIC returned invalid JSON.") from exc
        finally:
            if owns_client:
                await client.aclose()

        if not response.is_success or data.get("success") is False:
            raise OpenMAICUpstreamError(
                str(
                    data.get("error")
                    or data.get("details")
                    or f"OpenMAIC request failed with status {response.status_code}",
                )
            )
        return data

    def _absolute_url(self, path: str) -> str:
        if path.startswith("http://") or path.startswith("https://"):
            return path
        normalized = path if path.startswith("/") else f"/{path}"
        return f"{self.settings.base_url}{normalized}"


class ClassroomIntegrationService:
    def __init__(
        self,
        *,
        store=None,
        notebook_manager=None,
        memory_service=None,
        adapter: OpenMAICAdapter | None = None,
        intent_builder: ClassroomIntentBuilder | None = None,
    ) -> None:
        self.store = store or get_sqlite_session_store()
        self.notebooks = notebook_manager or get_notebook_manager()
        self.memory = memory_service or get_memory_service()
        self.intent_builder = intent_builder or ClassroomIntentBuilder()
        self._adapter = adapter

    @property
    def adapter(self) -> OpenMAICAdapter:
        if self._adapter is None:
            self._adapter = OpenMAICAdapter(intent_builder=self.intent_builder)
        return self._adapter

    async def create_openmaic_job(self, payload: CreateInteractiveClassroomRequest) -> dict[str, Any]:
        session = await self.store.get_session(payload.session_id)
        if session is None:
            raise KeyError(f"Session not found: {payload.session_id}")

        source_message_ids = list(payload.source_message_ids)
        if not source_message_ids:
            context_messages = await self.store.get_messages_for_context(payload.session_id)
            source_message_ids = [
                int(item["id"])
                for item in context_messages[-2:]
                if str(item.get("id", "")).strip()
            ]

        request = payload.model_copy(
            update={
                "source_message_ids": source_message_ids,
                "memory_summary": payload.memory_summary.strip()
                or self.memory.build_memory_context(max_chars=1400),
            }
        )
        remote = await self.adapter.create_job(request)
        await self.store.create_classroom_session(
            session_id=request.session_id,
            job_id=remote["job_id"],
            source_message_ids=request.source_message_ids,
            topic=request.topic,
            goal=request.goal,
            language=request.language,
            learner_level=request.learner_level,
            teaching_style=request.teaching_style,
            kb_context=request.kb_context,
            memory_summary=request.memory_summary,
            preferred_output_scenes=request.preferred_output_scenes,
            poll_url=remote.get("poll_url", ""),
            estimated_ready_seconds=remote.get("estimated_ready_seconds", 0),
            status=remote.get("status", "queued"),
            classroom_id=remote.get("classroom_id", ""),
            classroom_url=remote.get("classroom_url", ""),
            remote_payload=remote.get("remote_payload", {}),
        )
        return await self.get_openmaic_job(remote["job_id"], sync_remote=False) or remote

    async def list_session_jobs(self, session_id: str, limit: int = 20) -> list[dict[str, Any]]:
        return await self.store.list_classroom_sessions(session_id, limit=limit)

    async def get_openmaic_job(self, job_id: str, *, sync_remote: bool = True) -> dict[str, Any] | None:
        local = await self.store.get_classroom_session(job_id)
        if local is None:
            return None
        if not sync_remote or local["status"] in {"succeeded", "failed", "completed"}:
            return local

        remote = await self.adapter.get_job(job_id, poll_url=local.get("poll_url") or None)
        await self.store.update_classroom_session(
            job_id,
            status=remote.get("status", local["status"]),
            classroom_id=remote.get("classroom_id", local.get("classroom_id", "")),
            classroom_url=remote.get("classroom_url", local.get("classroom_url", "")),
            poll_url=remote.get("poll_url", local.get("poll_url", "")),
            estimated_ready_seconds=remote.get(
                "estimated_ready_seconds",
                local.get("estimated_ready_seconds", 0),
            ),
            remote_payload=remote.get("remote_payload", {}),
            error_message=remote.get("error_message", ""),
        )
        return await self.store.get_classroom_session(job_id)

    async def save_interactive_result(
        self,
        job_id: str,
        payload: InteractiveClassroomResult,
    ) -> dict[str, Any]:
        classroom = await self.store.get_classroom_session(job_id)
        if classroom is None:
            raise KeyError(f"Classroom session not found: {job_id}")
        if classroom.get("sync_status") == "synced":
            return classroom

        title = f"Interactive Classroom: {classroom['topic']}".strip()
        classroom_markdown = self._build_classroom_markdown(classroom, payload)
        notebook_id = self._ensure_classroom_notebook()
        self.notebooks.add_record(
            notebook_ids=[notebook_id],
            record_type=RecordType.CLASSROOM,
            title=title,
            summary=payload.teacher_summary,
            user_query=classroom["goal"] or classroom["topic"],
            output=classroom_markdown,
            metadata={
                "source": "openmaic",
                "job_id": job_id,
                "classroom_id": payload.classroom_id,
                "completed_at": payload.completed_at,
                "artifacts": payload.artifacts,
                "ui_language": classroom.get("language", "en"),
            },
            kb_name=None,
        )
        await self.store.add_message(
            session_id=classroom["session_id"],
            role="assistant",
            content=classroom_markdown,
            capability="chat",
        )
        await self.memory.refresh_from_session(
            classroom["session_id"],
            language=classroom.get("language", "en"),
        )
        await self.store.update_classroom_session(
            job_id,
            status="completed",
            sync_status="synced",
            result=payload.model_dump(),
            synced_at=time.time(),
            classroom_id=payload.classroom_id or classroom.get("classroom_id", ""),
            classroom_url=str(
                payload.artifacts.get("classroom_url") or classroom.get("classroom_url", "")
            ).strip(),
            follow_up_status="pending",
        )
        updated = await self.store.get_classroom_session(job_id)
        if updated is None:  # pragma: no cover
            raise KeyError(f"Classroom session disappeared: {job_id}")
        return updated

    def _ensure_classroom_notebook(self) -> str:
        for notebook in self.notebooks.list_notebooks():
            if notebook.get("name") == DEFAULT_CLASSROOM_NOTEBOOK:
                return notebook["id"]
        notebook = self.notebooks.create_notebook(
            DEFAULT_CLASSROOM_NOTEBOOK,
            description="Saved results from OpenMAIC interactive classrooms.",
            color="#8B5CF6",
            icon="graduation-cap",
        )
        return notebook["id"]

    @staticmethod
    def _build_classroom_markdown(
        classroom: dict[str, Any],
        payload: InteractiveClassroomResult,
    ) -> str:
        lines = [
            f"# {classroom['topic']}",
            "",
            f"**Goal:** {classroom.get('goal') or classroom['topic']}",
            f"**Completed At:** {payload.completed_at}",
            "",
            "## Teacher Summary",
            payload.teacher_summary.strip(),
        ]
        if payload.covered_concepts:
            lines.extend(["", "## Covered Concepts"])
            lines.extend(f"- {item}" for item in payload.covered_concepts)
        if payload.weak_concepts:
            lines.extend(["", "## Weak Concepts"])
            lines.extend(f"- {item}" for item in payload.weak_concepts)
        if payload.student_questions:
            lines.extend(["", "## Student Questions"])
            lines.extend(f"- {item}" for item in payload.student_questions)
        if payload.recommended_next_steps:
            lines.extend(["", "## Recommended Next Steps"])
            lines.extend(f"- {item}" for item in payload.recommended_next_steps)
        classroom_url = str(
            payload.artifacts.get("classroom_url") or classroom.get("classroom_url", "")
        ).strip()
        if classroom_url:
            lines.extend(["", "## Classroom Link", classroom_url])
        return "\n".join(lines).strip()


_instance: ClassroomIntegrationService | None = None


def get_classroom_integration_service() -> ClassroomIntegrationService:
    global _instance
    if _instance is None:
        _instance = ClassroomIntegrationService()
    return _instance
