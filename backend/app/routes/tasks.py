"""
Task routes — CRUD for tasks with status-transition enforcement.
"""
import logging
from datetime import datetime
from flask import Blueprint, request, jsonify
from marshmallow import ValidationError

from ..database import db
from ..models import Task, Status
from ..schemas import TaskCreateSchema, TaskUpdateSchema

logger = logging.getLogger(__name__)
tasks_bp = Blueprint("tasks", __name__)

_create_schema = TaskCreateSchema()
_update_schema = TaskUpdateSchema()


def _not_found(task_id: int):
    return jsonify({"error": f"Task {task_id} not found"}), 404


@tasks_bp.get("/")
def list_tasks():
    """Return all tasks, optionally filtered by project_id or status."""
    project_id = request.args.get("project_id", type=int)
    status = request.args.get("status")

    query = Task.query
    if project_id is not None:
        query = query.filter_by(project_id=project_id)
    if status:
        if status not in {s.value for s in Status}:
            return jsonify({"error": f"Invalid status '{status}'"}), 400
        query = query.filter_by(status=status)

    tasks = query.order_by(Task.created_at.desc()).all()
    return jsonify([t.to_dict() for t in tasks])


@tasks_bp.post("/")
def create_task():
    """Create a new task after schema validation."""
    try:
        data = _create_schema.load(request.get_json(force=True) or {})
    except ValidationError as exc:
        logger.warning("Task create validation error: %s", exc.messages)
        return jsonify({"error": exc.messages}), 422

    due_date = None
    if data.get("due_date"):
        due_date = datetime.fromisoformat(data["due_date"])

    task = Task(
        title=data["title"],
        description=data.get("description"),
        status=data["status"],
        priority=data["priority"],
        due_date=due_date,
        project_id=data.get("project_id"),
    )
    db.session.add(task)
    db.session.commit()
    logger.info("Created task id=%s title=%r", task.id, task.title)
    return jsonify(task.to_dict()), 201


@tasks_bp.get("/<int:task_id>")
def get_task(task_id: int):
    task = Task.query.get(task_id)
    if task is None:
        return _not_found(task_id)
    return jsonify(task.to_dict())


@tasks_bp.patch("/<int:task_id>")
def update_task(task_id: int):
    """Partial update — enforces status-transition rules."""
    task = Task.query.get(task_id)
    if task is None:
        return _not_found(task_id)

    try:
        data = _update_schema.load(request.get_json(force=True) or {}, partial=True)
    except ValidationError as exc:
        logger.warning("Task update validation error: %s", exc.messages)
        return jsonify({"error": exc.messages}), 422

    # Status transition guard
    if "status" in data:
        new_status = Status(data["status"])
        if not task.can_transition_to(new_status):
            current = task.status.value if isinstance(task.status, Status) else task.status
            return jsonify(
                {"error": f"Cannot transition from '{current}' to '{new_status.value}'"}
            ), 409

    for field, value in data.items():
        if field == "due_date":
            setattr(task, field, datetime.fromisoformat(value) if value else None)
        else:
            setattr(task, field, value)

    task.updated_at = datetime.utcnow()
    db.session.commit()
    logger.info("Updated task id=%s", task.id)
    return jsonify(task.to_dict())


@tasks_bp.delete("/<int:task_id>")
def delete_task(task_id: int):
    task = Task.query.get(task_id)
    if task is None:
        return _not_found(task_id)
    db.session.delete(task)
    db.session.commit()
    logger.info("Deleted task id=%s", task_id)
    return jsonify({"message": f"Task {task_id} deleted"}), 200
