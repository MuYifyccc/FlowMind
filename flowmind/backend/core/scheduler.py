from __future__ import annotations

from dataclasses import dataclass

from ..tasks.execute import execute_workflow


@dataclass
class ScheduledJob:
    run_id: str
    task_id: str


class WorkflowScheduler:
    """
    任务调度封装层，后续可扩展：
    - 定时触发
    - 重试 / 终止
    """

    def enqueue(self, run_id: str, input_data: dict) -> ScheduledJob:
        async_result = execute_workflow.delay(run_id, input_data)
        return ScheduledJob(run_id=run_id, task_id=async_result.id)

