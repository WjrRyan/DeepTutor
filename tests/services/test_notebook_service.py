"""Notebook service regression tests."""

from __future__ import annotations

from deeptutor.services.notebook.service import NotebookManager, RecordType


def test_add_record_accepts_enum_record_type(tmp_path) -> None:
    manager = NotebookManager(base_dir=str(tmp_path))
    notebook = manager.create_notebook("CLI test notebook")

    result = manager.add_record(
        notebook_ids=[notebook["id"]],
        record_type=RecordType.CO_WRITER,
        title="Sample",
        user_query="Sample",
        output="# Sample",
    )

    assert result["record"]["type"] == RecordType.CO_WRITER

    stored = manager.get_notebook(notebook["id"])
    assert stored is not None
    assert stored["records"][0]["type"] == "co_writer"


def test_add_record_accepts_classroom_record_type(tmp_path) -> None:
    manager = NotebookManager(base_dir=str(tmp_path))
    notebook = manager.create_notebook("Classroom notebook")

    result = manager.add_record(
        notebook_ids=[notebook["id"]],
        record_type="classroom",
        title="Interactive Classroom: Vectors",
        user_query="Turn vectors into an interactive classroom",
        output="## Covered Concepts\n- vectors\n- dot product",
    )

    assert result["record"]["type"] == "classroom"

    stored = manager.get_notebook(notebook["id"])
    assert stored is not None
    assert stored["records"][0]["type"] == "classroom"
