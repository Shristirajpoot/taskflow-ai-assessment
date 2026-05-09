import { useState, useEffect, useCallback } from "react";
import { api } from "../api";
import { showToast } from "../Toast";
import TaskCard from "../components/TaskCard";
import TaskModal from "../components/TaskModal";

const COLUMNS = [
  { key: "todo", label: "To Do", icon: "○", color: "#94a3b8" },
  { key: "in_progress", label: "In Progress", icon: "◑", color: "#6366f1" },
  { key: "done", label: "Done", icon: "●", color: "#22c55e" },
];

export default function BoardPage({ projects }) {
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [editingTask, setEditingTask] = useState(null);
  const [showModal, setShowModal] = useState(false);
  const [scoring, setScoring] = useState(false);
  const [summary, setSummary] = useState(null);
  const [filterProject, setFilterProject] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const params = {};
      if (filterProject) params.project_id = filterProject;
      const data = await api.listTasks(params);
      setTasks(data);
    } catch {
      showToast("Failed to load tasks", "error");
    } finally {
      setLoading(false);
    }
  }, [filterProject]);

  useEffect(() => { load(); }, [load]);

  useEffect(() => {
    api.aiSummary().then(setSummary).catch(() => {});
  }, [tasks.length]);

  async function runAIScore() {
    setScoring(true);
    try {
      const res = await api.scoreTasks();
      const scored = res.tasks;
      setTasks((prev) =>
        prev.map((t) => {
          const s = scored.find((x) => x.id === t.id);
          return s ? { ...t, ai_priority_score: s.ai_priority_score, ai_suggestion: s.ai_suggestion } : t;
        })
      );
      showToast(`AI scored ${res.scored} tasks`, "success");
    } catch {
      showToast("AI scoring failed", "error");
    } finally {
      setScoring(false);
    }
  }

  function openNew() { setEditingTask(null); setShowModal(true); }
  function openEdit(task) { setEditingTask(task); setShowModal(true); }

  function handleSaved(saved) {
    setTasks((prev) => {
      const idx = prev.findIndex((t) => t.id === saved.id);
      if (idx === -1) return [saved, ...prev];
      const next = [...prev];
      next[idx] = saved;
      return next;
    });
    setShowModal(false);
  }

  function handleDeleted(id) {
    setTasks((prev) => prev.filter((t) => t.id !== id));
  }

  function handleUpdated(updated) {
    setTasks((prev) => prev.map((t) => (t.id === updated.id ? updated : t)));
  }

  const visibleTasks = tasks.filter((t) => t.status !== "archived");
  const totalTasks = tasks.length;
  const doneTasks = tasks.filter((t) => t.status === "done").length;

  return (
    <div className="page">
      {/* Stats */}
      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon" style={{ background: "rgba(99,102,241,0.15)", color: "#818cf8" }}>📋</div>
          <div>
            <div className="stat-value">{totalTasks}</div>
            <div className="stat-label">Total Tasks</div>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon" style={{ background: "rgba(34,197,94,0.15)", color: "#86efac" }}>✓</div>
          <div>
            <div className="stat-value">{doneTasks}</div>
            <div className="stat-label">Completed</div>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon" style={{ background: "rgba(239,68,68,0.15)", color: "#fca5a5" }}>⚠</div>
          <div>
            <div className="stat-value">{summary?.overdue_count ?? 0}</div>
            <div className="stat-label">Overdue</div>
          </div>
        </div>
        <div className="stat-card">
          <div className="stat-icon" style={{ background: "rgba(245,158,11,0.15)", color: "#fcd34d" }}>▶</div>
          <div>
            <div className="stat-value">{tasks.filter((t) => t.status === "in_progress").length}</div>
            <div className="stat-label">In Progress</div>
          </div>
        </div>
      </div>

      {/* AI Panel */}
      <div className="ai-panel">
        <div className="ai-panel-header">
          <span style={{ fontSize: 20 }}>✨</span>
          <span className="ai-panel-title">AI Priority Engine</span>
          <button
            className="btn btn-secondary btn-sm"
            onClick={runAIScore}
            disabled={scoring}
            id="ai-score-btn"
            style={{ marginLeft: "auto" }}
          >
            {scoring ? "Scoring…" : "Score All Tasks"}
          </button>
        </div>
        <p style={{ fontSize: 13, color: "var(--text-secondary)" }}>
          Click <strong>Score All Tasks</strong> to run the AI priority engine — it analyzes urgency keywords,
          due date proximity, and stated priority to rank your tasks.
        </p>
      </div>

      {/* Filters */}
      <div className="filter-bar">
        <span style={{ fontSize: 13, color: "var(--text-muted)", fontWeight: 600 }}>Filter:</span>
        <button
          className={`filter-chip ${!filterProject ? "active" : ""}`}
          onClick={() => setFilterProject("")}
        >
          All Projects
        </button>
        {projects.map((p) => (
          <button
            key={p.id}
            className={`filter-chip ${filterProject === String(p.id) ? "active" : ""}`}
            onClick={() => setFilterProject(filterProject === String(p.id) ? "" : String(p.id))}
          >
            <span style={{ color: p.color }}>●</span> {p.name}
          </button>
        ))}
        <button className="btn btn-primary btn-sm" onClick={openNew} id="new-task-btn" style={{ marginLeft: "auto" }}>
          + New Task
        </button>
      </div>

      {/* Board */}
      {loading ? (
        <div className="spinner" />
      ) : (
        <div className="board-columns">
          {COLUMNS.map((col) => {
            const colTasks = visibleTasks.filter((t) => t.status === col.key);
            return (
              <div className="board-column" key={col.key} id={`column-${col.key}`}>
                <div className="column-header">
                  <div className="column-title">
                    <span style={{ color: col.color }}>{col.icon}</span>
                    {col.label}
                  </div>
                  <span className="column-badge">{colTasks.length}</span>
                </div>

                {colTasks.length === 0 ? (
                  <div className="empty-state">
                    <div className="empty-icon">📭</div>
                    <div className="empty-title">No tasks here</div>
                  </div>
                ) : (
                  colTasks.map((task) => (
                    <TaskCard
                      key={task.id}
                      task={task}
                      onEdit={openEdit}
                      onDeleted={handleDeleted}
                      onUpdated={handleUpdated}
                    />
                  ))
                )}
              </div>
            );
          })}
        </div>
      )}

      {showModal && (
        <TaskModal
          task={editingTask}
          projects={projects}
          onClose={() => setShowModal(false)}
          onSaved={handleSaved}
        />
      )}
    </div>
  );
}
