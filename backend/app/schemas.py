"""
Marshmallow schemas for input validation and serialization.
Acts as the interface contract — prevents invalid data from entering the system.
"""
from datetime import datetime
from marshmallow import Schema, fields, validate, validates, ValidationError, pre_load

VALID_STATUSES = {"todo", "in_progress", "done", "archived"}
VALID_PRIORITIES = {"low", "medium", "high", "critical"}
HEX_COLOR_RE = r"^#[0-9A-Fa-f]{6}$"


class ProjectCreateSchema(Schema):
    name = fields.Str(required=True, validate=validate.Length(min=1, max=120))
    description = fields.Str(load_default=None)
    color = fields.Str(
        load_default="#6366f1",
        validate=validate.Regexp(HEX_COLOR_RE, error="color must be a valid hex like #rrggbb"),
    )


class ProjectUpdateSchema(Schema):
    name = fields.Str(validate=validate.Length(min=1, max=120))
    description = fields.Str(allow_none=True)
    color = fields.Str(
        validate=validate.Regexp(HEX_COLOR_RE, error="color must be a valid hex like #rrggbb")
    )


class TaskCreateSchema(Schema):
    title = fields.Str(required=True, validate=validate.Length(min=1, max=200))
    description = fields.Str(load_default=None)
    status = fields.Str(load_default="todo", validate=validate.OneOf(VALID_STATUSES))
    priority = fields.Str(load_default="medium", validate=validate.OneOf(VALID_PRIORITIES))
    due_date = fields.Str(load_default=None)  # ISO string → parsed below
    project_id = fields.Int(load_default=None, allow_none=True)

    @pre_load
    def strip_whitespace(self, data, **kwargs):
        if isinstance(data.get("title"), str):
            data["title"] = data["title"].strip()
        return data

    @validates("due_date")
    def validate_due_date(self, value):
        if value is None:
            return
        try:
            datetime.fromisoformat(value)
        except (ValueError, TypeError):
            raise ValidationError("due_date must be an ISO 8601 datetime string.")


class TaskUpdateSchema(Schema):
    title = fields.Str(validate=validate.Length(min=1, max=200))
    description = fields.Str(allow_none=True)
    status = fields.Str(validate=validate.OneOf(VALID_STATUSES))
    priority = fields.Str(validate=validate.OneOf(VALID_PRIORITIES))
    due_date = fields.Str(allow_none=True)
    project_id = fields.Int(allow_none=True)

    @validates("due_date")
    def validate_due_date(self, value):
        if value is None:
            return
        try:
            datetime.fromisoformat(value)
        except (ValueError, TypeError):
            raise ValidationError("due_date must be an ISO 8601 datetime string.")


class AIQuerySchema(Schema):
    task_ids = fields.List(fields.Int(), load_default=None)
    query = fields.Str(load_default=None)
