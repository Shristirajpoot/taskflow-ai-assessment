# TaskFlow AI — Smart Task Manager

A full-stack task management application with an AI-powered priority scoring engine.

**Stack:** Python + Flask · React (Vite) · SQLite (via SQLAlchemy)

---

## Quick Start

### Backend
```bash
cd backend
pip install -r requirements.txt
python run.py          # → http://localhost:5000
```

### Frontend
```bash
cd frontend
npm install
npm run dev            # → http://localhost:5173
```

### Tests
```bash
cd backend
pytest tests/ -v       # 23 tests, all passing
```

---

## Key Technical Decisions

### 1. State Machine for Task Status
Tasks follow a strict transition graph enforced at the API layer:

```
todo → in_progress → done → archived
todo → archived
in_progress → todo  (unstart allowed)
in_progress → archived
```

Illegal moves (e.g. `todo → done`) return HTTP 409 Conflict. This prevents invalid states from ever reaching the database.

**Why:** A task cannot be "done" without being started. This is a business rule, not a UI concern — enforcing it at the API ensures consistency regardless of which client calls the API.

### 2. Schema Validation as Interface Contract
Every API endpoint validates inputs via [Marshmallow](https://marshmallow.readthedocs.io/) schemas before any DB interaction. Invalid payloads return HTTP 422 with structured error messages.

**Why:** Validation at the route level means the service layer always receives clean data. It's also self-documenting — schemas are the contract for callers.

### 3. AI Priority Engine (No External API Required)
The AI scoring engine in `app/routes/ai.py` computes a 0–100 score per task using:

| Factor | Max Points |
|---|---|
| Priority enum (low/medium/high/critical) | 40 |
| Due date proximity (overdue = max) | 35 |
| Urgency keywords (urgent, bug, crash…) | +15 |
| Routine keywords (someday, later…) | −10 |

**Why deterministic instead of LLM:** The scoring is transparent, auditable, and requires no API key. Every score can be explained. LLMs are excellent for generation tasks but overkill for structured ranking — a rule-based engine is simpler, faster, and more testable.

### 4. App Factory Pattern
`create_app(config_name)` accepts a config name, enabling three environments:
- `development` — SQLite on disk, debug mode
- `testing` — in-memory SQLite (isolated per test)
- `production` — reads `DATABASE_URL` from environment

**Why:** The factory pattern is the Flask-recommended approach for testable, configurable apps. Tests spin up a fresh in-memory DB per session — no cleanup needed.

### 5. Cascade Delete
Projects own Tasks via a `CASCADE` foreign key. Deleting a project deletes all its tasks automatically at the database level.

**Why:** Orphaned tasks (tasks with no parent project) would be an invalid state. Enforcing cascade at the DB level is safer than relying on application code.

---

## API Reference

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Health check |
| GET | `/api/tasks/` | List tasks (filter: `?status=`, `?project_id=`) |
| POST | `/api/tasks/` | Create task |
| PATCH | `/api/tasks/:id` | Update task (state machine enforced) |
| DELETE | `/api/tasks/:id` | Delete task |
| GET | `/api/projects/` | List projects |
| POST | `/api/projects/` | Create project |
| PATCH | `/api/projects/:id` | Update project |
| DELETE | `/api/projects/:id` | Delete project (cascades) |
| POST | `/api/ai/score` | Score tasks with AI engine |
| GET | `/api/ai/summary` | Board summary + overdue count |

---

## Project Structure

```
better/
├── backend/
│   ├── app/
│   │   ├── __init__.py      # App factory
│   │   ├── config.py        # Environment configs
│   │   ├── database.py      # SQLAlchemy instance
│   │   ├── models.py        # Task, Project + state machine
│   │   ├── schemas.py       # Marshmallow validation schemas
│   │   └── routes/
│   │       ├── tasks.py     # Task CRUD
│   │       ├── projects.py  # Project CRUD
│   │       └── ai.py        # AI scoring engine
│   ├── tests/
│   │   └── test_api.py      # 23 automated tests
│   ├── run.py               # Entry point
│   └── requirements.txt
│
├── frontend/
│   └── src/
│       ├── App.jsx           # Root component + sidebar
│       ├── api.js            # Centralized API client
│       ├── Toast.jsx         # Global notifications
│       ├── index.css         # Design system (tokens + components)
│       ├── components/
│       │   ├── TaskCard.jsx  # Task display + quick actions
│       │   ├── TaskModal.jsx # Create/edit task form
│       │   └── ProjectModal.jsx
│       └── pages/
│           ├── BoardPage.jsx    # Kanban board + stats
│           └── ProjectsPage.jsx # Project management
│
├── agents.md                # AI guidance file
└── README.md
```

---

## Tradeoffs & Weaknesses

| Decision | Tradeoff |
|---|---|
| SQLite | Simple setup, not suitable for concurrent writes at scale. Swap `DATABASE_URL` for Postgres. |
| In-process AI scoring | No external API cost, but keyword matching is brittle compared to semantic models. |
| No authentication | Out of scope for this assessment. Would add JWT + `flask-login` for production. |
| React (no TypeScript) | Faster to write; TypeScript would catch prop errors at compile time. |
| Deterministic state machine | Explicit and testable, but requires code changes for new transitions. A graph-based config would be more extensible. |

---

## AI Usage

- **Antigravity (Google DeepMind)** assisted in scaffolding the project structure, writing boilerplate Flask routes, and generating the test suite.
- All generated code was reviewed, understood, and verified against the test suite.
- The AI scoring algorithm logic was designed by the author and implemented with AI assistance.
- See `agents.md` for the prompting constraints used.

---

## Extension Approach

1. **Authentication** — Add `flask-login` + JWT tokens. The app factory makes this a clean addition.
2. **Real-time updates** — Add WebSocket support via `flask-socketio`; emit events on task state changes.
3. **LLM integration** — Replace/augment keyword scoring with a call to Gemini/GPT for richer suggestions.
4. **PostgreSQL** — Change `DATABASE_URL` env var; no code changes needed.
5. **Drag-and-drop Kanban** — Add `react-beautiful-dnd` to the frontend board; the API already supports PATCH status.
