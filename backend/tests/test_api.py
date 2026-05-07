"""
Automated tests for TaskFlow API.
Run with: pytest tests/ -v
"""
import pytest
from app import create_app
from app.database import db as _db


@pytest.fixture()
def app():
    app = create_app("testing")
    with app.app_context():
        _db.create_all()
        yield app
        _db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


# ─── Helpers ──────────────────────────────────────────────────────────────────

def make_project(client, name="Test Project", color="#6366f1"):
    return client.post("/api/projects/", json={"name": name, "color": color})


def make_task(client, title="Do something", **kwargs):
    payload = {"title": title, **kwargs}
    return client.post("/api/tasks/", json=payload)


# ─── Health ───────────────────────────────────────────────────────────────────

def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json["status"] == "ok"


# ─── Projects ─────────────────────────────────────────────────────────────────

def test_create_project(client):
    r = make_project(client, name="Alpha")
    assert r.status_code == 201
    assert r.json["name"] == "Alpha"


def test_create_project_missing_name(client):
    r = client.post("/api/projects/", json={})
    assert r.status_code == 422


def test_create_project_bad_color(client):
    r = client.post("/api/projects/", json={"name": "X", "color": "red"})
    assert r.status_code == 422


def test_list_projects(client):
    make_project(client, "P1")
    make_project(client, "P2")
    r = client.get("/api/projects/")
    assert r.status_code == 200
    assert len(r.json) == 2


def test_delete_project(client):
    pid = make_project(client).json["id"]
    r = client.delete(f"/api/projects/{pid}")
    assert r.status_code == 200
    assert client.get(f"/api/projects/{pid}").status_code == 404


# ─── Tasks ────────────────────────────────────────────────────────────────────

def test_create_task(client):
    r = make_task(client, "Write tests")
    assert r.status_code == 201
    data = r.json
    assert data["title"] == "Write tests"
    assert data["status"] == "todo"
    assert data["priority"] == "medium"


def test_create_task_missing_title(client):
    r = client.post("/api/tasks/", json={"priority": "high"})
    assert r.status_code == 422


def test_create_task_bad_status(client):
    r = client.post("/api/tasks/", json={"title": "X", "status": "flying"})
    assert r.status_code == 422


def test_create_task_bad_due_date(client):
    r = client.post("/api/tasks/", json={"title": "X", "due_date": "not-a-date"})
    assert r.status_code == 422


def test_get_task_not_found(client):
    r = client.get("/api/tasks/9999")
    assert r.status_code == 404


def test_update_task(client):
    tid = make_task(client, "Initial").json["id"]
    r = client.patch(f"/api/tasks/{tid}", json={"title": "Updated"})
    assert r.status_code == 200
    assert r.json["title"] == "Updated"


def test_delete_task(client):
    tid = make_task(client, "Temp").json["id"]
    assert client.delete(f"/api/tasks/{tid}").status_code == 200
    assert client.get(f"/api/tasks/{tid}").status_code == 404


def test_filter_tasks_by_status(client):
    make_task(client, "A", status="todo")
    make_task(client, "B", status="done")
    r = client.get("/api/tasks/?status=done")
    assert r.status_code == 200
    assert all(t["status"] == "done" for t in r.json)


# ─── State Machine ────────────────────────────────────────────────────────────

def test_valid_status_transition_todo_to_in_progress(client):
    tid = make_task(client, "Task").json["id"]
    r = client.patch(f"/api/tasks/{tid}", json={"status": "in_progress"})
    assert r.status_code == 200
    assert r.json["status"] == "in_progress"


def test_valid_status_transition_in_progress_to_done(client):
    tid = make_task(client, "Task", status="in_progress").json["id"]
    r = client.patch(f"/api/tasks/{tid}", json={"status": "done"})
    assert r.status_code == 200


def test_invalid_status_transition_todo_to_done(client):
    """todo → done is NOT allowed; must go through in_progress."""
    tid = make_task(client, "Task").json["id"]
    r = client.patch(f"/api/tasks/{tid}", json={"status": "done"})
    assert r.status_code == 409


def test_invalid_status_transition_done_to_todo(client):
    """done → todo is NOT allowed."""
    tid = make_task(client, "Task", status="in_progress").json["id"]
    client.patch(f"/api/tasks/{tid}", json={"status": "done"})
    r = client.patch(f"/api/tasks/{tid}", json={"status": "todo"})
    assert r.status_code == 409


def test_archived_is_terminal(client):
    """Archived tasks cannot be updated to any status."""
    tid = make_task(client, "Task", status="in_progress").json["id"]
    client.patch(f"/api/tasks/{tid}", json={"status": "archived"})
    r = client.patch(f"/api/tasks/{tid}", json={"status": "todo"})
    assert r.status_code == 409


# ─── AI ───────────────────────────────────────────────────────────────────────

def test_ai_score_returns_scores(client):
    make_task(client, "Urgent bug crash", priority="critical")
    make_task(client, "Someday read docs", priority="low")
    r = client.post("/api/ai/score", json={})
    assert r.status_code == 200
    data = r.json
    assert data["scored"] == 2
    # Higher urgency task should rank first
    assert data["tasks"][0]["ai_priority_score"] >= data["tasks"][1]["ai_priority_score"]


def test_ai_summary(client):
    make_task(client, "T1", status="todo")
    make_task(client, "T2", status="in_progress")
    r = client.get("/api/ai/summary")
    assert r.status_code == 200
    assert r.json["total"] == 2


def test_task_linked_to_project(client):
    pid = make_project(client, "My Project").json["id"]
    tid = make_task(client, "Project task", project_id=pid).json["id"]
    r = client.get(f"/api/tasks/{tid}")
    assert r.json["project_id"] == pid
    assert r.json["project_name"] == "My Project"


def test_cascade_delete_removes_tasks(client):
    pid = make_project(client, "DeleteMe").json["id"]
    tid = make_task(client, "Orphan", project_id=pid).json["id"]
    client.delete(f"/api/projects/{pid}")
    assert client.get(f"/api/tasks/{tid}").status_code == 404
