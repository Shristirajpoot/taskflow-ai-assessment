"""
Domain models — enforce valid states at the database level.
Uses SQLAlchemy ORM with explicit constraints and enums.
"""
from __future__ import annotations

import enum
from datetime import datetime, timezone
from typing import Optional

from .database import db


class Priority(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Status(str, enum.Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    ARCHIVED = "archived"


class Project(db.Model):
    """A container that groups related tasks."""

    __tablename__ = "projects"

    id: int = db.Column(db.Integer, primary_key=True)
    name: str = db.Column(db.String(120), nullable=False)
    description: Optional[str] = db.Column(db.Text, nullable=True)
    color: str = db.Column(db.String(7), nullable=False, default="#6366f1")  # hex colour
    created_at: datetime = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    tasks = db.relationship("Task", back_populates="project", cascade="all, delete-orphan")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "color": self.color,
            "created_at": self.created_at.isoformat(),
            "task_count": len(self.tasks),
        }


class Task(db.Model):
    """
    A unit of work.

    Business rules enforced here:
    - title is mandatory and non-empty
    - status transitions are validated in service layer
    - due_date, if set, must be a valid datetime
    """

    __tablename__ = "tasks"

    id: int = db.Column(db.Integer, primary_key=True)
    title: str = db.Column(db.String(200), nullable=False)
    description: Optional[str] = db.Column(db.Text, nullable=True)
    status: str = db.Column(
        db.Enum(Status), nullable=False, default=Status.TODO
    )
    priority: str = db.Column(
        db.Enum(Priority), nullable=False, default=Priority.MEDIUM
    )
    due_date: Optional[datetime] = db.Column(db.DateTime, nullable=True)
    ai_priority_score: Optional[float] = db.Column(db.Float, nullable=True)
    ai_suggestion: Optional[str] = db.Column(db.Text, nullable=True)
    project_id: Optional[int] = db.Column(
        db.Integer, db.ForeignKey("projects.id", ondelete="CASCADE"), nullable=True
    )
    created_at: datetime = db.Column(
        db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc)
    )
    updated_at: datetime = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    project = db.relationship("Project", back_populates="tasks")

    # Valid state transitions — prevents illegal moves
    _ALLOWED_TRANSITIONS: dict[Status, set[Status]] = {
        Status.TODO: {Status.IN_PROGRESS, Status.ARCHIVED},
        Status.IN_PROGRESS: {Status.DONE, Status.TODO, Status.ARCHIVED},
        Status.DONE: {Status.ARCHIVED},
        Status.ARCHIVED: set(),  # terminal state
    }

    def can_transition_to(self, new_status: Status) -> bool:
        current = Status(self.status)
        return new_status in self._ALLOWED_TRANSITIONS.get(current, set())

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status.value if isinstance(self.status, Status) else self.status,
            "priority": self.priority.value if isinstance(self.priority, Priority) else self.priority,
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "ai_priority_score": self.ai_priority_score,
            "ai_suggestion": self.ai_suggestion,
            "project_id": self.project_id,
            "project_name": self.project.name if self.project else None,
            "project_color": self.project.color if self.project else None,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }
