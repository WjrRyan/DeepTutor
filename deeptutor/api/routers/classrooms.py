from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from deeptutor.services.classroom import (
    CreateInteractiveClassroomRequest,
    InteractiveClassroomResult,
    OpenMAICConfigError,
    OpenMAICUpstreamError,
    get_classroom_integration_service,
)

router = APIRouter()


@router.get("")
async def list_classrooms(
    session_id: str = Query(..., min_length=1),
    limit: int = Query(default=20, ge=1, le=100),
):
    classrooms = await get_classroom_integration_service().list_session_jobs(session_id, limit=limit)
    return {"classrooms": classrooms}


@router.post("/openmaic", status_code=202)
async def create_openmaic_classroom(payload: CreateInteractiveClassroomRequest):
    try:
        return await get_classroom_integration_service().create_openmaic_job(payload)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except OpenMAICConfigError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except OpenMAICUpstreamError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/openmaic/{job_id}")
async def get_openmaic_classroom(job_id: str):
    try:
        classroom = await get_classroom_integration_service().get_openmaic_job(job_id)
    except OpenMAICConfigError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except OpenMAICUpstreamError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    if classroom is None:
        raise HTTPException(status_code=404, detail="Classroom session not found")
    return classroom


@router.post("/openmaic/{job_id}/result")
async def save_openmaic_result(job_id: str, payload: InteractiveClassroomResult):
    try:
        return await get_classroom_integration_service().save_interactive_result(job_id, payload)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
