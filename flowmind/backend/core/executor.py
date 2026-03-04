from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict

from ..models import NodeExecutionLog, WorkflowRun
from ..utils.db import SessionLocal
from .dag import WorkflowDAG, build_dag, topological_sort
from ..nodes.registry import get_node_executor


@dataclass
class ExecutionContext:
    run_id: str
    data: Dict[str, Any] = field(default_factory=dict)


class WorkflowExecutor:
    def __init__(self, run: WorkflowRun):
        self.run = run
        self.definition = run.workflow_version.definition
        self.dag: WorkflowDAG = build_dag(self.definition)

    def execute(self, input_data: dict) -> dict:
        ctx = ExecutionContext(run_id=str(self.run.id), data={"input": input_data})
        order = topological_sort(self.dag)

        session = SessionLocal()
        try:
            for key in order:
                node_def = self.dag.nodes[key]
                executor_cls = get_node_executor(node_def.type)
                executor = executor_cls(node_def.config)

                log = NodeExecutionLog(
                    run_id=self.run.id,
                    node_key=key,
                    started_at=datetime.utcnow(),
                    status="running",
                    input_snapshot=ctx.data.copy(),
                )
                session.add(log)
                session.flush()

                try:
                    result = executor.run(ctx.data)
                    ctx.data[key] = result
                    log.status = "success"
                    log.output_snapshot = result
                except Exception as exc:  # noqa: BLE001
                    log.status = "failed"
                    log.error = str(exc)
                    session.commit()
                    raise
                finally:
                    log.finished_at = datetime.utcnow()
                    session.commit()

            return ctx.data
        finally:
            session.close()
