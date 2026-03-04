from __future__ import annotations

from datetime import datetime

from ..core.executor import WorkflowExecutor
from ..models import WorkflowRun, WorkflowRunStatusEnum
from ..utils.db import SessionLocal
from ..app import get_celery


celery = get_celery()


@celery.task(name="execute_workflow")
def execute_workflow(run_id: str, input_data: dict) -> dict:
    session = SessionLocal()
    try:
        run: WorkflowRun = session.get(WorkflowRun, run_id)  # type: ignore[arg-type]
        if not run:
            raise RuntimeError(f"WorkflowRun {run_id} not found")

        run.status = WorkflowRunStatusEnum.RUNNING.value
        run.started_at = datetime.utcnow()
        session.commit()

        executor = WorkflowExecutor(run)
        output = executor.execute(input_data)

        run.status = WorkflowRunStatusEnum.SUCCESS.value
        run.finished_at = datetime.utcnow()
        run.output_data = output
        session.commit()

        return output
    except Exception as exc:  # noqa: BLE001
        if "run" in locals():
            run.status = WorkflowRunStatusEnum.FAILED.value
            run.finished_at = datetime.utcnow()
            session.commit()
        raise exc
    finally:
        session.close()

