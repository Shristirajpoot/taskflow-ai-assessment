import { api } from "../api";
import { showToast } from "../Toast";

const STATUS_LABELS = { todo: "To Do", in_progress: "In Progress", done: "Done", archived: "Archived" };
const STATUS_COLORS = { todo: "#94a3b8", in_progress: "#6366f1", done: "#22c55e", archived: "#475569" };

function getDueLabel(due_date) {
  if (!due_date) return null;
  const due = new Date(due_date);
  const now = new Date();
  const diffMs = due - now;
  const diffDays = diffMs / 86400000;
  if (diffMs < 0) return { label: "Overdue", cls: "badge-overdue" };
  if (diffDays <= 1) return { label: "Due today", cls: "badge-due-soon" };
  if (diffDays <= 3) return { label: `${Math.ceil(diffDays)}d left`, cls: "badge-due-soon" };
  return { label: due.toLocaleDateString(), cls: "" };
}

export default function TaskCard({ task, onEdit, onDeleted, onUpdated }) {
  async function quickMove(newStatus) {
    try {
      const updated = await api.updateTask(task.id, { status: newStatus });
      showToast(`Moved to ${STATUS_LABELS[newStatus]}`, "success");
      onUpdated(updated);
    } catch (err) {
      showToast(err.message || "Cannot move task", "error");
    }
  }

  async function handleDelete() {
    if (!confirm(`Delete "${task.title}"?`)) return;
    try {
      await api.deleteTask(task.id);
      showToast("Task deleted", "success");
      onDeleted(task.id);
    } catch {
      showToast("Failed to delete task", "error");
    }
  }

  const dueInfo = getDueLabel(task.due_date);
  const status = task.status;

  return (
    <div
      className={`task-card priority-${task.priority}`}
      onClick={() => onEdit(task)}
      id={`task-${task.id}`}
    >
      <div className="task-title">{task.title}</div>
      {task.description && <div className="task-desc">{task.description}</div>}

      <div className="task-meta">
        <span className={`badge badge-priority-${task.priority}`}>
          {task.priority.charAt(0).toUpperCase() + task.priority.slice(1)}
        </span>

        {task.project_name && (
          <span className="badge badge-project" style={{ borderColor: task.project_color + "55" }}>
            <span style={{ color: task.project_color }}>●</span> {task.project_name}
          </span>
        )}

        {dueInfo && <span className={`badge ${dueInfo.cls}`}>📅 {dueInfo.label}</span>}

        {task.ai_priority_score !== null && task.ai_priority_score !== undefined && (
          <span className="ai-score">✨ {task.ai_priority_score}</span>
        )}
      </div>

      {task.ai_suggestion && (
        <div className="ai-suggestion" onClick={(e) => e.stopPropagation()}>
          {task.ai_suggestion}
        </div>
      )}

      <div className="task-actions" onClick={(e) => e.stopPropagation()}>
        {status === "todo" && (
          <button className="btn btn-secondary btn-sm" onClick={() => quickMove("in_progress")} id={`start-${task.id}`}>
            ▶ Start
          </button>
        )}
        {status === "in_progress" && (
          <button className="btn btn-secondary btn-sm" onClick={() => quickMove("done")} id={`done-${task.id}`}>
            ✓ Done
          </button>
        )}
        {(status === "todo" || status === "in_progress") && (
          <button className="btn btn-secondary btn-sm" onClick={() => quickMove("archived")} id={`archive-${task.id}`}>
            Archive
          </button>
        )}
        <button className="btn btn-danger btn-sm" onClick={handleDelete} id={`delete-${task.id}`}>
          Delete
        </button>
      </div>
    </div>
  );
}
