from __future__ import annotations

from datetime import datetime
from uuid import UUID

from flask import Blueprint, jsonify, request

from ..models import Workflow, WorkflowRun, WorkflowRunStatusEnum, WorkflowVersion
from ..tasks.execute import execute_workflow
from ..utils.db import SessionLocal


api_bp = Blueprint("api", __name__)


@api_bp.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "timestamp": datetime.utcnow().isoformat()})


@api_bp.route("/workflows", methods=["GET"])
def list_workflows():
    session = SessionLocal()
    try:
        workflows = session.query(Workflow).all()
        data = [
            {
                "id": str(w.id),
                "name": w.name,
                "description": w.description,
                "created_at": w.created_at.isoformat(),
            }
            for w in workflows
        ]
        return jsonify(data)
    finally:
        session.close()


@api_bp.route("/workflows", methods=["POST"])
def create_workflow():
    payload = request.get_json(force=True)
    name = payload["name"]
    description = payload.get("description")
    definition = payload["definition"]

    session = SessionLocal()
    try:
        wf = Workflow(name=name, description=description)
        session.add(wf)
        session.flush()

        version = WorkflowVersion(
            workflow_id=wf.id,
            version=1,
            definition=definition,
        )
        session.add(version)
        session.commit()

        return jsonify({"id": str(wf.id), "version_id": str(version.id)}), 201
    finally:
        session.close()


@api_bp.route("/workflows/<workflow_id>/versions", methods=["POST"])
def create_workflow_version(workflow_id: str):
    payload = request.get_json(force=True)
    definition = payload["definition"]

    session = SessionLocal()
    try:
        wf = session.get(Workflow, UUID(workflow_id))
        if not wf:
            return jsonify({"error": "workflow_not_found"}), 404

        latest = (
            session.query(WorkflowVersion)
            .filter(WorkflowVersion.workflow_id == wf.id)
            .order_by(WorkflowVersion.version.desc())
            .first()
        )
        next_ver = (latest.version if latest else 0) + 1

        version = WorkflowVersion(
            workflow_id=wf.id,
            version=next_ver,
            definition=definition,
        )
        session.add(version)
        session.commit()
        return jsonify({"version_id": str(version.id), "version": version.version}), 201
    finally:
        session.close()


@api_bp.route("/workflows/<workflow_id>/trigger", methods=["POST"])
def trigger_workflow(workflow_id: str):
    payload = request.get_json(force=True)
    input_data = payload.get("input", {})

    session = SessionLocal()
    try:
        wf = session.get(Workflow, UUID(workflow_id))
        if not wf:
            return jsonify({"error": "workflow_not_found"}), 404

        version = (
            session.query(WorkflowVersion)
            .filter(WorkflowVersion.workflow_id == wf.id)
            .order_by(WorkflowVersion.version.desc())
            .first()
        )
        if not version:
            return jsonify({"error": "no_version"}), 400

        run = WorkflowRun(
            workflow_version_id=version.id,
            status=WorkflowRunStatusEnum.PENDING.value,
            input_data=input_data,
        )
        session.add(run)
        session.commit()

        async_result = execute_workflow.delay(str(run.id), input_data)

        return jsonify({"run_id": str(run.id), "task_id": async_result.id}), 202
    finally:
        session.close()


@api_bp.route("/runs/<run_id>", methods=["GET"])
def get_run(run_id: str):
    session = SessionLocal()
    try:
        run = session.get(WorkflowRun, UUID(run_id))
        if not run:
            return jsonify({"error": "run_not_found"}), 404

        return jsonify(
            {
                "id": str(run.id),
                "status": run.status,
                "input": run.input_data,
                "output": run.output_data,
                "created_at": run.created_at.isoformat(),
                "started_at": run.started_at.isoformat() if run.started_at else None,
                "finished_at": run.finished_at.isoformat() if run.finished_at else None,
            }
        )
    finally:
        session.close()

