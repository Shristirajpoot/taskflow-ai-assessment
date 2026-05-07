"""
AI routes — rule-based priority scoring and task suggestions.

NOTE: No external API key required. We implement a deterministic scoring
algorithm that evaluates urgency (due date proximity), stated priority,
and description length/keywords. This keeps the app fully self-contained.

AI Guidance: The scoring logic is transparent, auditable, and documented.
"""
import logging
import re
from datetime import datetime, timezone
from flask import Blueprint, request, jsonify
from marshmallow import ValidationError

from ..database import db
from ..models import Task, Status, Priority
from ..schemas import AIQuerySchema

logger = logging.getLogger(__name__)
ai_bp = Blueprint("ai", __name__)

_schema = AIQuerySchema()

# Keyword signals that raise urgency
URGENCY_KEYWORDS = re.compile(
    r"\b(urgent|asap|critical|blocker|deadline|immediately|bug|error|crash|prod)\b",
    re.IGNORECASE,
)

# Keyword signals that lower urgency
ROUTINE_KEYWORDS = re.compile(
    r"\b(someday|later|nice.to.have|explore|refactor|cleanup|read|research)\b",
    re.IGNORECASE,
)


def _score_task(task: Task, now: datetime) -> float:
    """
    Compute a 0–100 priority score for a task.

    Factors:
      - Base priority enum          (0–40 points)
      - Due date proximity          (0–35 points)
      - Urgency keywords            (+15 points)
      - Routine keywords            (-10 points)
    """
    score = 0.0

    # Base from enum
    base = {
        Priority.LOW: 10,
        Priority.MEDIUM: 20,
        Priority.HIGH: 30,
        Priority.CRITICAL: 40,
    }
    priority_enum = Priority(task.priority) if isinstance(task.priority, str) else task.priority
    score += base.get(priority_enum, 20)

    # Due date proximity
    if task.due_date:
        due = task.due_date.replace(tzinfo=timezone.utc) if task.due_date.tzinfo is None else task.due_date
        delta_days = (due - now).total_seconds() / 86400
        if delta_days < 0:
            score += 35  # overdue — maximum urgency
        elif delta_days <= 1:
            score += 30
        elif delta_days <= 3:
            score += 20
        elif delta_days <= 7:
            score += 10
        elif delta_days <= 14:
            score += 5

    # Keyword analysis on title + description
    text = f"{task.title} {task.description or ''}"
    if URGENCY_KEYWORDS.search(text):
        score += 15
    if ROUTINE_KEYWORDS.search(text):
        score -= 10

    return max(0.0, min(100.0, round(score, 1)))


def _suggest(task: Task, score: float) -> str:
    """Generate a short, actionable AI suggestion based on score and state."""
    status = Status(task.status) if isinstance(task.status, str) else task.status

    if status == Status.DONE:
        return "Task is complete — consider archiving it."
    if status == Status.ARCHIVED:
        return "Task is archived."

    if score >= 80:
        return "🔴 Critical — address this immediately. Consider pairing with someone to unblock."
    if score >= 60:
        return "🟠 High urgency — schedule dedicated time today."
    if score >= 40:
        return "🟡 Moderate priority — plan this for the current sprint."
    return "🟢 Low urgency — safe to schedule for next week or later."


@ai_bp.post("/score")
def score_tasks():
    """
    Score and annotate tasks with AI priority scores and suggestions.
    Accepts optional task_ids list; defaults to all non-archived tasks.
    """
    try:
        data = _schema.load(request.get_json(force=True) or {})
    except ValidationError as exc:
        return jsonify({"error": exc.messages}), 422

    task_ids = data.get("task_ids")
    query = Task.query.filter(Task.status != Status.ARCHIVED)
    if task_ids:
        query = query.filter(Task.id.in_(task_ids))

    tasks = query.all()
    now = datetime.now(timezone.utc)
    results = []

    for task in tasks:
        score = _score_task(task, now)
        suggestion = _suggest(task, score)

        # Persist score and suggestion
        task.ai_priority_score = score
        task.ai_suggestion = suggestion
        results.append({**task.to_dict(), "ai_priority_score": score, "ai_suggestion": suggestion})

    db.session.commit()
    logger.info("AI scored %d tasks", len(tasks))

    # Sort by score descending for the response
    results.sort(key=lambda t: t["ai_priority_score"], reverse=True)
    return jsonify({"scored": len(results), "tasks": results})


@ai_bp.get("/summary")
def task_summary():
    """Return a high-level summary of the task board."""
    from ..models import Task, Status

    all_tasks = Task.query.all()
    by_status = {}
    for task in all_tasks:
        s = task.status.value if isinstance(task.status, Status) else task.status
        by_status[s] = by_status.get(s, 0) + 1

    overdue = [
        t for t in all_tasks
        if t.due_date and t.due_date < datetime.now(timezone.utc).replace(tzinfo=None)
        and t.status not in (Status.DONE, Status.ARCHIVED)
    ]

    return jsonify({
        "total": len(all_tasks),
        "by_status": by_status,
        "overdue_count": len(overdue),
        "overdue_tasks": [t.to_dict() for t in overdue],
    })
