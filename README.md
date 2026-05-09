<div align="center">
  <img src="./docs/banner.png" alt="TaskFlow AI Banner" width="100%" style="border-radius: 12px;" />
  <br/><br/>
  
  <h1>✨ TaskFlow AI — Smart Task Manager ✨</h1>
  <p><strong>A full-stack task management application with a deterministic AI-powered priority scoring engine.</strong></p>
  
  <p>
    <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" />
    <img src="https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white" />
    <img src="https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB" />
    <img src="https://img.shields.io/badge/SQLite-07405E?style=for-the-badge&logo=sqlite&logoColor=white" />
  </p>
</div>

---

## 🚀 Quick Start

### ⚙️ Backend Setup
```bash
cd backend
pip install -r requirements.txt
python run.py          # → Starts API at http://localhost:5000
```

### 🎨 Frontend Setup
```bash
cd frontend
npm install
npm run dev            # → Starts App at http://localhost:5173
```

### 🧪 Running Tests
```bash
cd backend
pytest tests/ -v       # ✅ 23 automated tests, all passing!
```

---

## 🧠 Key Technical Decisions

### 1. 🚦 State Machine for Task Status
Tasks follow a strict transition graph enforced directly at the **API layer**:

```mermaid
graph LR
  todo --> in_progress
  todo --> archived
  in_progress --> done
  in_progress --> todo
  in_progress --> archived
  done --> archived
```

Illegal moves (e.g., `todo → done`) return an `HTTP 409 Conflict`. 
**Why?** A task cannot be "done" without being started. This is a core business rule. Enforcing it at the API layer prevents invalid states from ever reaching the database, regardless of frontend bypasses.

### 2. 🛡️ Schema Validation as an Interface Contract
Every API endpoint validates inputs using [Marshmallow](https://marshmallow.readthedocs.io/) schemas *before* hitting the database. Invalid payloads immediately return `HTTP 422`.
**Why?** Validation at the route boundary ensures the core service layer always processes pristine, typed data.

### 3. 🤖 AI Priority Engine (Fully Offline)
The AI scoring engine computes a `0–100` score per task without needing expensive external APIs:

| Factor | Points |
|---|---|
| 🚨 **Priority enum** (low/medium/high/critical) | Up to 40 |
| ⏳ **Due date proximity** (overdue = maximum) | Up to 35 |
| 🔴 **Urgency keywords** (urgent, bug, crash…) | +15 |
| 🟢 **Routine keywords** (someday, later…) | −10 |

**Why deterministic?** The scoring is transparent, auditable, and requires no API key. Every generated score can be explicitly explained, making the app much more robust.

### 4. 🏭 App Factory Pattern
The `create_app(config_name)` setup enables clean environment segregation:
- `development` — SQLite on disk, debug mode active.
- `testing` — In-memory SQLite (spins up fresh for every test).
- `production` — Reads `DATABASE_URL` from the host environment.

### 5. 🗑️ Cascade Delete Constraints
Projects own Tasks via a `CASCADE` foreign key.
**Why?** Orphaned tasks are invalid states. Enforcing cascade deletions inside the database guarantees data integrity better than application-level loops.

---

## 📡 API Reference

| Method | Endpoint | Description |
|---|---|---|
| 🟢 `GET` | `/api/health` | Service health check |
| 🔵 `GET` | `/api/tasks/` | List tasks (Supports filtering `?status=`, `?project_id=`) |
| 🟡 `POST` | `/api/tasks/` | Create a new task |
| 🟠 `PATCH` | `/api/tasks/:id` | Partial update (State machine enforced) |
| 🔴 `DELETE` | `/api/tasks/:id` | Delete a task |
| 🔵 `GET` | `/api/projects/` | List all projects |
| 🟡 `POST` | `/api/projects/` | Create a new project |
| 🔴 `DELETE` | `/api/projects/:id`| Delete project (Triggers DB-level cascade delete on tasks) |
| 🟣 `POST` | `/api/ai/score` | Score tasks using the deterministic AI engine |
| 🟣 `GET` | `/api/ai/summary` | Get board summary metrics + overdue counts |

---

## ⚖️ Tradeoffs & Extension Approach

| Design Choice | Tradeoff | Future Extension |
|---|---|---|
| **SQLite DB** | Simple and portable, but not ideal for concurrent, high-volume writes. | Swap `DATABASE_URL` environment variable to migrate seamlessly to **PostgreSQL**. |
| **In-process AI** | No API cost & fully deterministic, but keyword matching is brittle. | Connect to **Gemini/OpenAI** for richer semantic understanding of task descriptions. |
| **No Authentication** | Faster onboarding for this assessment. | Add **JWT + flask-login** via the existing app factory. |
| **Polling/REST** | Requires manual refreshes to sync states across clients. | Implement **WebSockets** (`flask-socketio`) for live, real-time board updates. |

---

## 🤖 AI Usage Statement

- **Antigravity (Google DeepMind)** assisted in scaffolding the backend structure, generating the pytest boilerplate, and establishing CSS design tokens.
- **Constraints applied:** AI was strictly bound by `agents.md` rules (e.g., no magic numbers, enforce app factory pattern, mandatory docstrings).
- All generated code was thoroughly reviewed, verified against the automated test suite, and manually tested. The deterministic AI scoring algorithm was designed by the author.

<br/>
<div align="center">
  <sub>Built with ❤️ for the Better Software Engineering Assessment.</sub>
</div>
