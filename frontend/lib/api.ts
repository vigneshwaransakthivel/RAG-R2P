import { Analysis, ComparisonRow, Paper, Project } from "./types";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API}${path}`, {
    ...options,
    cache: "no-store",
  });

  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || "API request failed");
  }

  return res.json();
}

export const api = {
  listProjects: () =>
    request<Project[]>("/api/projects"),

  createProject: (data: Partial<Project>) =>
    request<Project>("/api/projects", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    }),

  getProject: (id: string | number) =>
    request<Project>(`/api/projects/${id}`),

  updateProject: (id: string | number, data: Partial<Project>) =>
    request<Project>(`/api/projects/${id}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    }),

  deleteProject: (id: string | number) =>
    request<{ message: string }>(`/api/projects/${id}`, {
      method: "DELETE",
    }),

  listPapers: (projectId: string | number) =>
    request<Paper[]>(`/api/projects/${projectId}/papers`),

  uploadPapers: async (projectId: string | number, files: FileList) => {
    const form = new FormData();

    Array.from(files).forEach((file) => {
      form.append("files", file);
    });

    return request<Paper[]>(`/api/projects/${projectId}/papers/upload`, {
      method: "POST",
      body: form,
    });
  },

  processPaper: (projectId: string | number, paperId: string | number) =>
    request<Paper>(`/api/projects/${projectId}/papers/${paperId}/process`, {
      method: "POST",
    }),

  deletePaper: (projectId: string | number, paperId: string | number) =>
    request<{ message: string }>(
      `/api/projects/${projectId}/papers/${paperId}`,
      {
        method: "DELETE",
      }
    ),

  getAnalysis: (projectId: string | number) =>
    request<Analysis[]>(`/api/projects/${projectId}/analysis`),

  getComparison: (projectId: string | number) =>
    request<ComparisonRow[]>(`/api/projects/${projectId}/comparison`),
};