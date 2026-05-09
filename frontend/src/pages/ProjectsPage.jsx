import { useState } from "react";
import { api } from "../api";
import { showToast } from "../Toast";
import ProjectModal from "../components/ProjectModal";

export default function ProjectsPage({ projects, onProjectsChange }) {
  const [showModal, setShowModal] = useState(false);

  async function handleDelete(project) {
    if (!confirm(`Delete project "${project.name}" and all its tasks?`)) return;
    try {
      await api.deleteProject(project.id);
      showToast("Project deleted", "success");
      onProjectsChange();
    } catch {
      showToast("Failed to delete project", "error");
    }
  }

  function handleSaved() {
    setShowModal(false);
    onProjectsChange();
  }

  return (
    <div className="page">
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 24 }}>
        <div>
          <h2 style={{ fontSize: 22, fontWeight: 700 }}>Projects</h2>
          <p style={{ fontSize: 14, color: "var(--text-secondary)", marginTop: 4 }}>
            Organize your tasks into projects
          </p>
        </div>
        <button className="btn btn-primary" onClick={() => setShowModal(true)} id="new-project-btn">
          + New Project
        </button>
      </div>

      {projects.length === 0 ? (
        <div className="empty-state" style={{ marginTop: 80 }}>
          <div className="empty-icon">📁</div>
          <div className="empty-title">No projects yet</div>
          <p style={{ fontSize: 13, color: "var(--text-muted)", marginTop: 4 }}>
            Create your first project to group related tasks
          </p>
        </div>
      ) : (
        <div className="projects-grid">
          {projects.map((p) => (
            <div
              className="project-card"
              key={p.id}
              id={`project-${p.id}`}
              style={{ "--project-color": p.color }}
            >
              <div
                style={{
                  position: "absolute",
                  top: 0,
                  left: 0,
                  right: 0,
                  height: 3,
                  background: p.color,
                  borderRadius: "16px 16px 0 0",
                }}
              />
              <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 8 }}>
                <div
                  style={{
                    width: 14,
                    height: 14,
                    borderRadius: "50%",
                    background: p.color,
                    boxShadow: `0 0 8px ${p.color}80`,
                  }}
                />
                <div className="project-name">{p.name}</div>
              </div>
              {p.description && <div className="project-desc">{p.description}</div>}
              <div className="project-footer">
                <span className="badge badge-project">{p.task_count} task{p.task_count !== 1 ? "s" : ""}</span>
                <button
                  className="btn btn-danger btn-sm"
                  onClick={(e) => { e.stopPropagation(); handleDelete(p); }}
                  id={`delete-project-${p.id}`}
                >
                  Delete
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {showModal && (
        <ProjectModal onClose={() => setShowModal(false)} onSaved={handleSaved} />
      )}
    </div>
  );
}
