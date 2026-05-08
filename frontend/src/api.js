/**
 * Centralized API client for TaskFlow.
 * All HTTP calls go through here — single place to change base URL.
 */
const BASE = "http://localhost:5000/api";

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...options.headers },
    ...options,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw { status: res.status, message: data.error || "Request failed", data };
  return data;
}

export const api = {
  // Health
  health: () => request("/health"),

  // Tasks
  listTasks: (params = {}) => {
    const qs = new URLSearchParams(params).toString();
    return request(`/tasks/${qs ? "?" + qs : ""}`);
  },
  createTask: (body) => request("/tasks/", { method: "POST", body: JSON.stringify(body) }),
  updateTask: (id, body) => request(`/tasks/${id}`, { method: "PATCH", body: JSON.stringify(body) }),
  deleteTask: (id) => request(`/tasks/${id}`, { method: "DELETE" }),

  // Projects
  listProjects: () => request("/projects/"),
  createProject: (body) => request("/projects/", { method: "POST", body: JSON.stringify(body) }),
  deleteProject: (id) => request(`/projects/${id}`, { method: "DELETE" }),

  // AI
  scoreTasks: (task_ids) => request("/ai/score", { method: "POST", body: JSON.stringify({ task_ids }) }),
  aiSummary: () => request("/ai/summary"),
};
