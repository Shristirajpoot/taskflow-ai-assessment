"""
Project routes — CRUD for projects.
Deletion cascades to tasks via DB constraint.
"""
import logging
from flask import Blueprint, request, jsonify
from marshmallow import ValidationError

from ..database import db
from ..models import Project
from ..schemas import ProjectCreateSchema, ProjectUpdateSchema

logger = logging.getLogger(__name__)
projects_bp = Blueprint("projects", __name__)

_create_schema = ProjectCreateSchema()
_update_schema = ProjectUpdateSchema()


@projects_bp.get("/")
def list_projects():
    projects = Project.query.order_by(Project.created_at.desc()).all()
    return jsonify([p.to_dict() for p in projects])


@projects_bp.post("/")
def create_project():
    try:
        data = _create_schema.load(request.get_json(force=True) or {})
    except ValidationError as exc:
        return jsonify({"error": exc.messages}), 422

    project = Project(**data)
    db.session.add(project)
    db.session.commit()
    logger.info("Created project id=%s name=%r", project.id, project.name)
    return jsonify(project.to_dict()), 201


@projects_bp.get("/<int:project_id>")
def get_project(project_id: int):
    project = Project.query.get(project_id)
    if project is None:
        return jsonify({"error": f"Project {project_id} not found"}), 404
    return jsonify(project.to_dict())


@projects_bp.patch("/<int:project_id>")
def update_project(project_id: int):
    project = Project.query.get(project_id)
    if project is None:
        return jsonify({"error": f"Project {project_id} not found"}), 404

    try:
        data = _update_schema.load(request.get_json(force=True) or {}, partial=True)
    except ValidationError as exc:
        return jsonify({"error": exc.messages}), 422

    for field, value in data.items():
        setattr(project, field, value)
    db.session.commit()
    return jsonify(project.to_dict())


@projects_bp.delete("/<int:project_id>")
def delete_project(project_id: int):
    project = Project.query.get(project_id)
    if project is None:
        return jsonify({"error": f"Project {project_id} not found"}), 404
    db.session.delete(project)
    db.session.commit()
    logger.info("Deleted project id=%s (cascade to tasks)", project_id)
    return jsonify({"message": f"Project {project_id} deleted"}), 200
