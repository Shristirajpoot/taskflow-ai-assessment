import { useState, useEffect } from "react";
import { ToastProvider } from "./Toast";
import { api } from "./api";
import BoardPage from "./pages/BoardPage";
import ProjectsPage from "./pages/ProjectsPage";
import "./index.css";

const NAV = [
  { id: "board", label: "Task Board", icon: "⊞" },
  { id: "projects", label: "Projects", icon: "📁" },
];

export default function App() {
  const [page, setPage] = useState("board");
  const [projects, setProjects] = useState([]);
  const [backendOk, setBackendOk] = useState(null);

  useEffect(() => {
    api.health()
      .then(() => setBackendOk(true))
      .catch(() => setBackendOk(false));
    api.listProjects().then(setProjects).catch(() => {});
  }, []);

  function reloadProjects() {
    api.listProjects().then(setProjects).catch(() => {});
  }

  return (
    <ToastProvider>
      <div className="app-layout">
        {/* Sidebar */}
        <aside className="sidebar" role="navigation" aria-label="Main navigation">
          <div className="sidebar-logo">
            <div className="logo-icon">⚡</div>
            <span className="logo-text">TaskFlow AI</span>
          </div>

          <nav className="sidebar-nav">
            <div className="nav-section-title">Menu</div>
            {NAV.map((item) => (
              <button
                key={item.id}
                className={`nav-item ${page === item.id ? "active" : ""}`}
                onClick={() => setPage(item.id)}
                id={`nav-${item.id}`}
              >
                <span className="nav-item-icon">{item.icon}</span>
                {item.label}
              </button>
            ))}

            {projects.length > 0 && (
              <>
                <div className="nav-section-title" style={{ marginTop: 20 }}>Projects</div>
                {projects.map((p) => (
                  <button
                    key={p.id}
                    className="nav-item"
                    onClick={() => setPage("board")}
                  >
                    <span className="project-dot" style={{ background: p.color }} />
                    <span style={{ fontSize: 13 }}>{p.name}</span>
                    <span
                      style={{
                        marginLeft: "auto",
                        fontSize: 11,
                        color: "var(--text-muted)",
                        background: "var(--bg-secondary)",
                        padding: "1px 6px",
                        borderRadius: 20,
                      }}
                    >
                      {p.task_count}
                    </span>
                  </button>
                ))}
              </>
            )}
          </nav>

          <div className="sidebar-footer">
            <div
              style={{
                display: "inline-flex",
                alignItems: "center",
                gap: 6,
                fontSize: 11,
                padding: "4px 10px",
                borderRadius: 20,
                background: backendOk === null
                  ? "rgba(148,163,184,0.1)"
                  : backendOk
                  ? "rgba(34,197,94,0.1)"
                  : "rgba(239,68,68,0.1)",
                color: backendOk === null ? "#94a3b8" : backendOk ? "#86efac" : "#fca5a5",
              }}
            >
              <span style={{ fontSize: 8 }}>●</span>
              {backendOk === null ? "Connecting…" : backendOk ? "API Connected" : "API Offline"}
            </div>
          </div>
        </aside>

        {/* Main */}
        <main className="main-content">
          <header className="topbar">
            <h1 className="topbar-title">
              {page === "board" ? "Task Board" : "Projects"}
            </h1>
            <div className="topbar-actions">
              <span style={{ fontSize: 12, color: "var(--text-muted)" }}>
                Built with Flask + React + SQLite
              </span>
            </div>
          </header>

          {page === "board" && <BoardPage projects={projects} />}
          {page === "projects" && (
            <ProjectsPage projects={projects} onProjectsChange={reloadProjects} />
          )}
        </main>
      </div>
    </ToastProvider>
  );
}
