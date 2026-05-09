# AI Guidance — TaskFlow AI Assessment

This file documents the constraints and guidance given to the AI coding agent (Antigravity by Google DeepMind) during development.

---

## Constraints

### Code Style
- All Python functions must have a docstring explaining the *why*, not the *what*
- No magic numbers — use named constants or enum values
- Prefer explicit imports over wildcard imports
- Keep functions under 40 lines; extract helpers if needed

### Architecture Rules
- **Never** put business logic in route handlers — routes validate input and delegate to models/services
- **Never** return raw DB errors to the client — always wrap in a structured `{"error": "..."}` response
- **Always** validate input at the schema layer before touching the database
- **Always** use the app factory pattern (`create_app`) — no global `app` instance

### State Machine
- Task status transitions must be enforced in the `Task` model, not the route
- New transitions require updating `_ALLOWED_TRANSITIONS` in `models.py` and adding a test
- The `archived` status is terminal — no transitions out of it, ever

### AI Scoring
- The scoring algorithm must be deterministic (same inputs → same output)
- No external API calls for scoring — the engine must work offline
- Each scoring factor must be documented with its rationale and max contribution

### Testing
- Every new endpoint must have at least one happy-path test and one validation failure test
- State machine transitions must be tested for both valid and invalid cases
- Tests use in-memory SQLite — no shared state between tests

### Security / Safety
- Never expose stack traces to clients in production
- All user-supplied strings must pass through schema validation before DB insertion
- Foreign key constraints must be enforced at the DB level (not just application level)

---

## What AI Was Asked To Do

1. Scaffold the Flask app factory structure
2. Generate Marshmallow schemas based on the model definitions I provided
3. Write the pytest test suite based on the API contract I described
4. Generate CSS design system tokens and component styles
5. Write React component boilerplate (TaskCard, TaskModal, ProjectModal)

## What Was Reviewed and Verified

- All generated route logic was reviewed against the state machine spec
- Test cases were run and verified (23/23 passing)
- The AI scoring formula was designed by the author; AI only helped implement it
- All DB cascade behaviors were verified by test `test_cascade_delete_removes_tasks`

## What AI Was NOT Allowed To Do

- Define business rules (state transitions, scoring weights) — these were author decisions
- Choose the database schema — the author defined all models
- Add dependencies not explicitly requested
